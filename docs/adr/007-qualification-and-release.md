# ADR 007 — Qualification and versioned release

Status: Pending
Milestone: [2](../milestones/MILESTONE-02.md)
Dependencies: [002](002-streaming-contract-and-benchmarks.md), [004](004-stateful-text-and-codec-stream.md), [008](008-training-free-streaming-experiments.md); [005](005-weight-space-programming.md) if weight edits are used

## Context
Research needs traceability and honest no-go outcomes. A tested candidate and a usable production release are different things.

## Decision
Each measured candidate gets a semantic prerelease version and annotated tag (v0.1.0-exp.N or v0.2.0-exp.N), linked to git SHA, exact artifacts/checksums, environment, benchmark and decision record. Push changes/tags as required in AGENTS.md. Publish code/config/report, not private data or unlicensed model files; store permitted weights/deltas outside git and document reproduction. Distinguish existing private model rights from the ability to redistribute derivative weights publicly. A final standalone v0.2.0 release requires all ADR 002 gates, causal streaming tests, native-listener qualification, reproducible installation and licensing scope. If none meet gates, publish the experimental findings, not a fictitious qualified release. Integration remains separately authorized.

## Alternatives
Overwrite one checkpoint or tag (loses reproducibility); attach experimental candidates to Guftara for testing (rejected); silently loosen thresholds after seeing held-out data (invalid).

## Consequences and verification
Use locked test fixtures, a repeatable verification command, model card and changelog. Required metrics include latency/RTF/gaps, critical digit accuracy, per-language quality, failure cases and rollback. Update the ADR board status with evidence; Deprecated requires successor/reason. Never infer broad language coverage solely from target-language results.
