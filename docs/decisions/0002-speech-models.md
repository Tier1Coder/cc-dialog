# 0002. Speech models and voice

- Status: Accepted (owner approval 2026-12-10); speech-to-text choice superseded by 0003
- Date: 2026-12-10

## Context

Stage 1 benchmarked speech-to-text and text-to-speech on the owner's 50 recordings (FIFINE K658 microphone) on the reference machine (i7-10850H CPU, 4 threads, TR-8). Targets: speech-to-text within 3 s and sidecar peak RAM of at most 2 GB (TR-4), CPU only and models downloaded, not bundled (TR-3), Polish and English with English terms inside Polish speech. Results are in `evals/speech/results/` (`stt.md`, `tts.md`, `tts-mixed.md`).

Speech-to-text results:

| Model | Median | p90 | Peak RSS | Load | Mean WER (conversation / mixed / english / short) |
|---|---|---|---|---|---|
| Parakeet TDT 0.6B v3 int8 | 0.48 s | 0.81 s | 966 MB | 3.3 s | 0.00 / 0.17 / 0.04 / 0.25 |
| Whisper large-v3-turbo int8 | 4.98 s | 5.95 s | 1634 MB | 5.4 s | 0.06 / 0.08 / 0.02 / 0.75 |

Whisper looped on short phrases (for example "Stop. Stop. Stop."). Parakeet produced no non-Latin output. Without trimming, short replies failed ("yes" came back empty). With Silero VAD trimming and about 0.3 s of pre-roll, about 47 of 50 utterances kept their meaning (about 94%, judged by hand), above the 90% threshold.

Voices: in a blind ranking of 5 sentences, Supertonic speaker 5 ranked first in 4 of 5 sentences (all three Polish ones, pl-05, pl-09 and mix-01, and short-07); on the one English sentence, en-05, speaker 0 ranked first. Piper gosia and darkman ranked last on every Polish sentence. One English sample is too few to justify a separate English voice, so v0.1 uses speaker 5 for all languages and revisits this if English users report otherwise. Piper Polish voices also do not run inside sherpa-onnx 2.x (espeak-ng removed), so Piper would need a separate GPL program.

Mixed sentences: in a blind ranking of 6 sentences with three variants, per-segment language switching (English terms synthesised with lang=en) ranked last in all 6 (the owner called it "completely wrong"). Plain Polish reading and phonetic respelling tied (each first 3 times, second 3 times). Respelling won for commit, README and hook, and lost for pytest, Docker and build.

## Decision

1. Speech-to-text: NVIDIA Parakeet TDT 0.6B v3 int8 via sherpa-onnx (CC-BY-4.0), one model for all supported languages (25 European languages). The sidecar trims each utterance with Silero VAD and keeps about 0.3 s of real audio before and after speech (pre-roll), because short replies failed without trimming.
2. Speech synthesis: Supertonic 3 int8 via sherpa-onnx, speaker id 5. The weights are OpenRAIL-M licensed, downloaded and never bundled (TR-3).
3. English terms in Polish speech: the sentence is read normally as Polish, plus a small plain-text pronunciation exception list that respells only the terms the voice gets wrong (for example commit, README, hook, merge). There is no mid-sentence language switching.

## Consequences

Positive:

- Parakeet median 0.48 s and p90 0.81 s are well inside the 3 s target (TR-4).
- Peak RAM of the pair stays under the 2 GB budget (TR-4): Parakeet about 0.97 GB plus Supertonic about 0.2 GB (estimate).
- One STT model and one TTS model cover all supported languages; no language detection step.

Negative and risks:

- Coverage is limited to the languages both Parakeet (25 European) and Supertonic (31) support. Whisper stays a possible opt-in for other languages later, not in v0.1.
- Short answers are fragile. A very short "nie" was transcribed as "Yeah" (opposite meaning) and was unstable depending on trimming. Mixed terms come out phonetically (komit, do Kera, Radmi, huk).
- English terms in Polish speech will sound Polish-accented.
- The exception list needs maintenance.

Mitigations and stage 3 follow-ups:

- Speech never approves a permission (existing rule).
- Claude is told that transcripts may contain recognition errors and must confirm short yes/no answers before irreversible actions.
- Try sherpa-onnx hotwords (contextual biasing) for tak/nie and common programming terms.

## Alternatives considered

- Whisper large-v3-turbo int8: rejected. Median 4.98 s fails the 3 s target, and it loops on short phrases (short WER 0.75).
- Piper voices (gosia, darkman): rejected. Ranked last, and they do not run in sherpa-onnx 2.x, so they would need a separate GPL program.
- Supertonic speaker 0: ranked second to speaker 5 on every Polish sentence and first on the single English sentence; not chosen because one sample does not justify a per-language voice.
- Per-segment language switching for English terms: rejected. Ranked last in all 6 mixed sentences.
- Respelling every English term: rejected. It tied with plain reading and hurt pytest, Docker and build; hence respell only the words the plain reading gets wrong.
