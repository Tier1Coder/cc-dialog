# Plan

Status: draft. Requirements are in [spec/](spec/); this plan refers to them by ID.

## Working rules

- The work is split into stages. Each stage ends with an owner approval gate.
- One branch per stage, one commit per task. Push and open a PR only with the owner's approval.
- The orchestrating agent delegates small, well-defined tasks to subagents: Haiku for mechanical work, Sonnet for code, tests and documents.
- A fresh-context verifier subagent checks each stage against the acceptance criteria.
- Verification commands per task and per stage are the checks listed in `CLAUDE.md`.

## Stage 0: Foundation (Plan + Design)

- Repository structure, tooling (uv, ruff, ty, pytest, CI, Dependabot).
- Intent, specification, ADR 0001, research, README, CLAUDE.md, REVIEW.md, test strategy.
- Gate: owner approves intent and specification.

## Stage 1: Speech benchmark (Build + Test)

- `models.py` (download with SHA-256), `speech.py`.
- `cc-dialog bench` records about 50 sentences from `evals/speech/` via `arecord`.
- Compare Parakeet v3 and Whisper large-v3-turbo on meaning preserved, latency and RAM.
- Blind listening test of Supertonic 3 against Piper.
- Threshold: at least 90 % meaning preserved and speech-to-text latency within the TR-4 target. A Polish "tak" rendered in Cyrillic disqualifies Parakeet as the only model.
- Gate: owner picks model and voice; recorded as ADR 0002. Recordings stay local.
- Done 2026-12-10: Parakeet v3 and Supertonic speaker 5 chosen, see [ADR 0002](../decisions/0002-speech-models.md).

## Stage 2: Mod spike (Design + Test)

- `hooks/`: `/dialog` command, `$.process.open`, `$.prompt.submit` as user, `turn.complete`.
- Sidecar `--fake` mode, mod tests, `protocol.md`, tsconfig, Biome and npm setup.
- Check: 30 turns, Esc and recovery, reload, background tasks, auto mode, permissions.
- Gate: if it works, continue; if it fails, write an ADR for an MCP server with a `converse` tool.

## Stage 3: Working version (Build + Test)

- `audio.py`, VAD in `speech.py` (Silero, end-of-speech silence window per TR-4, beeps), `speakable.py`, full serve, turn logic in the mod.
- Unit, integration (WAV to text to speech file, network blocked) and e2e tests.
- Manual acceptance, including one real coding task by voice.

## Stage 4: Release 0.1.0 (Deploy)

- Setup command, `marketplace.json`, `THIRD_PARTY_NOTICES.md`, `CHANGELOG.md`, README completion.
- Verifier checks every AC; fresh install.
- Tag v0.1.0 with owner approval.
