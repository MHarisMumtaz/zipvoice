# Changelog

## Unreleased

- Add an experimental acoustic commit size option and measure its effect on the first PCM chunk and playback gaps.

- Allow a separate refinement budget for the opening acoustic window and verify that its committed PCM matches the fixed-step control.

- Measure PCM delivery with lower refinement step budgets and report the extra startup buffer required by each recorded trace.

- Emit guarded PCM prefixes from committed OmniVoice acoustic frames and verify them on synthetic-reference prompts.

- Add a local Pakistani Urdu voice reference comparison with the full-grid and English-only rolling paths.

- Measure closing Urdu clause frame transfers at a fixed total duration against a byte-identical English-only control.

- Measure attention penalties that apply only to English-assigned frames, with Urdu-only and zero-penalty controls.

- Measure finite clause attention penalties against a byte-identical unrestricted control.

- Measure clause-to-frame attention scheduling against a matched rolling-window control on Urdu and mixed Urdu-English.

- Implement and measure two frozen rolling acoustic windows with bounded committed context and preserved position indices.

- Measure two frozen OmniVoice acoustic block schedules against the original full-grid control on Urdu and Urdu-English development prompts.

- Complete the E0 development smoke comparison and verify local Urdu and English phonemization with VoXtream3's existing eSpeak NG library.

- Start E0 with pinned model revisions, Urdu and Urdu-English replay, and a raw codec prefix probe.

- Revise the research roadmap to exclude training and fine-tuning, using VoXtream3 as the primary full-stream reference.
- Add ADR 008 with falsifiable frozen-weight block, rolling diffusion, inference-control and optional analytical weight-edit experiments.
- Deprecate unimplemented ADR 006; update milestone tasks, dependencies and qualification requirements. No model candidate has been implemented or benchmarked.
