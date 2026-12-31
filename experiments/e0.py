"""Measure baseline PCM production against a scripted text arrival schedule."""

import argparse
import json
import time
from dataclasses import dataclass, field
from pathlib import Path

REFERENCE_TEXT = "This synthetic voice is a reference for a streaming speech experiment."
CASES = {
    "urdu": [
        (0.0, "ur", "آپ کی ملاقات جمعرات کو ہے۔"),
        (3.0, "ur", "وقت صبح دس بج کر تیس منٹ ہے۔"),
    ],
    "mixed": [
        (0.0, "ur", "آپ کی ملاقات طے ہو گئی ہے۔"),
        (3.0, "en", "Please confirm your availability."),
        (4.0, "ur", "ملاقات دس بج کر تیس منٹ پر ہے۔"),
    ],
}
SAMPLE_RATE = 24000
FINISH_DELAY = 1.0


@dataclass
class Replay:
    case: str
    mode: str
    start: float = field(default_factory=time.perf_counter)
    events: list[dict] = field(default_factory=list)
    chunks: list = field(default_factory=list)
    frames: int = 0

    def relative_time(self) -> float:
        return time.perf_counter() - self.start

    def wait_until(self, seconds: float) -> None:
        time.sleep(max(0.0, seconds - self.relative_time()))

    def fragments(self):
        for arrival, language, text in CASES[self.case]:
            self.wait_until(arrival)
            self.events.append(
                {"kind": "read", "arrival_s": arrival, "s": self.relative_time(), "lang": language}
            )
            yield language, text
        self.wait_until(self.finish_at)
        self.events.append({"kind": "end_input", "s": self.relative_time()})

    @property
    def finish_at(self) -> float:
        return CASES[self.case][-1][0] + FINISH_DELAY

    def emit(self, pcm) -> None:
        import numpy as np

        frame = np.asarray(pcm, dtype=np.float32).reshape(-1)
        if not len(frame):
            return
        if not np.isfinite(frame).all():
            raise ValueError("Non-finite PCM")
        self.events.append(
            {"kind": "pcm", "s": self.relative_time(), "offset": self.frames, "samples": len(frame)}
        )
        self.frames += len(frame)
        self.chunks.append(frame.copy())

    def save(self, output: Path, *, completed: bool) -> None:
        import numpy as np
        import soundfile as sf

        first = next((event["s"] for event in self.events if event["kind"] == "pcm"), None)
        final_fragment = CASES[self.case][-1][0]
        report = {
            "case": self.case,
            "mode": self.mode,
            "completed": completed and bool(self.chunks),
            "sample_rate": SAMPLE_RATE,
            "first_pcm_s": first,
            "before_final_fragment": first is not None and first < final_fragment,
            "before_scheduled_end": first is not None and first < self.finish_at,
            "audio_s": self.frames / SAMPLE_RATE,
            "wall_s": self.relative_time(),
            "events": self.events,
        }
        name = output / f"{self.mode}-{self.case}"
        name.with_suffix(".json").write_text(json.dumps(report, indent=2) + "\n")
        if self.chunks:
            sf.write(name.with_suffix(".wav"), np.concatenate(self.chunks), SAMPLE_RATE)
        print(json.dumps({key: value for key, value in report.items() if key != "events"}), flush=True)


def omnivoice(args):
    import torch
    from omnivoice import OmniVoice

    dtype = torch.float16 if args.device == "mps" else torch.float32
    model = OmniVoice.from_pretrained(str(args.model), device_map=args.device, dtype=dtype)
    if model.sampling_rate != SAMPLE_RATE:
        raise ValueError("Unexpected OmniVoice sample rate")
    prompt = model.create_voice_clone_prompt(ref_audio=str(args.reference), ref_text=REFERENCE_TEXT)

    def generate(replay):
        if replay.mode == "offline":
            text = " ".join(text for _, text in replay.fragments())
            replay.emit(model.generate(text=text, voice_clone_prompt=prompt)[0])
        else:
            for _, text in replay.fragments():
                replay.emit(model.generate(text=text, voice_clone_prompt=prompt)[0])

    return generate


def voxtream(args):
    from voxtream.generator import SpeechGenerator, SpeechGeneratorConfig
    from voxtream.resources import find_file

    from voxtream_espeak import configure_espeak

    phonemizer = configure_espeak()
    print(f"VoXtream eSpeak backend: {phonemizer.backend_version}", flush=True)
    config = json.loads(Path(find_file("configs/generator.json")).read_text())
    rate = json.loads(Path(find_file("configs/speaking_rate.json")).read_text())
    config.update(model_repo=str(args.model), gguf=True, gguf_dir=str(args.model))
    model = SpeechGenerator(SpeechGeneratorConfig(**config), rate)
    if config["mimi_sr"] != SAMPLE_RATE:
        raise ValueError("Unexpected VoXtream3 sample rate")

    def generate(replay):
        for frame, _ in model.generate_stream(
            prompt_audio_path=args.reference, text=replay.fragments(), language="ur"
        ):
            replay.emit(frame)

    return generate


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("reference", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--mode", choices=("offline", "clauses", "voxtream"), required=True)
    parser.add_argument("--device", choices=("mps", "cpu"), default="cpu")
    args = parser.parse_args()
    args.model = args.model.resolve()
    args.reference = args.reference.resolve()
    args.output.mkdir(parents=True, exist_ok=True)

    import random

    import numpy as np
    import soundfile as sf
    import torch

    if sf.info(args.reference).frames == 0:
        raise ValueError("The reference audio has no samples")
    started = time.perf_counter()
    generate = voxtream(args) if args.mode == "voxtream" else omnivoice(args)
    print(json.dumps({"setup_s": time.perf_counter() - started, "torch": torch.__version__}), flush=True)
    for case in CASES:
        random.seed(42)
        np.random.seed(42)
        torch.manual_seed(42)
        replay = Replay(case, args.mode)
        completed = False
        try:
            generate(replay)
            completed = True
        finally:
            replay.save(args.output, completed=completed)
        if not replay.chunks:
            raise RuntimeError(f"No PCM produced for {case}")


if __name__ == "__main__":
    main()
