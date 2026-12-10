# Architecture Decision Records

This directory holds the Architecture Decision Records (ADRs) of cc-dialog. Each record captures one significant decision, the context in which it was made, and the alternatives that were rejected, so that later contributors can understand why the project looks the way it does.

## Index

| ID | Title | Status |
|----|-------|--------|
| [0001](0001-mod-plus-sidecar.md) | Claude Code mod plus local Python sidecar | Accepted (owner approval 2026-12-09); to be confirmed by the stage 2 spike |
| [0002](0002-speech-models.md) | Speech models and voice | Accepted (owner approval 2026-12-10); speech-to-text choice superseded by 0003 |
| [0003](0003-whisper-default-recognizer.md) | Whisper large-v3-turbo as the default recognizer | Accepted (owner approval 2026-12-10) |

## Conventions

- Files are named `NNNN-short-title.md`, numbered sequentially from 0001.
- Records are immutable once accepted. A changed decision is a new record that supersedes the old one; the old record's status is updated to "Superseded by NNNN".
- Valid statuses: Proposed, Accepted, Deprecated, Superseded.

## Template

The format is MADR-style.

```markdown
# NNNN. Title

- Status: Proposed | Accepted | Deprecated | Superseded by NNNN
- Date: YYYY-MM-DD

## Context

The forces at play: requirements, constraints, and the problem being solved.

## Decision

What was decided, stated in full sentences.

## Consequences

What becomes easier and what becomes harder as a result, including risks and follow-up work.

## Alternatives considered

Each rejected or deferred option with the reason it was not chosen.
```
