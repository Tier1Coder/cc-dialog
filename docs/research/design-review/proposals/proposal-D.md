# Local voice conversation for Claude Code

## Recommendation
Build a small MIT plugin: a Claude Code **mod** plus a local Python speech process. A mod can start and talk to a child process, submit prompts, follow turns and watch tool calls ([API](https://code.claude.com/docs/en/plugins/mods/api.md), [events](https://code.claude.com/docs/en/plugins/mods/events.md), [types](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts)). The normal terminal UI stays.

Flow:
1. `/talk` starts listening and tells Claude to answer in short spoken prose, in the user's language, with one sentence before using tools.
2. Silero VAD detects the end of speech, the mic closes, and the transcript is submitted.
3. The pre-tool sentence is spoken ("I'll check the tests"), with a chime as fallback. The mic stays closed.
4. On `turn.complete`, the answer is stripped of Markdown and spoken; then listening resumes.
5. A permission request is announced; approve by keyboard.

Half-duplex avoids echo cancellation. There is no barge-in.

Speech stack:
- **STT:** Parakeet TDT 0.6B v3 int8 on CPU via sherpa-onnx: 25 European languages including Polish, auto-detected, CC-BY-4.0 ([card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)).
- **Other languages:** opt-in Whisper large-v3-turbo: 99 languages, MIT ([card](https://huggingface.co/openai/whisper-large-v3-turbo)).
- **TTS:** Supertonic 3: 31 languages including Polish ([repo](https://github.com/supertone-inc/supertonic)). Optional user-installed Piper or espeak-ng for gaps.

## Options

| Option | For | Against |
|---|---|---|
| Built-in `/voice` | No work | Cloud transcription, no spoken replies ([docs](https://code.claude.com/docs/en/voice-dictation)) |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT) | Established; OpenAI-compatible endpoints | Default Kokoro lacks Polish; the model drives turns through tool calls |
| [claude-voice mod](https://github.com/roilanrodriguez55/claude-voice) (MIT) | Closest: Linux, Parakeet, Piper | Spanish only, barge-in design, 4 commits |
| [talk-mode](https://github.com/NourEldinShobier/talk-mode) (Apache-2.0) | Linux mod, Parakeet | Kokoro, needs a browser, 5 commits |
| [argus-voice](https://github.com/FatAko/argus-voice) (MIT) | Polished turn detection | Apple silicon only |
| [Channels](https://code.claude.com/docs/en/channels-reference) | Pushes speech into a session | Research preview; custom ones need a "dangerously" flag |
| Agent SDK app | Full control | Rebuilds the UI |

A new project is justified by Polish, strict turn-taking and a light stack. Borrow from these mods.

## Trade-offs
- **Coverage vs. load:** Parakeet is light but European only. Whisper covers more but is much slower on CPU.
- **Quality vs. licence:** Supertonic is small, but weights are [OpenRAIL-M](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE) with use restrictions, not open source in the MIT sense, and its repo is archived. Download weights at install; do not bundle them. [Piper](https://github.com/OHF-Voice/piper1-gpl) is GPL-3.0 and seeks maintainers.
- **"Every language":** not achievable with this TTS. Unsupported ones get espeak-ng (robotic) or text only.
- **Programming terms:** Parakeet may mangle them. Claude can often infer the meaning; Whisper accepts a vocabulary prompt.

## Verified vs. estimated
Verified means read in the linked pages, not run. Parakeet's published Polish word error rate is 7.3% (FLEURS), which says nothing about mixed Polish-English.

Estimates: 1–2 GB RAM with Parakeet and Supertonic; negligible idle load; 1–3 s from end of speech to submission; 2–3 GB and several seconds per utterance with Whisper turbo. The MX150 stays unused.

## Test before committing (in this order)
1. Record 50 real Polish and English utterances with code terms. Compare Parakeet and Whisper turbo/small: errors on terms, latency, RAM.
2. Listen to Supertonic reading Polish containing English identifiers.
3. Mod spike on 2.1.340: a read loop on `$.process.open` survives across turns; streamed text arrives before tool calls.
4. Permissions: mod-submitted prompts keep plugin provenance even `asUser`. Check that auto mode still treats spoken requests as yours.
5. After Esc, mod submissions are refused until you type. Check recovery.
6. Background tasks, compaction (does the voice instruction survive?) and false permission announcements in auto mode.
7. Team/Enterprise: the [built-in guard](https://code.claude.com/docs/en/plugins/mods/admin.md) skips some hooks, and admins can block user mods.

## What would change the recommendation
- Parakeet fails on mixed speech: default to Whisper and accept latency.
- OpenRAIL-M is unacceptable: Piper as a separately installed process, after checking each voice's licence ([open question](https://huggingface.co/rhasspy/piper-voices/discussions/94) for Polish).
- A permissive, light multilingual TTS appears: switch. [MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano) lists Polish, but its licensing text is unclear.
- Mods fail tests 3–4: use VoiceMode with local Parakeet and Supertonic endpoints.
- Anthropic ships local STT and spoken replies: stop.
