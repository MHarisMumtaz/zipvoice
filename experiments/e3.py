"""Compare unrestricted and clause-scheduled frozen OmniVoice generation."""

import argparse
import json
import math
import time
from pathlib import Path

import numpy as np
import soundfile as sf
import torch
from omnivoice import OmniVoice
from omnivoice.models.omnivoice import OmniVoiceGenerationConfig, _combine_text

from e0 import CASES, REFERENCE_TEXT
from e1 import generate_blocks


def frame_boundaries(weights, total):
    if not weights or min(weights) <= 0 or total < len(weights):
        raise ValueError("Each clause must have a positive duration and at least one frame")
    remaining = total - len(weights)
    cumulative = 0
    boundaries = [0]
    for index, weight in enumerate(weights, start=1):
        cumulative += weight
        boundaries.append(index + remaining * cumulative // sum(weights))
    return boundaries


def text_schedule(model, task, config, clauses, *, final_frames_from_first=0):
    text = " ".join(clauses)
    if task.texts[0] != text:
        raise ValueError("Clause schedule requires matching preprocessed text")
    target = task.target_lens[0]
    reference = task.ref_audio_tokens[0]
    reference_text = task.ref_texts[0]
    reference_frames = reference.shape[-1] if reference is not None else 0
    weights = [model._estimate_target_tokens(clause, reference_text, reference_frames)
               for clause in clauses]
    boundaries = frame_boundaries(weights, target)
    if final_frames_from_first:
        if len(clauses) < 2 or not 0 < final_frames_from_first < boundaries[1]:
            raise ValueError("Frame transfer must leave a nonempty opening clause")
        boundaries[1:-1] = [boundary - final_frames_from_first for boundary in boundaries[1:-1]]

    combined = _combine_text(text, reference_text)
    if not combined.endswith(text):
        raise ValueError("Cannot locate target clauses in the prepared transcript")
    wrapped = f"<|text_start|>{combined}<|text_end|>"
    encoded = model.text_tokenizer(wrapped, return_offsets_mapping=True)
    prepared = model._prepare_inference_inputs(
        text, target, reference_text, reference, task.langs[0], task.instructs[0], config.denoise
    )["input_ids"]
    conditioning = prepared.shape[-1] - target
    token_end = conditioning - reference_frames
    token_start = token_end - len(encoded.input_ids)
    if token_start < 0 or prepared[0, 0, token_start:token_end].tolist() != encoded.input_ids:
        raise ValueError("Clause offsets do not match OmniVoice's actual inference IDs")

    clause_start = len("<|text_start|>") + len(combined) - len(text)
    columns = []
    for clause in clauses:
        clause_end = clause_start + len(clause)
        indices = [token_start + index for index, (left, right) in enumerate(encoded.offset_mapping)
                   if right > left and left < clause_end and right > clause_start]
        if not indices:
            raise ValueError("A clause has no aligned text tokens")
        columns.append(indices)
        clause_start = clause_end + 1

    schedule = torch.ones((target, conditioning), device=model.device, dtype=torch.bool)
    text_columns = sorted(set().union(*columns))
    plan = []
    for index, own_columns in enumerate(columns):
        start, end = boundaries[index:index + 2]
        schedule[start:end, text_columns] = False
        schedule[start:end, own_columns] = True
        plan.append({"start_frame": start, "end_frame": end, "text_tokens": len(own_columns)})
    return schedule, plan


def restrict_schedule_rows(schedule, plan, languages, bias_language):
    """Leave rows of other languages unrestricted."""
    if len(plan) != len(languages):
        raise ValueError("Clause languages do not match the frame schedule")
    result = schedule.clone()
    for clause, language in zip(plan, languages, strict=True):
        if language != bias_language:
            start, end = clause["start_frame"], clause["end_frame"]
            result[start:end] = True
    return result


@torch.inference_mode()
def run(args):
    model = OmniVoice.from_pretrained(
        str(args.model.resolve()), device_map="mps", dtype=torch.float16
    ).eval()
    reference_text = (
        args.reference_transcript.read_text().strip() if args.reference_transcript else REFERENCE_TEXT
    )
    if not reference_text:
        raise ValueError("Reference transcript is empty")
    prompt = model.create_voice_clone_prompt(ref_audio=str(args.reference), ref_text=reference_text)
    config = OmniVoiceGenerationConfig(num_step=12)
    args.output.mkdir(parents=True, exist_ok=True)
    for case, fragments in CASES.items():
        if args.case is not None and case != args.case:
            continue
        clauses = [text for _, _, text in fragments]
        task = model._preprocess_all(text=" ".join(clauses), voice_clone_prompt=prompt)
        if not 0 < task.target_lens[0] <= 200:
            raise ValueError("Prompt is outside the declared frame budget")
        started = time.perf_counter()
        schedule, plan = text_schedule(
            model, task, config, clauses, final_frames_from_first=args.final_frames_from_first or 0
        )
        if args.bias_language is not None:
            languages = [language for _, language, _ in fragments]
            schedule = restrict_schedule_rows(schedule, plan, languages, args.bias_language)
            for clause, language in zip(plan, languages, strict=True):
                clause.update(language=language, bias_enabled=(language == args.bias_language))
        torch.mps.synchronize()
        schedule_setup_s = time.perf_counter() - started
        variants = (("control", None, None), ("scheduled", schedule, None))
        if args.penalties is not None:
            variants = tuple(
                (
                    f"bias-{penalty:g}",
                    torch.zeros_like(schedule, dtype=model.dtype).masked_fill_(~schedule, -penalty),
                    penalty,
                )
                for penalty in args.penalties
            )
        if args.full_grid_control:
            variants = (("full-grid", None, None), *variants)
        for variant, attention, penalty in variants:
            full_grid = variant == "full-grid"
            if args.final_frames_from_first is not None:
                variant += f"-shift-{args.final_frames_from_first}"
            torch.manual_seed(42)
            started = time.perf_counter()
            if full_grid:
                tokens = model._generate_iterative(task, config)[0]
                torch.mps.synchronize()
                commits = [{"frames": tokens.shape[-1], "seconds": time.perf_counter() - started}]
            else:
                tokens, commits = generate_blocks(
                    model, task, config, 36, lookahead=36, history=48, text_attention=attention
                )
            pcm = model._decode_and_post_process(tokens, task.ref_rms[0], config)
            if not np.isfinite(pcm).all() or not np.any(pcm):
                raise RuntimeError("Invalid or silent waveform")
            report = {
                "case": case,
                "variant": variant,
                "target_frames": task.target_lens[0],
                "window_frames": task.target_lens[0] if full_grid else 72,
                "hop_frames": task.target_lens[0] if full_grid else 36,
                "max_history_frames": 0 if full_grid else 48,
                "steps": config.num_step,
                "schedule": plan if attention is not None else None,
                "schedule_setup_s": schedule_setup_s if attention is not None else None,
                "commits": commits,
                "audio_s": pcm.size / model.sampling_rate,
                "generation_decode_s": time.perf_counter() - started,
            }
            if penalty is not None:
                report["other_clause_attention_penalty"] = penalty
            if args.bias_language is not None and attention is not None:
                report["bias_language"] = args.bias_language
            if args.final_frames_from_first is not None:
                report["final_frames_from_first"] = args.final_frames_from_first
            path = args.output / f"{case}-{variant}"
            path.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
            sf.write(path.with_suffix(".wav"), pcm, model.sampling_rate)
            print(json.dumps(report), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reference-transcript", type=Path)
    parser.add_argument("--full-grid-control", action="store_true")
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--final-frames-from-first", type=int)
    parser.add_argument("--penalties", type=float, nargs="+", help="Run finite additive schedules")
    parser.add_argument(
        "--bias-language", choices=("en", "ur"), help="Apply bias only to frames of this language"
    )
    arguments = parser.parse_args()
    if arguments.final_frames_from_first is not None and arguments.final_frames_from_first < 0:
        parser.error("--final-frames-from-first must be nonnegative")
    if arguments.bias_language is not None and arguments.penalties is None:
        parser.error("--bias-language requires --penalties")
    if arguments.penalties is not None and (
        len(set(arguments.penalties)) != len(arguments.penalties)
        or any(not math.isfinite(p) or not 0 <= p <= 65504 for p in arguments.penalties)
    ):
        parser.error("penalties must be distinct, finite, nonnegative float16 values")
    run(arguments)
