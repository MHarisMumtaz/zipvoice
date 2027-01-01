"""Screen acoustic diffusion outputs with a local multilingual ASR checkpoint."""

import argparse
import json
from importlib.metadata import version
from pathlib import Path

import av
import numpy as np
from faster_whisper import WhisperModel


def read_pcm(path: Path) -> np.ndarray:
    resampler = av.AudioResampler(format="fltp", layout="mono", rate=16000)
    with av.open(str(path)) as container:
        frames = [chunk.to_ndarray().ravel() for frame in container.decode(audio=0)
                  for chunk in resampler.resample(frame)]
    frames.extend(chunk.to_ndarray().ravel() for chunk in resampler.resample(None))
    return np.concatenate(frames)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("model", type=Path)
    parser.add_argument("runs", type=Path)
    parser.add_argument("--case", choices=("urdu", "mixed"))
    selection = parser.add_mutually_exclusive_group()
    selection.add_argument("--blocks", nargs="+", type=int)
    selection.add_argument("--variants", nargs="+")
    args = parser.parse_args()
    variants = args.variants or [str(block) for block in (args.blocks or [0, 24, 48])]
    recognizer = WhisperModel(str(args.model), device="cpu", compute_type="int8", cpu_threads=4)
    results = {}
    for case in ((args.case,) if args.case else ("urdu", "mixed")):
        for variant in variants:
            stem = f"{case}-{variant}"
            segments, _ = recognizer.transcribe(
                read_pcm(args.runs / f"{stem}.wav"),
                language="ur",
                beam_size=5,
                condition_on_previous_text=False,
                vad_filter=False,
            )
            results[stem] = " ".join(segment.text.strip() for segment in segments).strip()
    report = {"faster_whisper": version("faster-whisper"), "ctranslate2": version("ctranslate2"),
              "language": "ur", "device": "cpu", "compute_type": "int8", "transcripts": results}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
