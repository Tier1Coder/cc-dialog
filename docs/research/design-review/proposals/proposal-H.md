# Local voice conversation for Claude Code

## Recommendation
Build a small MIT project: **a Claude Code mod plus a Python audio helper**.

- `/talk` starts the helper (`$.process.open`), exchanging JSON lines.
- Helper: microphone, Silero VAD, then **Parakeet TDT 0.6B v3 int8** (sherpa-onnx, CPU). **Whisper** is the switchable alternative.
- The mod sends each transcript with `$.prompt.submit({asUser:true})`. The mic is then closed.
- On the first code-changing tool call it speaks "working on it". On `turn.complete` it speaks `e.answer` with **Supertonic 3**, then reopens the mic.
- Added prompt context asks for short speakable replies in the user's language, a language tag (selects the voice), and tolerance for misheard English terms.
- Permission prompts and questions are announced; you answer on screen. No voice approval in v1.

Half-duplex needs no echo cancellation. No keystroke injection, so Wayland is not an obstacle.

## Options
| Option | Verdict |
|---|---|
| Built-in `/voice` | Cloud transcription, input only. Fails. |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT, v9.2.1, 2026-12-01) + whisper.cpp + `supertonic serve` | Best **no-build** route. Its default local voice, Kokoro, appears to lack Polish; swapping in Supertonic's OpenAI-style endpoint is untested. Turns depend on Claude calling a tool. |
| [voice-relay](https://github.com/softcery/claude-code-voice-chat) (MIT mod) | Has local Whisper/Piper, but adds a second "relay" LLM and a browser window. |
| [claude-voice-mod](https://github.com/ejklock/claude-voice-mod) | Similar design, pre-alpha, not installable. |
| [Channels](https://code.claude.com/docs/en/channels-reference) | Research preview; custom ones need a "dangerously" flag. |
| **Own mod + helper** | Deterministic turn control, little code; we maintain it. |

## Trade-offs
| Speech input | Languages | Polish, word error | Load |
|---|---|---|---|
| Parakeet v3 (default) | 25 | 7.3% (FLEURS) | about 1-1.5 GB RAM, fast |
| Whisper large-v3-turbo | 99 | close to or better than Parakeet | several seconds per utterance on CPU (estimate) |
| Whisper small | 99 | worse (estimate) | light |

Parakeet cannot be told the language, and short or mixed speech may be misdetected. Whisper can.

| Speech output | Languages | Catch |
|---|---|---|
| Supertonic 3 (default) | 31, incl. Polish | Weights are OpenRAIL-M (use restrictions), repository archived |
| Piper (optional, separate install) | about 50 | Engine is GPL-3.0; voice licences vary |
| eSpeak NG (last resort) | 100+ | Robotic, GPL |

So "every language" is only partly achievable: where no voice exists, show text. Models are downloaded by the user, not shipped in the MIT repository; Parakeet (CC-BY-4.0) needs attribution.

## Resources (estimates)
Under 2.5 GB RAM, about 1-2 s from end of speech to submitted text, GPU unused (2 GB MX150 is not worth supporting). An 8 GB quad-core should cope.

## Verified (pages read)
- Mods are on by default; `turn.complete` carries the answer: [events](https://code.claude.com/docs/en/plugins/mods/events), [overview](https://code.claude.com/docs/en/plugins/mods/overview).
- Prompt submission, held processes: [API](https://code.claude.com/docs/en/plugins/mods/api), [types](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts).
- [`/voice`](https://code.claude.com/docs/en/voice-dictation) is not local.
- [Parakeet card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3): languages, licence, Polish score.
- [Supertonic](https://github.com/supertone-inc/supertonic), [Piper](https://github.com/OHF-Voice/piper1-gpl).

**Second-hand (search summaries):** Parakeet [memory/speed](https://github.com/k2-fsa/sherpa-onnx/issues/2626); Polish [Parakeet vs turbo](https://dev.to/yapapp/parakeet-tdt-v3-vs-whisper-large-v3-turbo-vs-apple-speech-25-language-on-device-benchmark-on-apple-3d5n) (8.2% vs 7.7%, Apple hardware). Nothing was run.

## Test before committing
1. Your voice, 50 Polish and English sentences full of programming terms: Parakeet, turbo, small; accuracy and latency on this laptop.
2. Supertonic's Polish quality, especially English identifiers inside Polish.
3. Mod spike: a background read loop surviving across turns.
4. Esc: Claude Code refuses mod-submitted prompts after an interrupt until you give input. The helper must say so.
5. "Approval needed" detection in each permission mode; background tasks finishing later.
6. Noise and end-of-speech pauses; mistranscriptions are auto-submitted, so try a spoken "cancel" window.
7. Whether your organisation's policy allows the mod.

## What would change the recommendation
- Parakeet fails test 1: default to Whisper and accept latency.
- Supertonic's licence or quality is unacceptable: Piper as a separate process.
- Mods change or are blocked, or you want no code: VoiceMode.
- Interrupting by voice becomes required: add echo cancellation.
- Anthropic ships local two-way voice: use it.
- A newer small model (for example Cohere Transcribe 2 Nano, unevaluated) wins test 1.
