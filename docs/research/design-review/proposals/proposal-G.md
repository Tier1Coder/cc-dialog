# Proposal G: local voice conversation with Claude Code

## Options considered
1. **Built-in `/voice` in Claude Code.** Audio is transcribed on Anthropic's servers and replies are not spoken. Rejected: speech is not local.
2. **Adopt VoiceMode (MIT, 9.2.1).** An MCP `converse` tool using local whisper.cpp and Kokoro, with almost no code to write. However, the model decides when to listen, so "say it's working, stop listening, then report" is a prompt convention, not a guarantee. Kokoro has no Polish voice.
3. **Hooks plus typing text into the terminal.** On Wayland, text injection is fragile. Rejected.
4. **New thin orchestrator (recommended).** A Python state machine that drives the installed Claude Code 2.1.340 through the Claude Agent SDK (`ClaudeSDKClient`, `cli_path=`). One Apache-2.0 library, sherpa-onnx, handles voice detection, speech recognition and TTS.

## Recommendation: option 4
- **Loop:** LISTEN (Silero VAD), then speech-to-text, then send the prompt. When tool use begins, it says "working on it" in the user's language and keeps the mic closed. When the result arrives, it speaks a short summary and returns to LISTEN.
- **Instructions added to Claude's system prompt:** reply in the user's language, end with 1–3 sentences meant to be spoken, never read code aloud.
- Push-to-talk is a fallback for noisy rooms.
- **Why:** turn-taking is enforced in code. It needs only the CPU and two dependencies, about 600–1000 lines (estimate).

**Speech recognition trade-off:**
- Default: **Parakeet-TDT-0.6B-v3**, int8. 25 European languages including Polish, detects the language automatically, very fast on a CPU.
- Option: **Whisper large-v3-turbo** for about 99 languages, at a latency cost.
- Coverage against speed is a user setting.

**TTS trade-off:**
- **Piper voices:** Polish plus about 40 other languages, very light on the CPU, moderate quality.
- **Kokoro:** an option for better English.
- Chatterbox Multilingual sounds better but needs a GPU.

**MX150:** driver branch 580 is NVIDIA's last for Pascal, so the design is CPU-only and GPU use is optional.

## Verified
- `/voice` runs in the cloud and supports Polish: https://code.claude.com/docs/en/voice-dictation
- VoiceMode is MIT, version 9.2.1 (2026-12-01): https://pypi.org/pypi/voice-mode/json. The ESC regression introduced in Claude Code 2.1.105 was fixed in 2.1.120: https://github.com/mbailey/voicemode/discussions/349
- Parakeet v3 covers 25 languages including Polish and detects the language automatically: https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3. **Licence conflict:** CC-BY-4.0 on that page, but NVIDIA's own pages name the NVIDIA Open Model License.
- sherpa-onnx is Apache-2.0, version 2.0.4, and ships Parakeet v3 int8: https://csukuangfj.github.io/sherpa/onnx/pretrained_models/offline-transducer/nemo-transducer-models.html
- The Agent SDK supports `cli_path` and `interrupt()`; it is MIT, version 0.2.190: https://github.com/anthropics/claude-agent-sdk-python
- Driver 580 is the last for Pascal: https://www.tomshardware.com/pc-components/gpu-drivers/nvidia-to-axe-maxwell-pascal-and-volta-gpus-with-end-of-driver-support-580-series-drivers-will-be-the-last-to-support-gtx-900-and-1000-cards
- Piper's code is now GPL-3.0 (piper1-gpl), and the base model behind the Polish voices is disputed: https://huggingface.co/rhasspy/piper-voices/discussions/94
- Pocket TTS does not officially support Polish: https://github.com/kyutai-labs/pocket-tts

## Estimated (not measured)
- Parakeet on the i7-10850H: under 0.5 s per 10 s utterance (third-party RTF of about 0.05).
- Whisper turbo int8 on the CPU: 2–5 s.
- About 2–3 GB of RAM. CPU spikes only during speech processing.

## Test before committing
1. Polish speech with English code terms ("zrób refactor funkcji w utils.py"): word error rate and latency, Parakeet against Whisper, on the reference laptop.
2. Language detection on short, mixed-language utterances.
3. The Agent SDK with the pinned 2.1.340 binary: tool-event streaming, interrupt, resume.
4. Licensing: whether the espeak-ng copy in sherpa-onnx is GPL, each voice's licence, and Parakeet's licence. Downloading models at runtime rather than shipping them keeps the repository MIT.
5. The mic closed during TTS playback on PipeWire. Interrupting Claude by speaking would need echo cancellation.
6. Native-speaker judgement of the Polish Piper voices.

## What would change it
- VoiceMode gains a deterministic listening loop and Polish TTS: extend VoiceMode instead.
- Parakeet's licence or its Polish accuracy fails: make Whisper turbo the default and accept slower replies.
- The Agent SDK cannot drive 2.1.340: use `claude -p --input-format stream-json --output-format stream-json` directly.
- A capable GPU: higher-quality multilingual TTS becomes viable.
