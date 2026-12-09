# Local voice conversation for Claude Code

## Recommendation
A small **Claude Code mod** (`/talk`) plus a **local Python engine** (CPU only), own code MIT.

- **Mod:** starts the engine (`$.process.open`), submits transcripts (`$.prompt.submit`, `asUser`), speaks the final answer (`turn.complete`).
- **Turns:** half-duplex. The mic closes at end of your speech. On the first tool call it says a canned "Working on it" in your language, then reports and listens again. No echo cancellation, but no voice barge-in; a key stops speech.
- **Engine:** Silero VAD; STT Parakeet TDT v3 (int8 ONNX), with Whisper large-v3-turbo (faster-whisper) for other languages; TTS Supertonic 3; text language ID to pick the voice.
- **Speech style:** Claude is told input is a transcript with possibly misheard terms, and to answer briefly without code or Markdown.
- **Permissions:** announced, but approved by keyboard.

## Options

| Option | Verdict |
|---|---|
| Built-in `/voice` | Rejected: cloud transcription, dictation only |
| VoiceMode (MIT) with local endpoints | Least code. But it is MCP-based (the model drives turns), and its default Kokoro voice lacks Polish. Fallback choice |
| claude-live-voice (MIT mod, Linux) | Closest match: Whisper + Kokoro. 0 stars; muting while working not documented; code not reviewed. Borrow or fork after reading |
| Channel (MCP) | Research preview; needs a "dangerously" development flag |
| Agent SDK app | Full control, but replaces the normal terminal UI |
| New mod + engine | **Chosen:** deterministic turns, normal UI, swappable models |

## Trade-offs

| Speech to text | Languages | Cost (estimates) |
|---|---|---|
| Parakeet v3 (CC-BY-4.0) | 25 European, incl. Polish | ~1-2.5 GB RAM; short utterance under 1 s |
| Whisper turbo (MIT) | ~99 | ~2 GB; likely 3-8 s per utterance |
| Cohere Transcribe 2 Nano (Apache) | 14, incl. Polish | Released 2026-12-07; CPU cost unknown |

- **Text to speech:** Supertonic covers 31 languages in one model, but its weights are OpenRAIL-M (use restrictions, not open source in the MIT sense). Piper is GPL-3.0, with per-voice licenses. Download either at setup; never bundle.
- **"Every language" is not met at good quality.** Outside Supertonic's 31, offer Piper or robotic espeak-ng, else text only.
- **Resources:** expect 2-3 GB RAM, little idle load, bursts while transcribing and speaking. The MX150 stays unused.

## Verified (read, not run)
- Mods can submit prompts, read the final answer, and run interactive processes (2.1.336+): https://code.claude.com/docs/en/plugins/mods/api , https://code.claude.com/docs/en/plugins/mods/events
- After a user interrupts a turn, mod prompts are refused until the user's next input (same API page).
- `/voice`: https://code.claude.com/docs/en/voice-dictation
- Channels: https://code.claude.com/docs/en/channels-reference
- VoiceMode: https://github.com/mbailey/voicemode
- claude-live-voice (README): https://github.com/leomerida15/claude-live-voice
- Parakeet: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3
- Supertonic: https://huggingface.co/Supertone/supertonic-3
- Piper: https://github.com/OHF-Voice/piper1-gpl
- Cohere (vendor claims, including code-switching strength): https://cohere.com/blog/transcribe-2
- Polish word error, third-party: Whisper turbo 7.7%, Parakeet 8.2%, on Apple hardware: https://dev.to/yapapp/parakeet-tdt-v3-vs-whisper-large-v3-turbo-vs-apple-speech-25-language-on-device-benchmark-on-apple-3d5n

Everything about speed, memory and quality on your laptop is estimated.

## Test before committing
1. **Mod spike on 2.1.340:** engine pipe, submit, speak, Esc recovery. Check that the speech-style instruction reaches Claude for mod-submitted prompts, and how permission and question dialogs are detected.
2. **STT bake-off:** 50 of your own Polish and English utterances with programming terms, all three models. Measure term errors and latency. Nobody I found benchmarks Polish-English mixing for these.
3. **TTS listening test:** Polish with English identifiers.
4. **Load:** peak RAM, CPU, fan noise during a real build; also on 4 cores / 8 GB.
5. **Audio:** PipeWire capture, VAD with fan and keyboard noise, pauses mid-thought.

## What would change the recommendation
- Cohere Nano runs fast on CPU and wins test 2: make it default for its 14 languages.
- Parakeet mangles terms: default to Whisper, accepting latency.
- The mod API proves unreliable or is blocked by an organization: use VoiceMode.
- claude-live-voice's code is solid: contribute engines and strict turn-taking there instead.
- Only OSI-licensed models acceptable: Piper instead of Supertonic, after checking voice licenses.
- Claude Code gains local spoken voice mode: stop.
