# Stage 2 live spike results

Date: 2026-12-11. Claude Code 2.1.340, model Haiku, session driven through a pseudo-terminal, sidecar in `--fake` mode (scripted utterances, replies written to a say log). Gate of stage 2 in `docs/sdlc/plan.md`.

| Check | Result |
|---|---|
| `/dialog` starts the sidecar and submits the first utterance as the user's message | pass |
| 30 turns in a row (29 questions + stop phrase, Polish and English) | pass: 29 correct replies spoken in order, no turn lost or duplicated (AC-6) |
| First tool call in a turn announces work once | pass: "Biorę się do pracy." before the shell call (AC-3, partly) |
| Stop phrase ends the mode | pass: "koniec rozmowy" ends the mode, no sidecar left (AC-5) |
| Esc during a tool call ends the mode | pass: nothing more spoken, no sidecar left (AC-5) |
| `/dialog` again after Esc | pass: starts cleanly |
| `claude -p "/dialog"` | not usable: the session ends after the command, so the loop never runs; live tests need an interactive session |

## Findings

- An English question got a Polish answer. Fixed: the spoken-mode prompt now asks for a reply in the language of the user's last message.
- When Claude backgrounded a shell command, the turn ended, the reply was spoken and the microphone reopened while the command was still running. The mic-closed rule for background work (AC-3) is not enforced yet; stage 3 handles it.
- Permission requests are not announced yet (AC-4); stage 3.

## Decision

The mod plus sidecar architecture (ADR 0001) holds. The MCP fallback is not needed.
