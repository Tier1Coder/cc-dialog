# cc-dialog

[![CI](https://github.com/Tier1Coder/cc-dialog/actions/workflows/ci.yml/badge.svg)](https://github.com/Tier1Coder/cc-dialog/actions/workflows/ci.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue.svg)](LICENSE)

A Claude Code plugin that reads Claude's replies aloud with a local voice while they stream. You talk to Claude with Claude Code's built-in `/voice` dictation. English and Polish.

<img src="./assets/demo.gif" />

▶ [Watch with sound](./assets/demo.mp4)

## Get started

1. Requirements: Linux with PipeWire (`pw-play`), Claude Code 2.1.340 or newer, and [uv](https://docs.astral.sh/uv/). uv fetches Python 3.15 by itself.

2. Install the plugin:

   ```
   /plugin install cc-dialog --marketplace Tier1Coder/cc-dialog
   ```

   From a shell: `claude plugin install cc-dialog --marketplace Tier1Coder/cc-dialog`. Answer `y` to add the marketplace, then pick a scope.

3. Optional: enable Claude Code's dictation in your settings. Add `"language": "polish"` only if you dictate in Polish.

   ```json
   {
     "language": "polish",
     "voice": { "enabled": true, "mode": "hold", "autoSubmit": true }
   }
   ```

4. Start read-aloud:

   ```
   /dialog en
   ```

   The first start downloads the voice model (about 130 MB) once and verifies it.

## Usage

- `/dialog` turns read-aloud on and off.
- `/dialog en`, `/dialog pl` or `/dialog auto` picks the language; `auto` follows yours.
- `ctrl+q` or `/dialog mute` mutes and unmutes without turning the mode off.
- Speech stops when you press Space, type, submit or press Esc.
- Code, file paths and Markdown are not read.
- Permission prompts are announced by voice but approved only on the keyboard.

## Configuration

| Option | Default | Meaning |
|--------|---------|---------|
| `uv` | `uv` | Path to uv, used to start the sidecar. |
| `language` | `pl` | Default spoken language, `pl` or `en`. Used for notices and when a sentence has no clear language. |

To download the model ahead of time: `uv run --project <plugin folder> cc-dialog setup`.

## Privacy

- `/voice` is Claude Code's own dictation: your audio is sent to Anthropic for transcription. cc-dialog never captures or stores audio.
- Replies are synthesized on your machine; no reply audio leaves it.
- No telemetry. The network is used only to download the voice model.

## Models and licences

The voice model is downloaded on first start and checked by SHA-256. It is not bundled in this repository.

| Purpose | Model | Licence |
|---------|-------|---------|
| Speech output | Supertonic 3 int8 | OpenRAIL-M |
| Language choice per word | wordfreq | Apache-2.0 code, CC-BY-SA 4.0 data |

## Development

```
uv sync
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest -m "not slow"
npm ci
npx tsc --noEmit
npx biome check
claude plugin test .
```

## Reporting bugs

Open an issue at [github.com/Tier1Coder/cc-dialog/issues](https://github.com/Tier1Coder/cc-dialog/issues).

## License

MIT, see [LICENSE](LICENSE).

Unofficial project, not affiliated with or endorsed by Anthropic. Claude and Claude Code are trademarks of Anthropic.
