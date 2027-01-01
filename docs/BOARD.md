# Architecture decision board

| ADR | Title | Reference | Dependency | Status |
|---|---|---|---|---|
| 001 | Isolated and pinned research environment | [ADR 001](adr/001-isolated-research-baseline.md) · [E0 evidence](experiments/e0.md) · [M1](milestones/MILESTONE-01.md) | — | Completed |
| 002 | Benchmark and full-stream contract | [ADR 002](adr/002-streaming-contract-and-benchmarks.md) · [M1](milestones/MILESTONE-01.md) | 001 | Pending |
| 003 | Block-causal masked diffusion | [ADR 003](adr/003-block-causal-diffusion.md) · [E1 evidence](experiments/e1.md) · [M1](milestones/MILESTONE-01.md) | 001, 002 | Pending |
| 004 | Stateful incremental text and codec output | [ADR 004](adr/004-stateful-text-and-codec-stream.md) · [PCM commit evidence](experiments/pcm-commit.md) · [M1](milestones/MILESTONE-01.md) | 002, 003 | Pending |
| 005 | Reproducible weight-space program | [ADR 005](adr/005-weight-space-programming.md) · [M2](milestones/MILESTONE-02.md) | 003, 004 | Pending |
| 006 | Matched adaptation and distillation comparison (superseded by 008; no training) | [ADR 006](adr/006-adaptation-and-distillation.md) | Historical; superseded by 008 | Deprecated |
| 007 | Qualification and versioned release | [ADR 007](adr/007-qualification-and-release.md) · [M2](milestones/MILESTONE-02.md) | 002, 004, 008; 005 if weight edits are used | Pending |
| 008 | Training-free streaming experiments with a VoXtream3 reference | [ADR 008](adr/008-training-free-streaming-experiments.md) · [E3 Urdu reference comparison](experiments/e3-urdu-reference.md) · [M1](milestones/MILESTONE-01.md) · [M2](milestones/MILESTONE-02.md) | 001, 002 | Pending |

**Status definitions:** Pending = proposed or implementation/verification outstanding; Completed = implemented and verified with evidence; Deprecated = superseded, with reason and successor reference. Keep each ADR status and this board synchronized. Dependencies must be satisfied before a dependent decision can be completed. A failed experiment is documented honestly; it is not a qualified model release.
