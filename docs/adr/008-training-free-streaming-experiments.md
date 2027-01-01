# ADR 008 — Training-free streaming experiments with a VoXtream3 reference

Status: Pending

Evidence: [E0](../experiments/e0.md) compares the unchanged baselines and VoXtream3. [E1](../experiments/e1.md) and [E2](../experiments/e2.md) measured frozen strict blocks and rolling windows on full text. The [hard](../experiments/e3.md) and [soft](../experiments/e3-soft.md) E3 attention schedules failed to preserve the English clause and Urdu time together. [English-only bias](../experiments/e3-asymmetric.md) recovered the English clause. Increasing the [closing-clause frame allocation](../experiments/e3-duration.md) did not recover an exact Urdu time in the speech screen. Further training-free experiments and continuous PCM verification remain pending.
Milestones: [1](../milestones/MILESTONE-01.md), [2](../milestones/MILESTONE-02.md)
Dependencies: [001](001-isolated-research-baseline.md), [002](002-streaming-contract-and-benchmarks.md)
Supersedes: [006](006-adaptation-and-distillation.md)

## Context
The research direction explicitly excludes fine-tuning. The aim is to discover whether inference algorithms and reproducible direct tensor edits can make OmniVoice full-stream while preserving its speech capabilities. Success is unknown. VoXtream3 supplies an existing full-stream reference, including Urdu; it does not establish that OmniVoice can inherit its behavior without training.

## Decision
Do not train or fine-tune models, adapters, learned prompts, alignment predictors or replacement heads. Do not use backpropagation, distillation, or data-fitted weight updates under another name. Allow development-set selection of declared inference configurations and deterministic analytically specified tensor transformations under ADR 005. Log every evaluated configuration and budget; keep held-out data locked until selection.

Pin and reproduce original OmniVoice and VoXtream3 independently. Use VoXtream3 as a behavioral and architectural reference, not an automatic replacement for OmniVoice or a source of compatible weights. Study incremental text consumption, language-tagged phonemes, text/audio scheduling, persistent acoustic state, streaming codec decoding and backpressure. Record what is model-specific. Test Pakistani Urdu and Urdu-English directly; language support alone is not a quality result. Prompt caching, cold/warm state, input schedules and precision must be explicit in comparisons.

Run the following bounded experiments, with one mechanism changed at a time:

| Experiment | Hypothesis and implementation sketch | Evidence and stop condition |
|---|---|---|
| E0: baselines and feasibility | Offline OmniVoice, pseudo-stream control and unmodified full-stream VoXtream3 establish quality/timing references. Audit duration, position layout, attention dependencies and codec safe emission before modification. | Reproduce each runnable path; record missing device support or failed language/frontend cases. Do not infer local performance from published figures. |
| E1: frozen block-causal inference | Existing weights may tolerate bounded block refinement with immutable past acoustic tokens and only received text. Begin with full text as a diagnostic, then restrict input visibility. | Audit every attention path, including text representations that could leak future acoustic state. Stop configuration expansion when the declared budget is exhausted without usable intelligibility. |
| E2: rolling diffusion with delayed commitment | A fixed-size active acoustic window may preserve useful bidirectional context better than a strict block mask. Recondition on a bounded immutable acoustic prefix, refine only uncommitted frames, and emit the oldest safe frames. | All text must already have arrived. No invented future text. Record window size, commit delay, codec lookahead and prefix re-encoding cost. Reject revised emitted samples, sentence restarts, unbounded recomputation, or delays/quality outside the gates. |
| E3: inference-time control | Declared rule-based duration bounds, guidance/refinement schedules and position/mask rules may reduce observed alignment or throughput failures without learning new parameters. | Include no-control and matched-compute controls. Reject controls that skip/repeat words, guess ambiguous numbers, hide silence, or require inaccessible future input. |
| E4: direct weight-space edits | A specific diagnosed failure may admit a small deterministic analytical tensor transformation. | Use ADR 005 identity, perturbation, rollback and norm controls; compare to the best unchanged-weight inference candidate. No fitted delta or learned surrogate. |

E1 and E2 are alternatives, not mandatory layers to stack. Their latency/quality tradeoff must be measured before combination. E4 is optional: a successful unchanged-weight algorithm may qualify on its own. Before each experiment, record its hypothesis, development examples, baseline, seeds, parameter/configuration range, maximum trials and compute budget, pass/fail rule and next decision. No paid compute booking is authorized by this plan.

## Consequences and verification
Preserve the full-stream and multilingual gates in ADR 002. A rolling window counts only when a single session advances continuous acoustic state and PCM before input completion, without restarting independent clauses. Check bounded memory, codec boundaries, cancellation, starvation, and identical emitted prefixes under identical arrival histories and randomness followed by different later input. Full-text diagnostic output is not a full-stream result.

Report implementation provenance separately from novelty: reference mechanisms, our modification, and the measured effect. Call a method a proposed hypothesis until evidence supports it; a novelty claim also requires a literature comparison. A failed training-free conversion is a valid no-go result and does not authorize training. Completion requires reproducible experiment reports and evidence links, not this document alone.

References: [VoXtream3 model card](https://huggingface.co/herimor/voxtream3), [source and streaming interface](https://github.com/herimor/voxtream), [paper](https://arxiv.org/abs/2612.07804). The model card declares CC-BY-NC-4.0 weights; pin and record code, weights and auxiliary artifact licenses separately.
