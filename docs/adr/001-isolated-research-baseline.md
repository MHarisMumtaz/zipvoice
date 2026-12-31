# ADR 001 — Isolated and pinned research environment

Status: Completed
Milestone: [1](../milestones/MILESTONE-01.md)
Dependencies: None

## Context
OmniVoice is a multilingual, masked-diffusion TTS model. Current speech quality is valuable; production and research must not be coupled.

## Decision
Use a separate repository and Python/uv environment; pin source, model, audio tokenizer/codec and framework versions with checksums, immutable original tensors and a reproducible device/config manifest. Inspect the relevant upstream implementation and record the actual attention, duration-estimation, diffusion and codec contracts before editing. Provide a standalone command-line harness; an optional local-only test endpoint must use a non-Guftara port.

## Alternatives
Modify Guftara in place (rejected: unstable demo path); start from another model (comparison only: would abandon current model capabilities); train from scratch (unnecessary before measuring adaptation).

## Consequences and verification
Keep public/private artifacts separate. The official public OmniVoice checkpoint has non-commercial terms; any separate authorization and redistribution scope must be recorded privately when applicable. Do not publish private reference audio, raw weights or a third party's licensed artifacts. Baseline fixture replay must pass without changing checkpoint bytes. Record exact versions, hashes, license metadata, hardware, precision and seed.

References: [OmniVoice source](https://github.com/k2-fsa/OmniVoice), [paper](https://arxiv.org/abs/2604.00688), [model card](https://huggingface.co/k2-fsa/OmniVoice).

Evidence: [E0 smoke run](../experiments/e0.md) records the isolated environment, pinned source and checkpoint checksums, source inspection, successful offline fixture generation and the raw codec probe.
