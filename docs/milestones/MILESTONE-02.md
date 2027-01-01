# Milestone 2 — Training-free experiments and qualification

Status: Pending | Candidate family: v0.2.0-exp.N

[E2 rolling-window feasibility test](../experiments/e2.md) · [E3 clause-to-frame schedule](../experiments/e3.md) · [E3 English-only attention bias](../experiments/e3-asymmetric.md)

## Objective
Improve the measured Milestone 1 streaming candidate while retaining multilingual intelligibility, natural prosody and consented voice similarity. Discover and test training-free inference methods, with optional deterministic analytical weight edits. No fine-tuning, training, distillation, learned adapters/prompts or data-fitted weight updates.

## ADRs (implementation order)

| ADR | Deliverable |
|---|---|
| [008 — Training-free streaming experiments](../adr/008-training-free-streaming-experiments.md) | VoXtream3 reference, rolling-window and inference-control experiments with ablations |
| [005 — Reproducible weight-space program](../adr/005-weight-space-programming.md) | Optional deterministic analytical weight edits and evaluation |
| [007 — Qualification and versioned release](../adr/007-qualification-and-release.md) | Multilingual test report and explicit release decision |

## Tasks

- [ ] Review Milestone 1 failures; prioritize one mechanism at a time. Pin the OmniVoice baseline, frozen-weight architecture candidate and unmodified VoXtream3 reference. Predeclare maximum trials and compute for each hypothesis.
- [ ] Analyze checkpoint tensor names/shapes, attention and output projections, normalization, and activations on development examples. Define measurable hypotheses before editing. Preserve the original bytes.
- [ ] Test ADR 008 rolling-window refinement and inference-time duration/guidance/position controls as separate hypotheses. Compare with strict block-causal inference and matched-compute/no-control ablations. Bound active acoustic history, delay and recomputation; never revise emitted audio or invent future text.
- [ ] If failure analysis supports a tensor-level hypothesis, write deterministic analytical weight-space programs that generate reproducible sparse/structured deltas. Run identity, size-matched perturbation, causality and rollback tests. Evaluate edits on development data only; record tensors, parameter fraction, norms, seed, hashes, script revision and compute budget. Skip this track if unchanged-weight methods suffice.
- [ ] Re-run the locked benchmark on unseen prompts and voices; report per-language quality, first-audio latency, sustained throughput, underruns, cancellations, duration/number accuracy, memory and cold/warm comparisons. Have native listeners review Urdu-English code-switching and the other target languages.
- [ ] Tag each candidate; store changelog, code, exact configuration and benchmark results in this repository. Keep checkpoints/deltas locally or in an authorized artifact store with recorded checksum and applicable license. Release the best qualified version only if all gates pass; otherwise publish a no-go report and recommended next experiment.

## Acceptance and handoff

Use the same frozen held-out test suite and metrics from ADR 002 after development-only candidate selection. A new inference method or direct-weight edit succeeds only if it measurably improves its declared control without violating causal streaming or material quality gates. Report the unmodified VoXtream3 reference separately from OmniVoice-derived candidates. Do not claim improvement across all 646 OmniVoice languages from a subset. Selection is evidence-based, even if the best approach leaves every weight unchanged. Failure does not authorize fine-tuning.

Deliverables: reproducible inference experiments and ablations, optional weight-edit programs, immutable artifact manifest, candidate tags, comparative benchmark report, and release or no-go decision. A standalone release is not authorization to attach to Guftara; integration is a separate decision.
