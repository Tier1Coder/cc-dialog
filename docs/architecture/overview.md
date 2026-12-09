# Architecture overview

Status: draft design. Nothing described here is implemented yet, and details may change after the stage 2 spike. The rationale is in [ADR 0001](../decisions/0001-mod-plus-sidecar.md).

## Components

cc-dialog has two cooperating parts, connected by JSON Lines over standard input and output.

### Mod (TypeScript)

Runs inside Claude Code and owns turn-taking. It starts the sidecar with `$.process.open`, submits transcripts with `$.prompt.submit` (as the user), observes tool calls and `turn.complete`, strips the answer down to speakable text, and decides when the microphone may open. It adds context asking Claude for short, code-free replies in the user's language, with one spoken sentence before tool work.

### Sidecar (Python)

Runs as a child process, CPU only, and owns all audio: microphone capture (`arecord`), voice activity detection (Silero VAD), speech-to-text (Parakeet TDT 0.6B v3 as the starting point; Whisper large-v3-turbo as a slower, wider option), text-to-speech (engine to be settled by listening tests), and playback (`pw-play`). The sidecar plays audio itself because mod audio is silent in a Linux terminal.

### Half-duplex rule

The microphone is open only while listening. It is closed from the moment a transcript is submitted until the answer has been spoken, so no echo cancellation is needed. Barge-in is out of scope for the first version.

## Data flow

```mermaid
sequenceDiagram
    actor User
    participant Sidecar as Sidecar (Python)
    participant Mod as Mod (TypeScript)
    participant Claude as Claude turn

    User->>Sidecar: speaks (mic via arecord)
    Sidecar->>Sidecar: Silero VAD detects end of speech
    Sidecar->>Sidecar: speech-to-text
    Sidecar->>Mod: transcript (JSON Lines)
    Mod->>Claude: $.prompt.submit (as user)
    Note over Sidecar: mic closed
    Claude->>Mod: first tool call
    Mod->>Sidecar: speak short notice
    Sidecar->>User: spoken notice (pw-play), mic stays closed
    Claude->>Mod: turn.complete (final answer)
    Mod->>Mod: strip code and Markdown
    Mod->>Sidecar: speak text
    Sidecar->>Sidecar: text-to-speech
    Sidecar->>User: spoken answer (pw-play)
    Sidecar->>User: beep
    Sidecar->>Sidecar: open mic, listen
```

## Planned files

Claude Code wiring and pure logic are kept apart so that the logic can be tested without Claude Code.

- `hooks/dialog.ts`: Claude Code wiring (commands, process management, event handlers).
- `hooks/turns.ts`: pure turn logic (the state machine for listening, working, speaking).
- `src/cc_dialog/cli.py`: sidecar entry point and JSON Lines loop.
- `src/cc_dialog/speech.py`: speech-to-text and text-to-speech engines.
- `src/cc_dialog/audio.py`: microphone capture, voice activity detection, playback.
- `src/cc_dialog/speakable.py`: converting answers to text suitable for speech.
- `src/cc_dialog/models.py`: model download, pinning, and loading.

## Known constraints

- After Esc, mod submissions are refused until the user types, so the user must be told to type once to resume.
- Prompts submitted by a mod keep plugin origin even with `asUser`; auto-mode behaviour must be tested.
- Permission prompts are announced by voice but approved by keyboard.
- Languages beyond those the local models support fall back to text or a robotic voice.

## Protocol

The message protocol between mod and sidecar will be specified in `docs/architecture/protocol.md` in stage 2.
