"""Emit PCM from committed OmniVoice acoustic frames during full-text generation."""

import argparse
from contextlib import redirect_stdout
import json
from pathlib import Path
import sys
import time
import wave

import torch
from omnivoice import OmniVoice
from omnivoice.models.omnivoice import OmniVoiceGenerationConfig

from e0 import CASES, REFERENCE_TEXT
from e1 import generate_blocks
from pcm_output import PCMOutput, minimum_start_delay

MAX_FRAMES = 200
WINDOW_FRAMES = 72


@torch.inference_mode()
def run(args, raw_sink):
    model = OmniVoice.from_pretrained(
        str(args.model.resolve()), device_map="mps", dtype=torch.float16
    ).eval()
    transcript = args.reference_transcript.read_text().strip() if args.reference_transcript else REFERENCE_TEXT
    if not transcript:
        raise ValueError("Reference transcript is empty")
    reference = model.create_voice_clone_prompt(ref_audio=str(args.reference), ref_text=transcript)
    config = OmniVoiceGenerationConfig(num_step=args.steps)
    codec = model.audio_tokenizer
    rate, hop = model.sampling_rate, codec.config.hop_length
    if rate != 24000 or hop != 960:
        raise ValueError("Unexpected codec sample rate or frame hop")
    args.output.mkdir(parents=True, exist_ok=True)
    for case in ((args.case,) if args.case else CASES):
        text = " ".join(fragment for _, _, fragment in CASES[case])
        task = model._preprocess_all(text=text, voice_clone_prompt=reference)
        if not 0 < task.target_lens[0] <= MAX_FRAMES:
            raise ValueError("Prompt is outside the acoustic frame budget")
        output = PCMOutput(hop, args.holdback_frames, MAX_FRAMES)
        history = []
        events = []
        queued_until = None
        complete = False
        torch.manual_seed(42)
        started = time.perf_counter()

        with wave.open(str(args.output / f"{case}.wav"), "wb") as wav:
            wav.setparams((1, 2, rate, 0, "NONE", "not compressed"))

            def on_commit(tokens, final):
                nonlocal queued_until
                commit_s = time.perf_counter() - started
                history.append(tokens.to(codec.device))
                prefix = torch.cat(history, dim=-1)
                pcm = codec.decode(prefix.unsqueeze(0)).audio_values.flatten().float().cpu().numpy()
                chunk = output.accept(pcm, prefix.shape[-1], final=final)
                ready_s = time.perf_counter() - started
                event = {
                    "acoustic_frames": prefix.shape[-1], "acoustic_commit_s": commit_s,
                    "decode_and_check_s": ready_s - commit_s, "final": final,
                    "refinement_step_budget": (args.first_window_steps or args.steps)
                    if not events else args.steps,
                }
                if chunk is not None:
                    gap = 0.0 if queued_until is None else max(0.0, ready_s - queued_until)
                    queued_until = max(ready_s, queued_until or 0.0) + chunk.length / rate
                    event.update(pcm_offset=chunk.offset, pcm_samples=chunk.length,
                                 pcm_ready_s=ready_s, simulated_gap_s=gap)
                    wav.writeframesraw(chunk.samples)
                    if raw_sink is not None:
                        raw_sink.write(chunk.samples)
                        raw_sink.flush()
                events.append(event)

            try:
                generate_blocks(
                    model, task, config, args.hop_frames, lookahead=WINDOW_FRAMES - args.hop_frames,
                    history=48, on_commit=on_commit,
                    first_window_steps=args.first_window_steps,
                )
                complete = output.closed and len(output.emitted) == task.target_lens[0] * hop * 2
                if not complete:
                    raise RuntimeError("Final flush did not emit the full raw waveform")
            finally:
                packets = [(event["pcm_ready_s"], event["pcm_samples"])
                           for event in events if "pcm_samples" in event]
                report = {
                    "case": case, "completed": complete, "sample_rate": rate,
                    "refinement_steps": args.steps,
                    "first_window_steps": args.first_window_steps or args.steps,
                    "window_frames": WINDOW_FRAMES, "hop_frames": args.hop_frames,
                    "holdback_frames": args.holdback_frames, "max_pcm_drift_lsb": output.max_drift,
                    "minimum_observed_start_delay_s": minimum_start_delay(packets, rate),
                    "pcm_before_final_acoustic_commit": any(
                        "pcm_samples" in event and not event["final"] for event in events
                    ),
                    "events": events,
                }
                (args.output / f"{case}.json").write_text(json.dumps(report, indent=2) + "\n")
                print(json.dumps(report), flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--reference-transcript", type=Path)
    parser.add_argument("--holdback-frames", type=int, default=16)
    parser.add_argument("--steps", type=int, default=12, help="Refinement steps per acoustic window")
    parser.add_argument("--first-window-steps", type=int, help="Override steps in the opening acoustic window")
    parser.add_argument("--hop-frames", type=int, default=36, help="Frames to commit per rolling window")
    parser.add_argument("--case", choices=CASES)
    parser.add_argument("--stdout-pcm", action="store_true", help="Send raw PCM to a player")
    args = parser.parse_args()
    if not 0 <= args.holdback_frames < MAX_FRAMES:
        parser.error("holdback must be between 0 and 199 codec frames")
    if not 1 <= args.steps <= 32:
        parser.error("steps must be between 1 and 32")
    if args.first_window_steps is not None and not 1 <= args.first_window_steps <= 32:
        parser.error("first window steps must be between 1 and 32")
    if not 1 <= args.hop_frames < WINDOW_FRAMES:
        parser.error(f"hop must be between 1 and {WINDOW_FRAMES - 1} codec frames")
    if args.stdout_pcm and not args.case:
        parser.error("--stdout-pcm requires selecting one --case")
    raw_sink = sys.stdout.buffer if args.stdout_pcm else None
    with redirect_stdout(sys.stderr if args.stdout_pcm else sys.stdout):
        run(args, raw_sink)
