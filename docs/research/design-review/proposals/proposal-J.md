# Local voice conversation for Claude Code

## Options

| Option | For | Against |
|---|---|---|
| Built-in `/voice` | No work | Cloud transcription, no spoken replies. Rejected. |
| VoiceMode (MIT) + local servers | Exists | Claude must call a voice tool each turn; its Kokoro voice lacks Polish (from memory), so needs another TTS server |
| Channels | Pushes speech into a session | Research preview; custom channels need a development flag |
| Terminal wrapper or hooks (e.g. claude-voice) | Exists | Types into a pseudo-terminal; that project ships English/Spanish and is very young |
| **New mod + Python sidecar** | Turn-taking enforced by code, normal terminal UI | New code on a young API |

## Recommendation: mod + sidecar

A **mod** (small JS plugin) starts a **Python process** (`$.process.open`) handling microphone, speech detection, transcription and speech.

1. `/talk`: record (`pw-record`) until Silero detects about 1 s of silence.
2. Transcribe; send with `$.prompt.submit({asUser: true})`; close the mic.
3. First tool call: say "Working on it".
4. `turn.complete`: speak `e.answer` (code and markdown stripped), then listen.
5. Permission prompt or question: say "I need you at the screen". Approval stays on the keyboard.

A system-prompt addition asks for short, speakable answers. The mic is closed during playback, so no echo cancellation; no barge-in.

**Speech stack:** `sherpa-onnx` runs all three models in one dependency, CPU only (ignore the MX150).

| Role | Default | Trade-off |
|---|---|---|
| Transcription | Parakeet TDT v3 int8 | Light, but 25 European languages only |
| Optional | Whisper large-v3-turbo | 99 languages (strong in about 10), likely better Polish, much slower |
| Speech | Supertonic 3 | 31 languages including Polish; **upstream archived September 2026**; OpenRAIL-M weights carry use restrictions |
| Fallback | espeak-ng | Very wide coverage, robotic |

Piper is the other voice option, but its maintained engine is GPL-3 and voice data licences need checking.

**Licensing:** code is MIT; models download at first run, with their licences shown. Check whether the `sherpa-onnx` wheel bundles GPL espeak-ng before claiming a permissive stack.

Speech stays local; transcripts still go to Claude.

## Verified (read, not run)

- `/voice` is cloud-based: https://code.claude.com/docs/en/voice-dictation
- Prompt submission, processes, Esc behaviour: https://code.claude.com/docs/en/plugins/mods/api.md
- `turn.complete` carries the answer: https://code.claude.com/docs/en/plugins/mods/events.md
- Parakeet: CC BY 4.0, Polish WER 7.3% (FLEURS): https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3
- Whisper turbo: MIT: https://huggingface.co/openai/whisper-large-v3-turbo
- Supertonic archive and licence: https://github.com/supertone-oss-archive/supertonic
- sherpa-onnx runs Supertonic 3: https://k2-fsa.github.io/sherpa/onnx/tts/supertonic.html
- VoiceMode: https://github.com/mbailey/voicemode
- Nemotron (search summary only): https://huggingface.co/nvidia/nemotron-3.5-asr-streaming-0.6b
- claude-voice: https://github.com/jcarranz97/claude-voice
- Channels (search summary only): https://code.claude.com/docs/en/channels
- Piper licence (search summary only): https://github.com/OHF-Voice/piper1-gpl

## Estimated

- RAM 1.5–2.5 GB for the sidecar; near-idle CPU while Claude works.
- Parakeet: 0.5–1.5 s for a 5 s utterance (community figures report real-time factor about 0.2 on 4 threads).
- Whisper turbo: 3–8 s per utterance.
- A recent 4-core, 8 GB laptop should cope with the default.

## Test before committing (in this order)

1. **Mod loop on 2.1.340:** a long-lived child, 30+ turns, Esc, reload, background tasks finishing.
2. **Authority:** plugin-submitted turns apparently do not count as the person's own unless tied to a user action (type declarations). Check effects on auto mode and spoken instructions such as "push it".
3. **Your voice:** 50 Polish sentences with English programming terms, through Parakeet, Whisper (language forced) and Nemotron 3.5 (40 locales, streaming). I found no Polish–English code-switching benchmark. Whisper can translate instead of transcribe when language is unset.
4. **Pronunciation** of English terms inside Polish speech; choose the reply language by text detection.
5. Latency, peak RAM and fan noise; endpoint silence length; laptop speakers and mic.

## What would change the recommendation

- **Mod API fails test 1 or 2:** use VoiceMode with a small local Polish-capable TTS server.
- **Parakeet mangles terms:** try Nemotron, then Whisper.
- **Non-European languages are required at launch:** default to Whisper or Nemotron according to hardware.
- **OpenRAIL-M or an archived dependency is unacceptable:** use Piper as a separately installed program, or evaluate MOSS-TTS-Nano.
- **Claude Code adds local speech or spoken replies:** drop the corresponding part.
