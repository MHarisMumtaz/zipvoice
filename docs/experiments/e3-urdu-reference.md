# E3 Pakistani Urdu voice reference comparison

Compare the same mixed Urdu-English appointment prompt with two voice references and two generation paths. Reuse the synthetic English reference runs from E1 (original full-grid) and E3 (English-only bias 3). Repeat both paths with the Pakistani Urdu reference copied from the Models Assessment reference library, using its exact transcript from the same manifest. The private-consent recording, transcript and generated audio stay in Git-ignored ZipVoice storage.

Budget two local generations with model weights, 12 refinement steps, seed 42 and the mixed text unchanged. The full-grid and rolling paths in each reference pair share the same upstream duration estimate. Changing the reference can also change the estimated target duration and the per-clause frame allocations, so record those values. This comparison tests reference conditioning as used by the model, including those duration effects.

Use the same offline ASR screen for the English phrase and 10:30. Review the Urdu accent by listening to the four outputs. ASR only assesses speech content here. This is a full-text diagnostic with offline decoding.

The copied fixture is `voice-ur-pk-01.wav` (2.74 s, mono 24 kHz PCM). It was byte-identical to the authorized source. Audio SHA-256 is `8f487ef79c4c0b9163a3380a1ef86d15f7b4b170414889d90f21594bb2d8d801`. The transcript was copied to a local text file from the manifest. Keep the file contents local.

```sh
export HF_HOME="$PWD/.data/hf"
export HF_HUB_OFFLINE=1
.data/setup/omnivoice/venv/bin/python experiments/e3.py .data/models/omnivoice .data/references/voice-ur-pk-01.wav .data/runs/e3-urdu-reference --reference-transcript .data/references/voice-ur-pk-01.txt --case mixed --full-grid-control --penalties 3 --bias-language en
.data/setup/asr/venv/bin/python experiments/e1_transcribe.py .data/models/e1-asr .data/runs/e3-urdu-reference --case mixed --variants full-grid bias-3
```

Listening files are local WAVs. The saved English-reference full-grid and penalty-3 outputs are `.data/runs/e1/mixed-0.wav` and `.data/runs/e3-asymmetric/mixed-bias-3.wav`. The Pakistani Urdu-reference pair is `.data/runs/e3-urdu-reference/mixed-full-grid.wav` and `.data/runs/e3-urdu-reference/mixed-bias-3.wav`.

## Results

| Trial | Reference | Target frames | First token commit | Generation and offline decode | Output |
| --- | --- | ---: | ---: | ---: | ---: |
| `v0.1.0-exp.4` original full-grid | English synthetic | 135 | 2.038 s | 2.368 s | 5.60 s |
| `v0.1.0-exp.15` English-only penalty 3 | English synthetic | 135 | 1.581 s | 5.629 s | 5.60 s |
| `v0.1.0-exp.20` original full-grid | Pakistani Urdu | 100 | 2.234 s | 2.620 s | 4.20 s |
| `v0.1.0-exp.21` English-only penalty 3 | Pakistani Urdu | 100 | 1.561 s | 3.682 s | 4.20 s |

The Urdu-reference pair reached the full 100 target frames. The English clause occupied [32, 65) in the Urdu-reference schedule and [44, 88) in the English-reference schedule. This is a reference comparison with each reference's natural model-estimated duration, so cross-reference differences include the duration change. Timing uses one run per case, excludes setup and is not first playable PCM latency.

The local recognizer recovered 10:30 from the Urdu-reference full-grid control and rendered the English phrase approximately in Urdu script. For the Urdu-reference rolling run it recognized parts of the English clause and “30 minutes,” but did not recover the hour. The rolling variant still falls short in this screen.

The listener reported that Urdu sounded natural in both Urdu-reference clips. This follows the earlier report that the English-reference rolling clip sounded English-accented. The result supports using the Pakistani Urdu reference for the next comparison. It covers one mixed prompt and does not verify the exact spoken time or broader accent quality.

[Timing traces](e3-urdu-reference-data/) are tracked. The private recording, transcript, full recognition output and generated WAVs remain local.
