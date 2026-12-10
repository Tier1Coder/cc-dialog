# Technical Requirements

Technical requirements state constraints the solution must respect. They are not an implementation design. Business needs are in `business-requirements.md`.

| ID | Requirement |
|----|-------------|
| TR-1 | Architecture: a Claude Code mod (TypeScript, function hooks) plus a Python speech sidecar process. They communicate as JSON Lines over the sidecar's stdin and stdout. The protocol will be specified in `docs/architecture/protocol.md` in stage 2. |
| TR-2 | Python 3.15 or newer. Dependencies are kept minimal and at their latest versions; the pinned versions live in `pyproject.toml` and `uv.lock`. sherpa-onnx provides VAD, STT and TTS, alongside numpy. Python tooling: uv, ruff, ty, pytest. Mod tooling: TypeScript 7 and Biome. |
| TR-3 | CPU only. Speech models are downloaded to the user data directory (XDG data home, for example `~/.local/share/cc-dialog`) and verified by SHA-256 before use. |
| TR-4 | Performance targets on the reference machine: speech-to-text result with the default recognizer within 4 s at the 90th percentile after the end-of-speech silence window closes (the silence window itself, about 1.5 s, is not counted; measured: median 3.1 s, p90 4.0 s; see ADR 0003); sidecar peak RAM at most 2 GB; idle CPU at most 2 % while Claude works. |
| TR-5 | Half-duplex operation: the microphone opens no earlier than 300 ms after playback ends, and stays closed while Claude works, including subagents and background tasks. |
| TR-6 | Linux with PipeWire or ALSA (`arecord`, `pw-play`). Claude Code 2.1.341 or newer, which provides `$.process.open`. |
| TR-7 | No telemetry. Network access only during setup (model download). |
| TR-8 | Reference machine: Intel Core i7-10850H (6 cores), 30 GB RAM, NVIDIA MX150 (unused), Ubuntu 24.04, Wayland. |
| TR-9 | Code quality: ruff lint and format, ty type checking, tsc in strict mode, Biome. Code is short and simple, without needless abstraction. All checks run in CI. |
| TR-10 | Replies meant for speech have code blocks, file paths and Markdown removed before synthesis. The synthesis voice is chosen by the language of the reply. |
