"""Measure changes to decoded PCM when known acoustic tokens are extended."""

import argparse
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("codec", type=Path)
    parser.add_argument("reference", type=Path)
    args = parser.parse_args()

    import torch
    from omnivoice.utils.audio import load_audio
    from transformers import HiggsAudioV2TokenizerModel

    codec = HiggsAudioV2TokenizerModel.from_pretrained(str(args.codec), local_files_only=True)
    codec.eval()
    hop = codec.config.hop_length
    rate = codec.config.sample_rate
    source = torch.from_numpy(load_audio(str(args.reference), rate))
    source = source[..., : source.shape[-1] // hop * hop]

    with torch.inference_mode():
        codes = codec.encode(source.unsqueeze(0)).audio_codes
        count = codes.shape[-1]
        if count < 4:
            raise ValueError("Reference is too short for codec prefix comparisons")
        full = codec.decode(codes).audio_values.flatten().float()
        comparisons = []
        for length in (count // 4, count // 2, 3 * count // 4):
            prefix = codec.decode(codes[..., :length]).audio_values.flatten().float()
            if not 0 < prefix.numel() <= full.numel():
                raise ValueError("Unexpected codec output length")
            difference = (prefix - full[: prefix.numel()]).abs()
            above = (difference > 1e-5).nonzero()
            first = int(above[0, 0]) if above.numel() else prefix.numel()
            comparisons.append(
                {
                    "frames": length,
                    "samples": prefix.numel(),
                    "first_difference_sample_at_1e-5": first,
                    "unstable_tail_ms": 1000 * (prefix.numel() - first) / rate,
                    "peak_difference": float(difference.max()),
                }
            )
    print(json.dumps({"sample_rate": rate, "codec_hop": hop, "comparisons": comparisons}, indent=2))


if __name__ == "__main__":
    main()
