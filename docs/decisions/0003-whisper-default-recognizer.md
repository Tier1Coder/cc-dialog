# 0003. Whisper large-v3-turbo as the default recognizer

- Status: Accepted (owner approval 2026-12-10)
- Date: 2026-12-10

## Context

ADR 0002 chose Parakeet TDT 0.6B v3 as the only speech-to-text model. After the stage 1 benchmark was rerun with every utterance VAD-trimmed (Silero, 0.3 s padding), the owner re-evaluated the choice. Results are in `evals/speech/results/stt.md` (owner's 50 recordings, reference machine, 4 threads).

| Model | Median | p90 | Peak RSS | Load | Mean WER (conversation / mixed / english / short) |
|---|---|---|---|---|---|
| Whisper large-v3-turbo int8 | 3.11 s | 3.95 s | 1641 MB | 3.7 s | 0.00 / 0.07 / 0.02 / 0.12 |
| Parakeet TDT 0.6B v3 int8, greedy | 0.28 s | 0.33 s | 996 MB | 2.4 s | 0.00 / 0.18 / 0.05 / 0.17 |

- Whisper: 1 to 2 of 50 utterances change meaning (mix-05 "merge" became "merch", en-10 "diff" became "div"). "nie" is recognised correctly. Repetition loops are largely gone after trimming (one harmless "Koniec rozmowy. Koniec rozmowy").
- Parakeet greedy: 9 to 10 of 50 change meaning, including "nie" became "Yeah." (opposite meaning), "Odpal" became "Pal", "commit" became "comment", "CI" became "Si" or "CE", "Dockera" became "do Kera".
- Parakeet with modified_beam_search and hotwords at score 3.0 (a local experiment, not in the repo): median 0.40 s, p90 0.53 s. It fixed commit, CI (twice), pull request, JSON and README, but about 8 meaning errors remain, including "nie" as "Yeah.", "Odpal" as "Pal", "merge" as "merch" and "diff" as "div". No new false insertions at scores 1 to 3; at 5.0 it hallucinated hotwords. Plain beam search without hotwords was worse than greedy.
- Whisper latency is roughly constant because the model always processes a 30 s window. Measured on six clips: median 5.26 s at 2 threads, 3.07 s at 4 threads, 3.04 s at 8 threads.

## Decision

1. Default recognizer: Whisper large-v3-turbo int8 via sherpa-onnx (MIT), with the language set from the user's configured language (Polish or English). Utterances are VAD-trimmed with 0.3 s padding, as before.
2. Optional fast recognizer, selectable in configuration: Parakeet TDT 0.6B v3 int8 with modified_beam_search and hotwords at score 3.0. Hotwords are pre-tokenised against the model's `tokens.txt` with modeling_unit "cjkchar", because the model ships no BPE vocabulary. The score must never exceed 3.0.
3. Voice and English-term handling from ADR 0002 are unchanged.

## Consequences

Positive:

- Far fewer misunderstood turns (1 to 2 of 50 against 9 to 10), and short answers such as "nie" are reliable.
- A misunderstood turn costs more than about 3 s of waiting, and the user already waits several seconds for Claude's answer.
- Users who prefer speed can select Parakeet.
- Whisper covers about 99 languages for recognition.

Negative and risks:

- Latency: median 3.1 s, p90 4.0 s on the reference machine; TR-4 is updated accordingly. On a weaker 2-core machine expect about 5 s.
- Peak RAM about 1.6 GB plus Supertonic, within the 2 GB budget (estimate).
- Speech output is still limited to Supertonic's languages, so Whisper's wider coverage does not extend the supported languages by itself.
- The ADR 0002 follow-ups stay: Claude confirms short yes/no answers before irreversible actions. They matter mainly for the Parakeet option.

## Alternatives considered

- Parakeet greedy as the only recognizer (ADR 0002): superseded. Fast, but 9 to 10 of 50 utterances change meaning, including "nie" as "Yeah.".
- Parakeet with hotwords as the default: rejected. It fixes technical terms but about 8 meaning errors remain, including "nie" and "Odpal"; score 5.0 hallucinates hotwords.
- Plain beam search for Parakeet: rejected. Worse than greedy.
