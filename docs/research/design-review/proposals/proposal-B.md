# Local spoken conversation for Claude Code 2.1.340

## Options

| Option | Verdict |
|---|---|
| Built-in `/voice` | Rejected: transcribes on Anthropic's servers; input only. [docs](https://code.claude.com/docs/en/voice-dictation) |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT; Whisper + Kokoro) | Fastest to adopt, but Kokoro has no Polish as far as I found. Worth extending if an MCP "converse" loop is acceptable. |
| [claude-voice](https://github.com/jcarranz97/claude-voice) (MIT, Linux; faster-whisper + Piper) | Closest existing fit. Needs a terminal wrapper; ships English/Spanish presets. |
| [argus-voice](https://github.com/FatAko/argus-voice) (MIT) | Apple silicon only; English/German. |
| [Channels](https://code.claude.com/docs/en/channels) | Research preview; custom ones need a "dangerously" flag. |
| **New mod + small local speech process** | **Recommended.** |

## Recommendation

A Claude Code plugin with two parts:

1. **Mod** (JavaScript): `/talk` toggle and turn control. `$.prompt.submit({asUser:true})` sends transcripts; `turn.step` streams reply text for sentence-by-sentence speech; `turn.complete` reopens the mic. No keystroke injection, so Wayland is not an obstacle. [API](https://code.claude.com/docs/en/plugins/mods/api), [events](https://code.claude.com/docs/en/plugins/mods/events)
2. **Speech process** (Python via uv, [sherpa-onnx](https://pypi.org/project/sherpa-onnx), CPU only): Silero voice detection, **Parakeet TDT 0.6B v3 int8** recognition, **Supertonic 3 int8** speech. The mod talks to it through `$.process.open`.

**Turns:** listen → pause detected → mic closed → submit → speak → listen. A prompt instruction asks for short, speakable replies in the user's language, announcing work before using tools; a stock phrase covers silence. The mod speaks permission requests but leaves approval to the keyboard. Half-duplex avoids echo; a key stops speech.

New rather than extending claude-voice: mods remove its wrapper, and both its speech engines would change.

## Trade-offs

- **Languages:** the defaults cover 24 languages both ways, including Polish and English. "Everything Claude handles" needs an optional heavier tier: Whisper large-v3-turbo for input (about 99 languages) and Piper for more voices; anything else stays text.
- **Licensing:** project code can be MIT; models are downloaded, not bundled.
  - Parakeet is CC-BY-4.0 (attribution).
  - Supertonic weights are [OpenRAIL-M](https://huggingface.co/Supertone/supertonic-3/raw/main/LICENSE), with use restrictions, so not open source in the strict sense. Its [repository is archived](https://github.com/supertone-inc/supertonic).
  - The maintained [Piper is GPL-3.0](https://github.com/OHF-Voice/piper1-gpl); keep it an optional separate process.
- **GPU:** unused. A 2 GB MX150 adds CUDA setup for doubtful gain.
- **Simplicity:** no barge-in, wake word or voice approval.

## Verified (read, not run)

- Mod methods and events above; mods are on by default; `$.process.open` needs 2.1.336+. [overview](https://code.claude.com/docs/en/plugins/mods/overview), [types](https://github.com/anthropics/claude-code/blob/main/mods/types/claude-code.d.ts)
- Parakeet: 25 European languages, Polish FLEURS WER 7.31% (model card, not this int8 build). [card](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3)
- Supertonic 3: 31 languages including Polish, about 99M parameters. [card](https://huggingface.co/Supertone/supertonic-3); sherpa-onnx [supports it](https://csukuangfj.github.io/sherpa/onnx/tts/supertonic.html) (search summary).
- Third-party Parakeet int8 speed: about 30× real time on i7-12700KF, 17× on i7-4790. [source](https://github.com/groxaxo/parakeet-tdt-0.6b-v3-fastapi-openai) (search summary)

## Estimated

- Speech process uses 1–2 GB RAM and a few percent CPU while listening.
- A 5-second utterance transcribes in under 1 s on the i7-10850H; speech synthesis runs faster than real time.
- Roughly 300–500 lines of code.
- Whisper turbo would take several seconds per utterance on this CPU.

## Test before committing

1. **Polish with English programming terms**, recorded by the real user: 50 utterances, Parakeet against Whisper turbo. Biggest risk. Claude can repair some misspelled terms from repository context if told the input is transcribed.
2. Supertonic's Polish voice, English terms, file names and numbers, by ear.
3. A 50-line mod spike: background reading from the process, `asUser` submission, text streaming, Esc, permission prompts, subagents and background tasks. Include a Team/Enterprise login if targeted, since a [built-in guard](https://code.claude.com/docs/en/plugins/mods/admin) limits some user mods.
4. How to pick the speech language: configured, or a short tag Claude writes.
5. Latency, RAM and fan noise on the laptop and a 4-core machine.
6. Whether sherpa-onnx wheels include GPL espeak-ng code (unresolved).

## What would change the recommendation

- Parakeet fails test 1: make Whisper the default and accept latency, or use the GPU if measurements justify it.
- OpenRAIL-M or an archived dependency is unacceptable: use Piper (GPL, per-voice licences to audit; the Polish voices' [base-model status is disputed](https://huggingface.co/rhasspy/piper-voices/discussions/94)), or evaluate [MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano) (has Polish; check its licence text).
- Mods blocked or unstable: fall back to extending claude-voice.
- `/voice` gaining local transcription: use it and build only speech output.
