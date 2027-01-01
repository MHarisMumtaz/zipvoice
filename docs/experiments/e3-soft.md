# E3 soft clause attention

Hypothesis: finite penalties on attention to other clauses may recover the English phrase while preserving the surrounding Urdu and the exact appointment time. Use both E3 full-text prompts and the existing frozen checkpoint, reference, seed and frame allocations. Keep the same 72-frame window, 36-frame hop, 48-frame history and 12 refinement steps. Budget six generations up to 200 target frames each. For each prompt run additive penalties of 0, 1 and 3 on other-clause target text keys. The zero-penalty run checks whether the additive representation matches the prior unrestricted control. Compare with the saved hard-mask run and the original full-grid speech screen.

Apply the penalty before attention softmax only to conditional acoustic queries looking at other clauses. All text clauses remain visible. Same-clause attention, the prompt, acoustic context and unconditional padding rules stay fixed. Verify the mask and capped context, then screen both outputs with the same evaluator. Advance only if the English phrase, appointment day and exact times survive, with native listening still required. Report token commit and offline waveform generation separately from playable stream latency.

## Results

All six runs produced mono 24 kHz audio and committed the complete acoustic grid without rewriting the committed prefix. Both zero-penalty waveforms matched their saved unrestricted controls byte for byte. A local model stub checked the exact conditional penalties, their crop across windows, hard padding in the unconditional branch and the final flush.

| Trial | Prompt | First token commit | Generation and offline decode | Output duration | Total RTF |
| --- | --- | ---: | ---: | ---: | ---: |
| `v0.1.0-exp.11` zero penalty | Urdu | 1.671 s | 3.604 s | 3.76 s | 0.96 |
| `v0.1.0-exp.12` penalty 1 | Urdu | 1.470 s | 3.272 s | 3.76 s | 0.87 |
| `v0.1.0-exp.13` penalty 3 | Urdu | 1.488 s | 3.353 s | 3.56 s | 0.94 |
| `v0.1.0-exp.11` zero penalty | Mixed | 1.604 s | 5.984 s | 4.95 s | 1.21 |
| `v0.1.0-exp.12` penalty 1 | Mixed | 1.649 s | 5.847 s | 5.34 s | 1.10 |
| `v0.1.0-exp.13` penalty 3 | Mixed | 1.629 s | 5.854 s | 5.60 s | 1.05 |

These measurements exclude setup and schedule construction. First token commit does not measure playable audio. Single runs on this M2 Pro are insufficient for latency percentiles. All three mixed runs took longer than real time.

```sh
HF_HOME="$PWD/.data/hf" HF_HUB_OFFLINE=1 .data/setup/omnivoice/venv/bin/python experiments/e3.py .data/models/omnivoice .data/reference-smoke.wav .data/runs/e3-soft --penalties 0 1 3
HF_HOME="$PWD/.data/hf" HF_HUB_OFFLINE=1 .data/setup/asr/venv/bin/python experiments/e1_transcribe.py .data/models/e1-asr .data/runs/e3-soft --variants bias-0 bias-1 bias-3
```

The model and evaluator use the [E1 pins](e1.md). The [soft-schedule evidence](e3-soft-data/) contains the timing traces and recognition output.

## Speech screen and decision

With penalty 1, the mixed transcript retained the full closing time (10:30) and omitted the English clause. With penalty 3, the recognizer returned Urdu-script phonetics for “please confirm your,” then jumped to the minutes without the hour. The original hard mask recovered a longer English phrase while also losing the hour. For the Urdu-only prompt, penalty 1 retained the time and did not clearly retain the appointment day. Penalty 3 produced an incomplete transcript. These are automatic screening results without native listening.

Neither finite penalty met the content gate. The matched runs show the same tradeoff as the hard mask, so do not advance a global clause penalty to incremental text. A bounded follow-up would test an asymmetric schedule that applies the English clause bias only to its own frames, leaving Urdu frame attention unrestricted. Keep the zero-penalty control and require both the full English clause and exact Urdu values before spending effort on a continuous PCM path.
