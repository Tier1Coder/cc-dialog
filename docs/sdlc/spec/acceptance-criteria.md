# Acceptance Criteria

Each criterion is testable and traces to business (BR) and technical (TR) requirements. "Verified by" is one of: unit, integration, mod, e2e, manual, CI. Latency and load criteria are measured on the reference machine (TR-8).

### AC-1
- Statement: Given the mode was started with `/dialog` and the start beep has played, when the user speaks a Polish sentence, then it is submitted to Claude as the user's message within the TR-4 latency target after the end-of-speech silence window closes.
- Traces to: BR-1, BR-2, TR-4
- Verified by: e2e

### AC-2
- Statement: Given Claude's reply contains code blocks, file paths and Markdown, when the reply is spoken, then the synthesised text contains none of them.
- Traces to: BR-1, TR-10
- Verified by: unit

### AC-3a
- Statement: Given a turn in which Claude makes tool calls, when the first tool call occurs, then exactly one "working on it" notice is spoken.
- Traces to: BR-5
- Verified by: mod

### AC-3b
- Statement: Given a turn in which Claude makes tool calls, when the turn and its subagents and background tasks have finished, then a short spoken report is given and listening resumes; until then the microphone stays closed.
- Traces to: BR-5, TR-5
- Verified by: mod

### AC-4
- Statement: Given Claude raises a permission request, when the request appears, then it is announced by voice, and no spoken input approves it; only the keyboard can.
- Traces to: BR-8
- Verified by: mod

### AC-5
- Statement: Given the mode is active, when the user says "koniec rozmowy" or "stop dialog", or presses Esc, then the mode ends and no recording process remains running.
- Traces to: BR-9, TR-5
- Verified by: e2e

### AC-6
- Statement: Given the mode is active, when 30 consecutive turns are completed, then the turn order never goes out of sync (each user turn is followed by exactly one Claude turn).
- Traces to: BR-1, TR-1, TR-5
- Verified by: e2e

### AC-7
- Statement: Given setup has completed, when the sidecar runs a conversation, then it opens no network connection.
- Traces to: BR-3, TR-7
- Verified by: integration

### AC-8
- Statement: Given an empty data directory, when a user follows the README (one `/plugin install` command and the one-time setup command), then installation succeeds and models are stored in the XDG data directory.
- Traces to: BR-6, TR-3
- Verified by: manual

### AC-9
- Statement: Given a change to the repository, when CI runs, then the CI checks (ruff, ty, pytest, tsc in strict mode and Biome) all pass.
- Traces to: TR-9
- Verified by: CI

### AC-10a
- Statement: Given the mode is active, when the user speaks an English sentence and a Polish sentence, then each is recognised.
- Traces to: BR-2
- Verified by: e2e

### AC-10b
- Statement: Given the mode is active, when Claude replies in English or in Polish, then the reply is spoken with a voice matching its language; and the README documents the supported languages.
- Traces to: BR-2, TR-10
- Verified by: e2e

### AC-11
- Statement: Given a 10-minute session on the reference machine with no GPU in use, when Claude works on a long task, then sidecar idle CPU and peak RAM stay within the TR-4 targets, measured with a documented command.
- Traces to: BR-4, TR-3, TR-4, TR-8
- Verified by: manual

### AC-12
- Statement: Given the sidecar is started by the mod, when they exchange messages, then every message is a valid JSON Line conforming to `docs/architecture/protocol.md` (to be specified in stage 2), and malformed input is rejected without crashing the sidecar.
- Traces to: TR-1
- Verified by: unit, mod

### AC-13
- Statement: Given the repository, when its manifests and lock files are inspected, then Python 3.15 or newer is required, dependencies are limited to those in TR-2, no runtime or development dependency is outdated at the time of release, and the toolchain (uv, ruff, ty, pytest, TypeScript 7, Biome) is configured.
- Traces to: TR-2
- Verified by: unit

### AC-14
- Statement: Given a downloaded model file whose SHA-256 differs from the expected value, when setup verifies it, then the model is rejected, an error is shown, and it is not used.
- Traces to: BR-7, TR-3
- Verified by: unit

### AC-15
- Statement: Given playback has just ended, when the mode returns to listening, then the microphone opens no earlier than the TR-5 delay after playback ended.
- Traces to: TR-5
- Verified by: integration

### AC-16
- Statement: Given a Claude Code version older than 2.1.341 or a host with neither PipeWire nor ALSA tools, when the mode is started, then it refuses to start and explains which requirement is missing.
- Traces to: TR-6
- Verified by: mod

### AC-17
- Statement: Given the repository, when the README is inspected, then it lists the licence of every downloaded model.
- Traces to: BR-7, TR-3
- Verified by: unit
