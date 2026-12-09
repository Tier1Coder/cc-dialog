# Design review

This directory records how the cc-dialog architecture was chosen. The outcome is captured in [ADR 0001](../../decisions/0001-mod-plus-sidecar.md).

## Process

### Round 1: critique of an initial proposal

An initial proposal (a skill with Bash commands and a background daemon, Whisper small for recognition, Piper for speech) was critiqued. Problems found:

- A blocking listen through Bash moves to the background after two minutes.
- Two calls per turn plus a daemon add moving parts.
- Whisper small is weak for Polish.
- Piper is GPL-3.0.

### Round 2: unbiased proposals and judging

Ten independent designers received only the requirements, with no candidate solution, and wrote proposals A to J. Three judges then each read all ten in a different order, without knowing which model wrote which, compared them, and checked their claims.

## Outcome

### Consensus

- Nine of ten designers and all three judges chose a Claude Code mod plus a local Python sidecar, with turn-taking enforced by code.
- All ten chose CPU-only processing and NVIDIA Parakeet TDT 0.6B v3 for speech-to-text as the starting point, with Whisper large-v3-turbo as a slower, wider option (about 99 languages).
- Silero VAD was chosen for end-of-speech detection.

### Disagreement

- Speech output: seven designers chose Supertonic 3 (31 languages including Polish; OpenRAIL-M weights with use restrictions; upstream archived on 9 September 2026). Three chose Piper (GPL-3.0 engine; provenance of the Polish voices questioned). Nobody had listened to either.
- One designer proposed a standalone Agent SDK application. All judges rejected it: it loses the normal terminal interface, and Anthropic advises API keys for Agent SDK products.

### Judge findings

- Mods can open a two-way child process (`$.process.open`, Claude Code 2.1.336 or later), submit text as the user (`$.prompt.submit` with `asUser`), and read the final answer at `turn.complete`.
- Mod audio playback is silent in a Linux terminal, so the sidecar must play audio.
- After Esc, mod submissions are refused until the user types.
- Prompts a mod submits keep plugin origin even with `asUser`, so auto-mode behaviour must be tested.
- sherpa-onnx 2.x no longer bundles GPL espeak-ng.
- A user report shows Parakeet int8 sometimes writing a short Polish "tak" in Cyrillic.
- "Every language Claude can handle" is not achievable with current local models; unsupported languages fall back to text or a robotic voice.

### Decisive next step

All participants agreed on the same step: benchmark on the user's own voice (about 50 Polish and English utterances containing programming terms) and run a mod spike of 30 turns. This is the stage 2 work that confirms or reverses the decision.

## Proposals

The proposals are archived verbatim and have not been edited. Some details in them (versions, licences, star counts) may be outdated or unverified.

| ID | Gist |
|----|------|
| [A](proposals/proposal-A.md) | Mod plus Python sidecar; `/talk` toggle; Supertonic 3 default, Piper optional. |
| [B](proposals/proposal-B.md) | Mod plus sherpa-onnx speech process; Parakeet int8, Supertonic 3; streams reply text sentence by sentence. |
| [C](proposals/proposal-C.md) | Mod plus Python helper; Parakeet; Piper as a separate user-installed process (GPL-3.0 caveat). |
| [D](proposals/proposal-D.md) | Mod plus Python process; half-duplex, no barge-in; Parakeet, optional Whisper turbo, Supertonic 3. |
| [E](proposals/proposal-E.md) | Mod plus audio sidecar; Parakeet via onnx-asr; Piper as a separate process; key to skip speech. |
| [F](proposals/proposal-F.md) | Mod plus local speech process; Supertonic 3 pinned at install; names Local-VoiceMode-LLM as a zero-build trial. |
| [G](proposals/proposal-G.md) | Python orchestrator driving Claude Code through the Agent SDK; sherpa-onnx for all models; Piper (rejected by the judges). |
| [H](proposals/proposal-H.md) | Mod plus Python helper over JSON Lines; Parakeet, Supertonic 3; announces permission prompts. |
| [I](proposals/proposal-I.md) | Mod plus local engine; Parakeet with Whisper turbo for other languages; Supertonic 3; text language ID picks the voice. |
| [J](proposals/proposal-J.md) | Mod plus sherpa-onnx sidecar; pw-record capture; Supertonic 3, Piper as a separate-process option. |
