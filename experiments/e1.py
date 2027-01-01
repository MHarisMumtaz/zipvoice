"""Full-text diagnostic for frozen OmniVoice acoustic blocks and rolling windows."""

import argparse
import json
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from omnivoice import OmniVoice
from omnivoice.models.omnivoice import (
    OmniVoiceGenerationConfig,
    _get_time_steps,
    _gumbel_sample,
)

from e0 import CASES, REFERENCE_TEXT


def generate_blocks(
    model, task, config, block_frames, *, lookahead=0, history=None, text_attention=None,
    on_commit=None, first_window_steps=None,
):
    target = task.target_lens[0]
    prepared = model._prepare_inference_inputs(
        task.texts[0], target, task.ref_texts[0], task.ref_audio_tokens[0],
        task.langs[0], task.instructs[0], config.denoise,
    )
    ids = prepared["input_ids"]
    audio = prepared["audio_mask"]
    offset = ids.shape[-1] - target
    if text_attention is not None and text_attention.shape != (target, offset):
        raise ValueError("Text attention schedule does not match the inference layout")
    mask_id = model.config.audio_mask_id
    codes = model.config.num_audio_codebook
    penalty = torch.arange(codes, device=model.device).view(1, -1, 1) * config.layer_penalty_factor
    steady_steps = _get_time_steps(
        t_start=0.0, t_end=1.0, num_step=config.num_step, t_shift=config.t_shift
    ).tolist()
    opening_steps = steady_steps
    if first_window_steps is not None:
        if first_window_steps < 1:
            raise ValueError("First window step count must be positive")
        opening_steps = _get_time_steps(
            t_start=0.0, t_end=1.0, num_step=first_window_steps, t_shift=config.t_shift
        ).tolist()
    started = time.perf_counter()
    commits = []
    previous_end = 0
    start = 0
    while start < target:
        end = min(start + block_frames + lookahead, target)
        commit_end = end if end == target else start + block_frames
        context_start = 0 if history is None else max(0, start - history)
        prefix = ids[..., offset : offset + start].clone()
        active = ids[..., offset + start : offset + end]
        overlap = max(0, previous_end - start)
        previous_draft = active[..., :overlap].clone()
        active.fill_(mask_id)
        acoustic_length = end - context_start
        active_start = start - context_start
        visible = offset + acoustic_length
        batch = torch.full((2, codes, visible), mask_id, dtype=ids.dtype, device=model.device)
        batch[0, :, :offset] = ids[0, :, :offset]
        batch[0, :, offset:] = ids[0, :, offset + context_start : offset + end]
        batch[1, :, :acoustic_length] = batch[0, :, offset:]
        acoustic = torch.zeros((2, visible), dtype=torch.bool, device=model.device)
        acoustic[0, :offset] = audio[0, :offset]
        acoustic[0, offset:] = True
        acoustic[1, :acoustic_length] = True
        attention = torch.zeros((2, 1, visible, visible), dtype=torch.bool, device=model.device)
        attention[0] = True
        attention[1, :, :acoustic_length, :acoustic_length] = True
        diagonal = torch.arange(acoustic_length, visible, device=model.device)
        attention[1, :, diagonal, diagonal] = True
        if text_attention is not None:
            if text_attention.is_floating_point():
                # Keep hard visibility constraints while adding finite text penalties.
                attention = torch.zeros_like(attention, dtype=text_attention.dtype).masked_fill_(
                    ~attention, -torch.inf
                )
            attention[0, 0, offset:, :offset] = text_attention[context_start:end]
        if context_start:
            positions = torch.arange(visible, device=model.device).repeat(2, 1)
            positions[0, offset:] += context_start
            positions[1] += context_start
        else:
            positions = None

        steps = opening_steps if start == 0 else steady_steps
        total = remaining = active.numel()
        for step, (left, right) in enumerate(zip(steps, steps[1:])):
            quota = remaining if step == len(steps) - 2 else min(
                int(np.ceil(total * (right - left))), remaining
            )
            if not quota:
                break
            logits = model(
                input_ids=batch, audio_mask=acoustic, attention_mask=attention,
                position_ids=positions,
            ).logits
            predicted, confidence = model._predict_tokens_with_scoring(
                logits[0:1, :, offset + active_start : visible].float(),
                logits[1:2, :, active_start:acoustic_length].float(),
                config,
            )
            confidence = _gumbel_sample(confidence - penalty, config.position_temperature)
            confidence.masked_fill_(active != mask_id, -torch.inf)
            chosen = confidence.flatten().topk(quota).indices
            flat = active.flatten().clone()
            flat[chosen] = predicted.flatten()[chosen]
            active.copy_(flat.view_as(active))
            batch[0, :, offset + active_start : visible] = active[0]
            batch[1, :, active_start:acoustic_length] = active[0]
            remaining -= quota

        if not torch.equal(ids[..., offset : offset + start], prefix):
            raise RuntimeError("Previously committed acoustic frames changed")
        if (active == mask_id).any().item():
            raise RuntimeError("Unfilled acoustic token at commit")
        commit = {"frames": commit_end, "seconds": time.perf_counter() - started}
        if lookahead:
            commit.update(
                active_frames=end - start, history_frames=active_start,
                overlap_codes=previous_draft.numel(),
                revised_codes=int((active[..., :overlap] != previous_draft).sum().item()),
            )
        commits.append(commit)
        if on_commit is not None:
            on_commit(ids[0, :, offset + start : offset + commit_end].clone(), commit_end == target)
        previous_end = end
        start = commit_end
    return ids[0, :, offset:], commits


@torch.inference_mode()
def run(args):
    model = OmniVoice.from_pretrained(
        str(args.model.resolve()), device_map="mps", dtype=torch.float16
    ).eval()
    prompt = model.create_voice_clone_prompt(ref_audio=str(args.reference), ref_text=REFERENCE_TEXT)
    config = OmniVoiceGenerationConfig(num_step=12)
    args.output.mkdir(parents=True, exist_ok=True)
    for case, fragments in CASES.items():
        text = " ".join(fragment for _, _, fragment in fragments)
        task = model._preprocess_all(text=text, voice_clone_prompt=prompt)
        if not 0 < task.target_lens[0] <= 200:
            raise ValueError("Prompt is outside the declared frame budget")
        settings = ((24, 24), (36, 36)) if args.rolling else ((0, 0), (24, 0), (48, 0))
        for block, lookahead in settings:
            torch.manual_seed(42)
            started = time.perf_counter()
            if block:
                tokens, commits = generate_blocks(
                    model, task, config, block,
                    lookahead=lookahead, history=48 if args.rolling else None,
                )
            else:
                tokens = model._generate_iterative(task, config)[0]
                torch.mps.synchronize()
                commits = [{"frames": tokens.shape[-1], "seconds": time.perf_counter() - started}]
            audio = model._decode_and_post_process(tokens, task.ref_rms[0], config)
            if not np.isfinite(audio).all() or not np.any(audio):
                raise RuntimeError("Invalid or silent waveform")
            report = {
                "case": case,
                "block_frames": block,
                "steps": config.num_step,
                "target_frames": task.target_lens[0],
                "commits": commits,
                "audio_s": audio.size / model.sampling_rate,
                "total_s": time.perf_counter() - started,
            }
            if args.rolling:
                report.update(window_frames=block + lookahead, max_history_frames=48)
            path = args.output / f"{case}-{block + lookahead}"
            path.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
            sf.write(path.with_suffix(".wav"), audio, model.sampling_rate)
            print(json.dumps(report), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--rolling", action="store_true", help="Run the E2 rolling window trials")
    run(parser.parse_args())
