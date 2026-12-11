# CLAUDE.md

cc-dialog: local two-way voice conversation for Claude Code. A TypeScript mod owns turn-taking; a Python sidecar owns audio. Status: pre-alpha, see `docs/sdlc/plan.md`.

## Conventions

- Everything in the repo is English: code, comments, docs, commits.
- Keep code short and simple. No needless abstraction, no needless dependencies.
- Always use the latest package versions; check PyPI or npm before adding or pinning.
- Prefer fast Rust/Go tools: uv, ruff, ty, Biome, TypeScript 7.
- Requirements live in `docs/sdlc/spec/`. Reference IDs (BR-, TR-, AC-) in commits and PRs; never copy requirement text into code.
- Record decisions as ADRs in `docs/decisions/` (new record supersedes; never edit an accepted one).
- Never commit voice recordings or models. Never let speech approve a permission.

## Where things live

```
src/cc_dialog/   Python sidecar (cli.py, models.py (download + SHA-256), speech.py (VAD, STT, TTS), bench.py (benchmark); later audio, speakable)
hooks/           TypeScript mod (dialog.ts engine wiring, turns.ts pure turn logic)
tests/           unit/, integration/, mod tests, e2e
evals/speech/    benchmark sentences (recordings stay local, git-ignored)
docs/sdlc/       intent.md, plan.md, spec/ (BR, TR, AC, out-of-scope)
docs/architecture/  overview and protocol
docs/decisions/  ADRs
docs/research/   prior art, design review
docs/testing/    strategy, manual acceptance
.claude-plugin/  plugin manifest
.github/         CI and Dependabot
```

## Checks

```
uv sync
uv run ruff check
uv run ruff format --check
uv run ty check
uv run pytest -m "not slow"
npx tsc --noEmit
npx biome check
claude plugin validate .
claude plugin test .
```

Slow tests: `uv run pytest -m slow`. Live tests need an interactive session: `claude -p` ends before the dialog loop runs.

## Tests

- unit: no models, no hardware.
- integration: real models, marker `slow`, network blocked.
- mod: `claude plugin test` with a fake sidecar.
- e2e: full loop with file-based audio.
See `docs/testing/strategy.md`.

## Recurring mistakes

Append a one-line entry here when the same mistake happens twice.
