# E3 English-only clause bias

Test whether restricting the bias to English-assigned acoustic frames keeps the Urdu time intact while recovering the English availability clause. Use the same frozen checkpoint, evaluator, seed, prompts, frame allocations, 72-frame window, 36-frame hop, 48-frame history and 12 steps as the previous E3 trials. Budget six generations, capped at 200 target frames each. Apply penalties of 0, 3 and 6 to other-clause target text only for queries assigned to English. Urdu-assigned queries retain the unrestricted attention matrix. Because the model retains acoustic context across windows, later Urdu audio can still be affected indirectly.

Use the mixed prompt for the content screen. Use the Urdu-only prompt as a negative control: its three WAVs should be byte-identical to the saved unrestricted waveform because there are no English-assigned frames. Also require the mixed zero-penalty waveform to match the saved control. Compare 3 against the saved global penalty 3 to isolate row selection. Penalty 6 tests a stronger bias within the same English-only rows.

The gate requires the full English clause and the exact closing Urdu time in the paired screen. Native listening, additional prompts and true PCM streaming remain separate checks.

## Results

All six runs completed with finite mono 24 kHz audio and reached their target frame counts without rewriting committed tokens. The traces show that the language selector targeted only frames [44, 88) in the mixed case and no frames in the Urdu-only case. The three Urdu-only WAVs and the mixed zero-bias WAV matched their original unrestricted controls byte for byte.

| Trial | Prompt | First token commit | Generation and offline decode | Output duration | Total RTF |
| --- | --- | ---: | ---: | ---: | ---: |
| `v0.1.0-exp.14` zero penalty | Urdu | 1.975 s | 3.992 s | 3.76 s | 1.06 |
| `v0.1.0-exp.15` English penalty 3 | Urdu | 1.489 s | 3.411 s | 3.76 s | 0.91 |
| `v0.1.0-exp.16` English penalty 6 | Urdu | 1.536 s | 3.680 s | 3.76 s | 0.98 |
| `v0.1.0-exp.14` zero penalty | Mixed | 1.582 s | 5.741 s | 4.95 s | 1.16 |
| `v0.1.0-exp.15` English penalty 3 | Mixed | 1.581 s | 5.629 s | 5.60 s | 1.01 |
| `v0.1.0-exp.16` English penalty 6 | Mixed | 1.554 s | 5.767 s | 5.60 s | 1.03 |

The single-run timings exclude setup and schedule construction. The variation among the byte-identical Urdu waveforms illustrates why these times do not establish a speed difference. First token commit is distinct from first playable PCM. The decoder ran after the final block.

```sh
HF_HOME="$PWD/.data/hf" HF_HUB_OFFLINE=1 .data/setup/omnivoice/venv/bin/python experiments/e3.py .data/models/omnivoice .data/reference-smoke.wav .data/runs/e3-asymmetric --penalties 0 3 6 --bias-language en
HF_HOME="$PWD/.data/hf" HF_HUB_OFFLINE=1 .data/setup/asr/venv/bin/python experiments/e1_transcribe.py .data/models/e1-asr .data/runs/e3-asymmetric --variants bias-0 bias-3 bias-6
```

Checkpoint and evaluator provenance match the [E1 experiment](e1.md). The [run evidence](e3-asymmetric-data/) contains the timings and transcripts.

## Speech screen and decision

Both English-only biases recovered the exact English clause in the mixed transcript, including “availability.” This is a gain over the same penalty of 3 applied globally, which recovered only the start of the English phrase. At penalty 3, the recognizer recovered the Urdu hour “ten” but did not clearly transcribe the full 10:30 time. At penalty 6, it did not recover the closing Urdu clause. The three identical Urdu-only runs produced identical transcripts. The mixed zero-penalty transcript retained the hour and minutes and omitted the English clause.

Keep penalty 3 as the best English-only development candidate for native listening on the mixed sample. The closing minutes are uncertain in the automatic transcript, so the exact-content gate remains open. Do not advance penalty 6 or claim readiness for incremental text or PCM. If listening confirms missing or wrong minutes, use penalty 3 as a control for a closing-clause duration or window-boundary experiment.

Listening feedback on the penalty-3 mixed sample reported that the Urdu sounded English-accented. This is a qualitative observation from one sample. The listener did not report whether the minutes were correct. The experiment used the English synthetic reference from E0, so this observation cannot distinguish reference voice effects from effects of the rolling window or English-only bias.

For the next listening comparison, use both the existing English reference and an authorized native Pakistani Urdu reference with its transcript. For each voice reference, compare the full-grid OmniVoice control with the same penalty-3 rolling schedule on identical prompts. Rate Urdu accent separately from whether the exact time and English phrase were spoken. The Urdu naturalness and exact-content gates remain open.

The [Pakistani Urdu reference comparison](e3-urdu-reference.md) supplies both listening pairs and the speech screen.
