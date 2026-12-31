# ZipVoice research project

## Objective
Develop and evaluate an independent, streaming-native adaptation of OmniVoice. Preserve multilingual speech (especially Pakistani Urdu, mixed Urdu-English, English, Arabic and Malay), voice cloning, intelligibility and natural prosody. Accept incremental text and emit continuous PCM audio before the complete input is available. Do not confuse sentence-by-sentence WAV playback with true streaming.

## Research workflow
- Keep this repository independent from Guftara's running production code. Use original OmniVoice as the baseline. Review VoXtream3, ZONOS3-Mini and published block-causal diffusion techniques for architectural ideas; do not copy incompatible weights.
- Follow ADR 008: no training, fine-tuning, distillation, learned adapters/prompts or data-fitted weight updates. First test inference algorithms with original weights, using pinned VoXtream3 as the primary full-stream reference. Then optionally test deterministic analytical weight-space programs. Preserve original checkpoints and record exact revisions, seeds, dependencies, changes and licenses.
- Test with public or synthetic speech fixtures; never commit private voices, recordings, credentials, customer data, large checkpoints or generated audio. Check code and weight redistribution licenses separately. Keep attribution and notices.
- Measure time to first playable audio, sustained real-time factor, audio underruns/gaps, interruption, pronunciation (dates, times, numbers and code-switching), intelligibility, voice similarity and quality on the same held-out examples. Report actual hardware and results, including failures. Do not claim production readiness based only on unit tests.
- Keep implementation small and readable; add regression tests and document architectural decisions. Do not alter Guftara production services or deploy any candidate until explicitly approved and qualified.

## Git and release discipline
- Work in this repository only. Check git status and remote before changing anything; do not overwrite unrelated user changes or force-push.
- Commit each coherent, tested change promptly and push it to the configured origin. No uncommitted experimental work should be lost. If a test fails, record the result honestly; commit reproducible experimental code/results with clear status, never mark a failure as a qualified release.
- Give every benchmarked candidate a unique semantic version (start at v0.1.0; use prerelease identifiers for experimental trials, e.g. v0.1.0-exp.1). Record version, commit SHA, configuration, checkpoint hash and benchmark report. Create and push an annotated git tag for each tested candidate; distinguish experimental tags from verified releases.
- Maintain a changelog and benchmark results. Include clear acceptance criteria and compare candidates against the pinned baseline. A GitHub release must accurately identify what was tested and must not include private data or unlicensed model assets.
- Only promote a qualified release to Guftara after verified Urdu/multilingual quality, latency, continuous-stream behavior and licensing checks. No production integration by default.

## Planning records
- Execute [Milestone 1](docs/milestones/MILESTONE-01.md), then [Milestone 2](docs/milestones/MILESTONE-02.md). Each milestone links its own ADRs. Keep [the ADR board](docs/BOARD.md) synchronized with actual evidence and dependency status (Pending, Completed, Deprecated). Commit and push plan/board updates; tag tested candidates, not documentation-only changes.
