# 0001. Claude Code mod plus local Python sidecar

- Status: Proposed — pending owner approval at the stage 0 gate; to be confirmed by the stage 2 spike
- Date: 2026-12-09

## Context

cc-dialog aims to let a user hold a spoken conversation with Claude Code, with speech recognition and speech synthesis running locally and on the CPU only. The main requirements are:

- Turn-taking must be reliable: the microphone must be closed while Claude works and speaks, and reopened only when the answer has been delivered.
- The normal Claude Code terminal interface must be kept.
- Polish and English must work, including English programming terms inside Polish speech.
- Audio must not be sent to a cloud service.

A two-round design review (see [the design review](../research/design-review/README.md)) produced ten independent proposals. Nine of ten designers and all three judges chose the architecture recorded here. A survey of existing projects (see [prior art](../research/prior-art.md)) found none that meets the requirements.

Claude Code mods provide the necessary hooks into the session: a mod can open a two-way child process (`$.process.open`, introduced in Claude Code 2.1.336), submit text as the user (`$.prompt.submit` with `asUser`), and read the final answer at `turn.complete`.

## Decision

cc-dialog is built as two cooperating parts:

1. A TypeScript mod that owns turn-taking. It starts and stops the sidecar, submits transcripts, watches turn events, prepares the final answer for speech, and enforces the half-duplex rule in code.
2. A Python sidecar that owns all audio: microphone capture, voice activity detection, speech-to-text, text-to-speech, and playback. It runs on the CPU only.

The mod and the sidecar communicate over standard input and output using JSON Lines. The message protocol will be specified in `docs/architecture/protocol.md` during stage 2.

Because mod audio playback is silent in a Linux terminal, the sidecar plays audio itself. Because turn-taking lives in the mod, it does not depend on the model remembering to call a tool.

This decision is provisional until the stage 2 spike (a mod spike of 30 turns, plus a benchmark on the user's own voice) confirms that the Claude Code mod API behaves as the judges found.

## Consequences

Positive:

- Turn-taking is enforced by code, not by a prompt convention.
- The normal terminal interface is preserved.
- No cloud audio processing; models can be swapped inside the sidecar without touching the mod.
- Pure turn logic can be unit-tested without Claude Code or audio hardware.

Negative and risks:

- Esc lock-out: after the user presses Esc, mod submissions are refused until the user types something. The mod must detect this state and tell the user, and voice-only recovery is not possible.
- Plugin-origin prompts: prompts submitted by a mod keep plugin origin even with `asUser`. Behaviour under auto mode and permission handling must be tested explicitly.
- The mod API is young and may change; the project depends on Claude Code 2.1.341 or later.
- Two runtimes (TypeScript and Python) must be installed and kept in sync.
- Permission prompts are announced by voice but approved by keyboard.

## Alternatives considered

- MCP server with a `converse` tool. This is the approach of VoiceMode. The model, not code, decides when to listen, and a blocking listen through a tool call moves to the background after two minutes by default. Kept as the fallback if the stage 2 spike fails.
- Stop hook. Speech would arrive as hook feedback, with a cap on continuations; fragile and not suited to starting a listen cycle.
- Adopt VoiceMode. Least code, but its default local voice (Kokoro) has no Polish and the model drives the loop. It remains a possible base if it gains a deterministic listening loop and Polish speech output.
- Standalone Agent SDK application. Full control, but it loses the normal terminal interface, and Anthropic advises API keys for products built on the Agent SDK. All three judges rejected it.
- Built-in `/voice`. Dictation only; audio is processed by Anthropic's cloud and replies are not spoken.
