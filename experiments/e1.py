"""Full-text diagnostic for frozen OmniVoice acoustic blocks."""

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


def generate_blocks(model, task, config, block_frames):
    target = task.target_lens[0]
    prepared = model._prepare_inference_inputs(
        task.texts[0], target, task.ref_texts[0], task.ref_audio_tokens[0],
        task.langs[0], task.instructs[0], config.denoise,
    )
    ids = prepared["input_ids"]
    audio = prepared["audio_mask"]
    offset = ids.shape[-1] - target
    mask_id = model.config.audio_mask_id
    codes = model.config.num_audio_codebook
    penalty = torch.arange(codes, device=model.device).view(1, -1, 1) * config.layer_penalty_factor
    steps = _get_time_steps(
        t_start=0.0, t_end=1.0, num_step=config.num_step, t_shift=config.t_shift
    ).tolist()
    started = time.perf_counter()
    commits = []
    for start in range(0, target, block_frames):
        end = min(start + block_frames, target)
        prefix = ids[..., offset : offset + start].clone()
        active = ids[..., offset + start : offset + end]
        visible = offset + end
        batch = torch.full((2, codes, visible), mask_id, dtype=ids.dtype, device=model.device)
        batch[0] = ids[0, :, :visible]
        batch[1, :, :end] = ids[0, :, offset:visible]
        acoustic = torch.zeros((2, visible), dtype=torch.bool, device=model.device)
        acoustic[0] = audio[0, :visible]
        acoustic[1, :end] = True
        attention = torch.zeros((2, 1, visible, visible), dtype=torch.bool, device=model.device)
        attention[0] = True
        attention[1, :, :end, :end] = True
        diagonal = torch.arange(end, visible, device=model.device)
        attention[1, :, diagonal, diagonal] = True

        total = remaining = active.numel()
        for step, (left, right) in enumerate(zip(steps, steps[1:])):
            quota = remaining if step == config.num_step - 1 else min(
                int(np.ceil(total * (right - left))), remaining
            )
            if not quota:
                break
            logits = model(input_ids=batch, audio_mask=acoustic, attention_mask=attention).logits
            predicted, confidence = model._predict_tokens_with_scoring(
                logits[0:1, :, offset + start : visible].float(),
                logits[1:2, :, start:end].float(),
                config,
            )
            confidence = _gumbel_sample(confidence - penalty, config.position_temperature)
            confidence.masked_fill_(active != mask_id, -torch.inf)
            chosen = confidence.flatten().topk(quota).indices
            flat = active.flatten().clone()
            flat[chosen] = predicted.flatten()[chosen]
            active.copy_(flat.view_as(active))
            batch[0, :, offset + start : visible] = active[0]
            batch[1, :, start:end] = active[0]
            remaining -= quota

        if not torch.equal(ids[..., offset : offset + start], prefix):
            raise RuntimeError("Previously committed acoustic frames changed")
        if (active == mask_id).any().item():
            raise RuntimeError("Unfilled acoustic token at commit")
        commits.append({"frames": end, "seconds": time.perf_counter() - started})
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
        for block in (0, 24, 48):
            torch.manual_seed(42)
            started = time.perf_counter()
            if block:
                tokens, commits = generate_blocks(model, task, config, block)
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
            path = args.output / f"{case}-{block}"
            path.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
            sf.write(path.with_suffix(".wav"), audio, model.sampling_rate)
            print(json.dumps(report), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    run(parser.parse_args())
