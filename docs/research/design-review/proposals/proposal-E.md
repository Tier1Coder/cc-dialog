# Local voice conversation for Claude Code

## Recommendation
A new MIT plugin: a Claude Code **mod** plus a small **Python audio sidecar**. Models run on CPU; the MX150 is ignored.

- **Turns:** `/talk` starts the sidecar. Silero VAD ends your turn, and the mod submits the transcript with `$.prompt.submit`.
- **Speaking:** the mod reads streamed reply text (`turn.step`) and sends sentences to TTS. A system-prompt addition asks for short, code-free speech and one sentence before tool work, in your language. A chime covers the case where Claude skips it.
- **Mic:** closed from submission until the turn completes and playback ends. A key skips speech.
- **Permissions:** spoken alert, keyboard approval only.
- **STT:** Parakeet TDT 0.6B v3 int8 via onnx-asr. Optional Whisper large-v3-turbo for other languages.
- **TTS:** Piper as a separate, user-installed process; voices downloaded on demand.

## Options

| Option | Verdict |
|---|---|
| Built-in `/voice` | Rejected: audio goes to Anthropic; dictation only |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT, MCP, Whisper/Kokoro) | Mature-looking, but the model must keep calling the voice tool; Kokoro lacks Polish (background knowledge) |
| Hooks + [channels](https://code.claude.com/docs/en/channels-reference) | Custom channels need a "dangerously" development flag |
| [jcarranz97/claude-voice](https://github.com/jcarranz97/claude-voice) | Piper + faster-whisper; English/Spanish presets; wraps the terminal |
| [roilanrodriguez55/claude-voice](https://github.com/roilanrodriguez55/claude-voice) | Closest: MIT mod, Parakeet, Piper. But Spanish only, open mic with barge-in, Rust, 4 commits |
| New mod + sidecar | Chosen |

**Trade-off:** forking the closest project is probably quicker. I prefer Python for contributors, swappable engines and keeping GPL code out of our process. If you prefer Rust, contribute there instead.

| Choice | Gain | Cost |
|---|---|---|
| Parakeet | Light, accurate | [25 European languages](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3) only |
| Whisper turbo | [99 languages, MIT](https://huggingface.co/openai/whisper-large-v3-turbo) | Estimated 3–8 s per utterance here |
| Piper | Light, [58 languages](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/VOICES.md) | [GPL-3.0](https://pypi.org/project/piper-tts/); modest voice quality |
| [Supertonic 3](https://github.com/supertone-inc/supertonic) | 31 languages, likely nicer | [OpenRAIL-M use restrictions](https://huggingface.co/Supertone/supertonic-3/blob/main/LICENSE); archived September 2026 |

"Every language Claude handles" is not reachable with these. Where no voice exists, show text.

## Verified (documentation only; nothing was run)
- [`/voice`](https://code.claude.com/docs/en/voice-dictation) is not local.
- [Mods](https://code.claude.com/docs/en/mods) are on by default since 2.1.287 and can submit prompts and start processes.
- The 2.1.340 bundled type definitions include `turn.step` text chunks, `turn.complete` and `$.process.spawn`. A spawned process gets stdin only once, so commands to the sidecar go through a Unix socket client. `$.audio.play` is silent on Linux terminals.
- Parakeet: CC-BY-4.0, Polish WER 7.31% on FLEURS. [onnx-asr](https://github.com/istupakov/onnx-asr) is MIT.
- Polish Piper voices exist: [gosia](https://huggingface.co/rhasspy/piper-voices/blob/main/pl/pl_PL/gosia/medium/MODEL_CARD), [darkman](https://huggingface.co/rhasspy/piper-voices/blob/main/pl/pl_PL/darkman/medium/MODEL_CARD).

## Estimated
- About 1–1.5 GB RAM while active.
- Under 10% of one core while listening; short bursts for STT and TTS.
- About 1 s to transcribe a 10 s utterance.
- Weaker 4-core, 8 GB laptops should cope with Parakeet and Piper, not Whisper turbo.

## Test before committing
1. 50 real utterances, Polish with English terms: Parakeet against Whisper. Judge whether Claude gets the intent. **This is the biggest risk.**
2. Whether Polish Piper voices pronounce English terms intelligibly.
3. A mod spike: submission while idle, streaming order, interrupts, permission dialogs, questions, and background agents still working after a turn ends.
4. Latency, RAM and CPU on this laptop; end-of-speech pause length; speaker echo.
5. Licences: calling GPL Piper from an MIT project, and each voice's dataset terms.

## What would change my recommendation
- Parakeet fails test 1, or non-European languages are essential: make Whisper the default and accept latency.
- GPL dependency unacceptable: use Supertonic, or [MOSS-TTS-Nano](https://github.com/OpenMOSS/MOSS-TTS-Nano) (lists Polish; its licence statements currently conflict).
- The closest project adds languages and half-duplex: adopt it.
- Mods are blocked for target users, or the API proves unstable: use VoiceMode with local multilingual endpoints.
- Anthropic ships local speech: stop.
