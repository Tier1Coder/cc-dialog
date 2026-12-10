# Sidecar protocol

Implements TR-1: the mod (TypeScript) and the sidecar (Python) talk as JSON Lines over the sidecar's stdin and stdout.

## Framing

- One JSON object per line, UTF-8, newline-terminated.
- stdin carries commands from the mod; stdout carries events to the mod.
- stdout carries only protocol lines, flushed after each. stderr is free-form logging.

## Commands

| Command | Answer |
|---|---|
| `{"cmd":"listen"}` | `heard` (with text) or `silence` (nothing said) |
| `{"cmd":"say","text":"..."}` | `spoken`, after playback finished |
| `{"cmd":"stop"}` | `stopped`; cancels whatever runs and goes idle |
| `{"cmd":"quit"}` | none; the sidecar exits 0 |

EOF on stdin also exits 0.

## Events

| Event | Meaning |
|---|---|
| `{"event":"ready"}` | sent once at start |
| `{"event":"heard","text":"..."}` | answer to `listen` |
| `{"event":"silence"}` | answer to `listen`, nothing was said |
| `{"event":"spoken"}` | answer to `say` |
| `{"event":"stopped"}` | answer to `stop` |
| `{"event":"error","message":"..."}` | bad line or failing command; the sidecar keeps running |

## Ordering

Every command except `quit` gets exactly one answering event, in order.

## Fake mode

`cc-dialog serve --fake SCRIPT [--say-log PATH]` loads no models and plays no audio. SCRIPT holds one utterance per line (blank lines and lines starting with `#` are ignored). Each `listen` returns the next utterance as `heard`; once the script is exhausted it returns `silence`. Each `say` is answered `spoken` at once, and its text is appended as one line to PATH if given.

## Example

```
sidecar> {"event":"ready"}
mod>     {"cmd":"listen"}
sidecar> {"event":"heard","text":"ile to dwa plus dwa?"}
mod>     {"cmd":"say","text":"Cztery."}
sidecar> {"event":"spoken"}
mod>     {"cmd":"listen"}
sidecar> {"event":"silence"}
mod>     {"cmd":"quit"}
```
