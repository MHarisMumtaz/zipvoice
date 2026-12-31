# ZipVoice

Independent research into adapting OmniVoice for real-time multilingual text-to-speech. The objective is continuous audio from incremental text, preserving speech quality and voice cloning. This repository is not connected to a running Guftara deployment and is not the upstream project of the same name.

## Research roadmap

1. [Milestone 1 — Streaming architecture and unchanged-weight baseline](docs/milestones/MILESTONE-01.md)
2. [Milestone 2 — Training-free experiments and qualification](docs/milestones/MILESTONE-02.md)

Research uses inference-only algorithms and optional deterministic analytical weight edits; no fine-tuning or training. [ADR 008](docs/adr/008-training-free-streaming-experiments.md) defines the experiment matrix with [VoXtream3](https://huggingface.co/herimor/voxtream3) as the primary full-stream reference.

[ADR board](docs/BOARD.md) · [Research terminology](CONTEXT.md) · [Agent instructions](AGENTS.md)

The roadmap is planned, not implemented. No model has been benchmarked or released yet.
