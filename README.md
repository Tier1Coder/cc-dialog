# cc-dialog

Two-way spoken conversations with Claude Code, with all speech processing on your machine.

[![CI](https://github.com/Tier1Coder/cc-dialog/actions/workflows/ci.yml/badge.svg)](https://github.com/Tier1Coder/cc-dialog/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

> **Status: pre-alpha. Not usable yet.** Stage 1 is done (speech models chosen, see [ADR 0002](docs/decisions/0002-speech-models.md)); stage 2 (mod spike) is next, per the [plan](docs/sdlc/plan.md). Nothing is usable for conversation yet. Everything below describes the intended v0.1 behaviour.

## What it is

cc-dialog is an open-source Claude Code plugin that lets you talk to Claude and hear it answer, in the terminal. You speak, Claude replies aloud, and turns strictly alternate. Voice activity detection, speech recognition and speech synthesis run locally on the CPU. Only the recognised text reaches Claude.

Why not what exists today:

- The built-in `/voice` command is dictation only: audio is processed in the cloud and replies are not spoken.
- Third-party projects that speak replies are macOS-only, depend on cloud speech services, or have no Polish support.

See [docs/research/prior-art.md](docs/research/prior-art.md) for the survey.

## How it works

A Claude Code mod (TypeScript) owns turn-taking. A Python sidecar owns all audio. They talk over JSON Lines on the sidecar's stdin and stdout.

```
 Claude Code session
+-------------------+   JSON Lines    +----------------------+
| mod (TypeScript)  | <=============> | sidecar (Python)     |
| turn logic        |  stdin/stdout   | mic, VAD, STT, TTS,  |
+-------------------+                 | playback             |
                                      +----------------------+
```

One turn:

1. The sidecar listens and detects the end of your speech.
2. It transcribes the speech locally and sends the text to the mod.
3. The mod submits the text to Claude as your message; the microphone stays closed.
4. When Claude finishes, the mod strips code and Markdown from the answer and sends it back to be spoken.
5. After playback and a short pause, a beep signals that the microphone is open again.

Details: [docs/architecture/overview.md](docs/architecture/overview.md).

## Planned for v0.1

- Hands-free, strictly alternating spoken conversation.
- Replies spoken without code blocks, file paths or Markdown.
- A short spoken notice when Claude starts using tools, and a spoken report when it finishes; the microphone stays closed meanwhile.
- Permission requests announced by voice, approved only on the keyboard.
- Easy exit by a spoken phrase or Esc.
- No telemetry; no network access after setup.

## Languages

v0.1 covers the languages that Supertonic 3 supports for speech output; Whisper recognises about 99 languages, and the optional Parakeet v3 recogniser covers 25 European ones. Polish and English are tested.

## Requirements

- Linux with PipeWire or ALSA (`pw-play`, `arecord`).
- Claude Code 2.1.341 or newer.
- [uv](https://docs.astral.sh/uv/); it installs Python 3.15.
- Enough free RAM for the sidecar (see the TR-4 target in `docs/sdlc/spec/technical-requirements.md`; the stage 1 benchmark measured about 1.6 GB peak for the default recognizer, plus the voice model).

## Installation (available from v0.1)

```
/plugin install cc-dialog --marketplace Tier1Coder/cc-dialog
```

Then run the one-time setup command, which downloads and verifies the speech models.

## Usage (available from v0.1)

- Start with `/dialog`. A beep means the microphone is open.
- End with the spoken phrase "koniec rozmowy" or "stop dialog", or press Esc.
- Permission requests are read aloud, but you approve them on the keyboard.

## Privacy

- Audio stays on your machine.
- Recognised text goes to Claude exactly like text you type.
- No telemetry.
- The network is used only to download models during setup.

## Models and licences

Models are downloaded during setup and verified by SHA-256. They are never bundled in this repository. Choice and benchmark results: [ADR 0002](docs/decisions/0002-speech-models.md).

| Purpose | Model | Licence |
|---------|-------|---------|
| Speech recognition (default) | Whisper large-v3-turbo int8 | MIT |
| Speech recognition (optional, fast) | Parakeet TDT 0.6B v3 int8 | CC-BY-4.0 |
| Voice activity detection | Silero VAD | MIT |
| Speech output | Supertonic 3 int8, speaker 5 | OpenRAIL-M |

## Development

```
uv sync
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest -m "not slow"
```

See [docs/testing/strategy.md](docs/testing/strategy.md) for the test levels and [docs/sdlc/](docs/sdlc/) for intent, specification and plan.

## Benchmark

Stage 1 tooling: `cc-dialog setup` downloads the models; `cc-dialog bench record|stt|tts` records and measures. See [evals/speech/README.md](evals/speech/README.md).

## Documentation

| Folder | Content |
|--------|---------|
| [docs/sdlc/](docs/sdlc/) | Intent, plan and the specification (BR, TR, AC, out of scope) |
| [docs/architecture/](docs/architecture/) | Design overview |
| [docs/decisions/](docs/decisions/) | Architecture Decision Records |
| [docs/research/](docs/research/) | Prior art and design review |
| [docs/testing/](docs/testing/) | Test strategy |

## Roadmap

0. Foundation: repository, tooling, intent, specification, documents (done).
1. Speech benchmark: choose recognition model and voice on real recordings (done, ADR 0002).
2. Mod spike: prove turn-taking in Claude Code with a fake sidecar.
3. Working version: audio, VAD, full loop, tests, manual acceptance.
4. Release 0.1.0: setup command, marketplace entry, notices, tag.

Deliberately excluded from v0.1: see [docs/sdlc/spec/out-of-scope.md](docs/sdlc/spec/out-of-scope.md).

## License

MIT, see [LICENSE](LICENSE).

Unofficial project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.
