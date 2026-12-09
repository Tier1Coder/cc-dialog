# Local voice conversation for Claude Code 2.1.340

## Options

| Option | Verdict |
|---|---|
| Built-in `/voice` | Rejected: audio goes to Anthropic's servers; dictation only. |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT) | Mature, but its local TTS, Kokoro, has no official Polish. |
| [Local-VoiceMode-LLM](https://github.com/groxaxo/Local-VoiceMode-LLM) (MIT) | Closest fit: Parakeet + Supertonic on CPU. The model drives turns through a skill. Best zero-build trial. |
| `Stop` hook loop | Works, but speech arrives as hook feedback, with a [continuation cap](https://code.claude.com/docs/en/hooks). |
| [Channels](https://code.claude.com/docs/en/channels-reference) | Research preview; custom ones need a "dangerously" flag. |
| Agent SDK wrapper | Replaces the terminal UI; products [should use API keys](https://code.claude.com/docs/en/legal-and-compliance). |
| **Mod + local speech process** | **Recommended.** |

## Recommendation

Build a small new plugin: a [mod](https://code.claude.com/docs/en/plugins/mods/api) plus a Python speech process.

Code, not the model, controls turns:

1. `/talk` starts the process (`$.process.open`).
2. Listen; Silero VAD detects end of speech; transcribe.
3. `$.prompt.submit({asUser: true})`.
4. Mic closes at `turn.start`. At the first tool call, speak "working on it".
5. At `turn.complete`, speak the answer (code blocks skipped), then listen.

The mic is open only while listening, so no echo cancellation or barge-in is needed. A key skips speech. Ask Claude for short, speakable replies and plain-text questions. Announce permission prompts; approve them by keyboard only.

### Speech recognition (one model loaded)

| | [Parakeet v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3), int8 | [Whisper large-v3-turbo](https://huggingface.co/openai/whisper-large-v3-turbo), int8 |
|---|---|---|
| Languages | 25 European | 99 |
| License | CC BY 4.0 | MIT |
| RAM (estimate) | ~1–1.5 GB | ~2.5 GB |
| Wait after speaking, this CPU (estimate) | under 1 s | 3–8 s |
| Polish accuracy | [close in one test](https://dev.to/yapapp/parakeet-tdt-v3-vs-whisper-large-v3-turbo-vs-apple-speech-25-language-on-device-benchmark-on-apple-3d5n): 8.2% WER | 7.7% WER |

Default to Parakeet; use Whisper for other languages, or if programming terms come out badly. Whisper also lets you force the language and pass project terms as hints.

[Cohere Transcribe 2 Nano](https://huggingface.co/CohereLabs/cohere-transcribe-2.0-nano) (Apache 2.0, 14 languages, reported 5.44% Polish WER) looks very new. Benchmark it; I found only third-party CPU builds.

### Speech output

Default: [Supertonic 3](https://huggingface.co/Supertone/supertonic-3), CPU, 31 languages including Polish and English. Two catches:

- Weights are OpenRAIL-M (use restrictions), not MIT.
- The [project was archived](https://github.com/supertone-inc/supertonic) on 9 September 2026: no fixes.

Download weights at install, pinned; do not bundle them. For other languages (Supertonic lacks Chinese, for example), fall back to a system-installed eSpeak NG: broad, small, robotic, GPL. Keep TTS replaceable. [MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano) (20 languages, Polish included) is the alternative once its conflicting license statements are resolved.

Good voices do not cover every language. Leave the MX150 unused. Expected total with Parakeet: about 2 GB RAM, little idle CPU (estimates).

## Verified and estimated

Verified by reading the linked pages and the [mod type declarations](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts): APIs, licenses, language lists, archive status. `$.process.open` needs 2.1.336 or later.

No speech or mod code was run. RAM, latency and CPU figures are estimates; WER figures are third-party.

## Test before committing

1. A one-day mod spike with fake speech: submit, completion, process I/O, reload and exit cleanup.
2. After Esc, mods [cannot submit until you give input](https://code.claude.com/docs/en/plugins/mods/api). Check that restarting with `/talk` recovers.
3. Permissions: how auto mode treats mod-submitted speech, and whether `tool.check` reliably detects a pending prompt.
4. Background tasks and subagents: no listening or speaking at the wrong time.
5. 50 of your own Polish and English utterances with code terms, on all three recognizers: errors, latency, RAM, with a build running.
6. Supertonic reading Polish with English identifiers.
7. Real room: endpoint pauses, laptop-speaker tail, false triggers. A misheard command is submitted automatically; if frequent, add a confirm step.
8. A Team or Enterprise login, where a [built-in guard](https://code.claude.com/docs/en/plugins/mods/admin) limits some mod hooks.

## What would change the recommendation

- Local-VoiceMode-LLM proves reliable in a day's trial and model-driven turns are acceptable: adopt it.
- The mod spike fails: use the `Stop` hook with the same speech process.
- Anthropic ships local speech or spoken replies: drop or shrink this.
- Strictly permissive weights are required: replace Supertonic.
- Whisper latency is acceptable and clearly more accurate: make it the only recognizer, which is simpler.
