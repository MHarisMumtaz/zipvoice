"""Commit bounded PCM prefixes without revising previously emitted samples."""

from dataclasses import dataclass

import numpy as np


@dataclass(frozen=True)
class PCMChunk:
    offset: int
    samples: bytes

    @property
    def length(self) -> int:
        return len(self.samples) // 2


def pcm16(samples: np.ndarray) -> np.ndarray:
    if samples.ndim != 1 or not np.isfinite(samples).all():
        raise ValueError("Expected finite mono PCM samples")
    return np.clip(np.rint(samples * 32768), -32768, 32767).astype("<i2")


def minimum_start_delay(packet_times: list[tuple[float, int]], sample_rate: int) -> float | None:
    """Extra startup buffering that would avoid every gap in an observed trace."""
    if not packet_times:
        return None
    first_ready = packet_times[0][0]
    delivered_samples = 0
    delay = 0.0
    for ready, length in packet_times:
        delay = max(delay, ready - first_ready - delivered_samples / sample_rate)
        delivered_samples += length
    return delay


class PCMOutput:
    """Accept successive raw decoder prefixes and hold back the uncertain tail."""

    def __init__(self, hop: int, holdback_frames: int, max_frames: int):
        if hop < 1 or not 0 <= holdback_frames < max_frames:
            raise ValueError("Invalid codec hop, holdback or frame limit")
        self.hop = hop
        self.holdback = holdback_frames * hop
        self.max_frames = max_frames
        self.frames = 0
        self.closed = False
        self.max_drift = 0
        self.emitted = b""

    def accept(self, decoded: np.ndarray, frames: int, *, final: bool) -> PCMChunk | None:
        if self.closed:
            raise RuntimeError("PCM output is closed")
        if not self.frames < frames <= self.max_frames:
            raise ValueError("Acoustic frame count must advance within the session limit")
        if decoded.shape != (frames * self.hop,):
            raise ValueError("Decoder length does not match the codec frame count")

        samples = pcm16(decoded)
        previous = np.frombuffer(self.emitted, dtype="<i2")
        offset = previous.size
        if offset:
            drift = np.abs(samples[:offset].astype(np.int32) - previous.astype(np.int32))
            self.max_drift = max(self.max_drift, int(drift.max()))
            if self.max_drift > 1:
                self.closed = True
                raise RuntimeError(f"Committed PCM drift reached {self.max_drift} LSB")

        self.frames = frames
        self.closed = final
        stop = len(samples) if final else len(samples) - self.holdback
        if stop <= offset:
            return None
        chunk = PCMChunk(offset, samples[offset:stop].tobytes())
        self.emitted += chunk.samples
        return chunk
