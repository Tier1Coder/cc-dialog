# Local voice conversation for Claude Code

## Recommendation
A small MIT **Claude Code mod** (JavaScript) plus a **Python audio sidecar**. The mod controls turns; the sidecar does recording, voice detection, recognition, speech and playback, CPU only (leave the MX150 idle).

## Options
| Option | Verdict |
|---|---|
| Built-in `/voice` | Rejected: cloud transcription, dictation only |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT) with swapped local engines | Least code. Defaults (whisper.cpp, [Kokoro without Polish](https://huggingface.co/hexgrad/Kokoro-82M/blob/main/VOICES.md)) need replacing, and the model drives the loop through a tool |
| Own MCP listen/speak tool | Portable fallback; same loop weakness; calls [background after 2 minutes](https://code.claude.com/docs/en/mcp.md) by default |
| Stop hook returning speech as feedback | Fragile |
| [Channels](https://code.claude.com/docs/en/channels-reference.md) | Research preview, development flag |
| Agent SDK wrapper | Replaces the normal terminal interface |
| **Mod + sidecar** | Deterministic turns inside the normal interface; newest API |

## Design
1. `/talk` starts listening (open microphone with voice detection; ends on silence).
2. The transcript is sent with `$.prompt.submit({asUser:true})`.
3. At `turn.start` the microphone closes. On the first tool call, a canned "Working on it" plays in the user's language.
4. Claude is instructed to include a line `SPOKEN[pl]: …`: a short, code-free report that also tells the sidecar the language.
5. At main-agent `turn.complete`, speak that line, then listen again.
6. Permission prompts are announced but answered by keyboard.

Half-duplex means no echo cancellation. No interrupting by voice.

## Speech engines
**Recognition:** [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) int8 through [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx) (Apache-2.0). 25 European languages, Polish word error 7.31% on FLEURS (vendor, full model), CC-BY-4.0. Optional backend: [Whisper large-v3-turbo](https://github.com/openai/whisper) (MIT) for other languages; broader, but I expect several seconds per utterance on this CPU.

**Speech output** has the real trade-off:

| | [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) (default) | [Piper](https://github.com/OHF-Voice/piper1-gpl) (optional) |
|---|---|---|
| Languages | 31, including Polish | [about 58](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md), including Polish |
| License | [OpenRAIL-M weights](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE), use restrictions | GPL-3.0 engine; voice licenses vary |
| Status | [Archived September 2026](https://github.com/supertone-oss-archive/supertonic) | Alternative |

Download models at setup; do not redistribute them. Run Piper as a separate user-installed program. No option here covers every language Claude handles; unsupported ones stay text-only.

## Verified (documentation only; nothing run)
- [Voice dictation](https://code.claude.com/docs/en/voice-dictation) streams audio to Anthropic.
- Mods can [submit prompts, register commands and start processes](https://code.claude.com/docs/en/plugins/mods/api.md); [`turn.complete` carries the final answer](https://code.claude.com/docs/en/plugins/mods/events.md). Available [from 2.1.287](https://code.claude.com/docs/en/plugins/mods/overview.md); two-way processes from 2.1.336.
- After Esc, mod prompts are refused until the user types again.
- Mod audio playback does nothing in a Linux terminal ([types](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts)), so the sidecar plays audio.
- sherpa-onnx publishes [Supertonic 3 int8](https://k2-fsa.github.io/sherpa/onnx/tts/supertonic.html).

## Estimated
- RAM 1.5–2.5 GB. A [third-party Ryzen test](https://huggingface.co/fyychs/parakeet-tdt-0.6b-v3-nbits-sherpa-onnx) reports about 1.2 GB for recognition.
- A 10 s utterance transcribes in 1–2 s; speech synthesis is faster than real time.
- Near-idle CPU between turns, short bursts during speech processing. An 8 GB four-core laptop should cope.

## Test before committing
1. Mod spike: sidecar survives across turns; `asUser` submission works; the instruction reaches Claude; mic stays closed during background tasks, questions, errors and Esc.
2. Record 50 Polish and 50 English utterances with programming terms. Compare Parakeet and Whisper on identifier accuracy, language mistakes and latency. Parakeet has no language setting; mixed speech is my main worry.
3. Listen to Polish output containing English terms, Supertonic against Piper.
4. Measure RAM, latency and fan noise on battery.
5. Silence cut-off with thinking pauses; background voices (a misheard command acts on code).
6. License review, including GPL espeak-ng possibly compiled into sherpa-onnx builds (unconfirmed).

## What would change the recommendation
- Mod API unstable or blocked by organization policy: use the MCP tool with the same sidecar.
- Parakeet fails on Polish technical speech: make Whisper default, with higher latency.
- Strict permissive-only requirement: neither speech-output option fully qualifies; reopen that choice.
- Other coding agents must be supported: MCP first.
- Built-in voice becomes local and speaks: drop this project.
