# Test strategy

Acceptance criteria are in [../sdlc/spec/acceptance-criteria.md](../sdlc/spec/acceptance-criteria.md). Each AC names its level; this document describes the levels.

## Levels

| Level | Tooling | Scope | ACs |
|-------|---------|-------|-----|
| Unit | pytest | Pure Python logic: protocol parsing, text sanitiser, SHA-256 check, and pyproject and package manifest checks. No models, no hardware. | AC-2, AC-12 (Python parser), AC-13, AC-14, AC-17 |
| Integration | pytest, marker `slow` | Sidecar process with real models on CC0 WAV fixtures from Mozilla Common Voice. Network blocked. | AC-7, AC-15 |
| Mod | `claude plugin test`, `*.test.ts` | Mod behaviour against a fake sidecar, including the turn state machine (TypeScript, `hooks/turns.ts`), which is tested here and not with pytest. | AC-3a, AC-3b, AC-4, AC-12 (mod side), AC-16 |
| E2E | scripted | Full loop with file-based audio instead of a microphone. | AC-1, AC-5, AC-6, AC-10a, AC-10b |
| Manual acceptance | human, live microphone | Install flow and load on the reference machine. Checklist in `docs/testing/manual-acceptance.md` (written in stage 3). | AC-8, AC-11 |
| CI | GitHub Actions | The CI workflow itself passing on the repository. | AC-9 |

Many ACs also have unit-level tests of their parts; the table lists the level that verifies the criterion.

## Where tests run

- CI (as in `ci.yml`): `uv sync --locked`, `ruff check`, `ruff format --check`, `ty check` and `pytest -m "not slow"` (unit tests and anything not needing models).
- Locally: slow integration tests, mod tests and e2e. Mod tests (and the TypeScript checks of AC-9) move to CI once `claude plugin test` is proven runnable there.
- Manual acceptance: before each release.

## Rules

- Never commit voice recordings or models. Only CC0 fixtures under `tests/fixtures/` are allowed.
- Integration tests run with the network blocked; this is how AC-7 is verified.
- Tests assert behaviour from the ACs, not implementation details.
