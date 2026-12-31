# Research glossary

- **Baseline:** the unchanged, pinned OmniVoice checkpoint and its original offline generation path.
- **Candidate:** a uniquely versioned model, architecture, configuration and checkpoint combination.
- **Full-stream:** incremental text acceptance and irreversible sequential audio generation before end-of-input; generated PCM is continuously playable without restarting synthesis per clause.
- **Pseudo-stream:** independent offline synthesis of multiple complete text spans, followed by audio concatenation or scheduling.
- **Committed prefix:** text and audio already accepted into the stream; emitted audio cannot be silently revised.
- **Acoustic block:** contiguous codec frames generated together and finalized once before advancing to the next block.
- **Weight-space program:** deterministic code that reads and modifies checkpoint tensors, with no gradient update in the direct-edit experiment.
- **Qualified candidate:** a candidate meeting the predefined quality, streaming and reproducibility gates on held-out inputs. Qualification is not deployment authorization.
