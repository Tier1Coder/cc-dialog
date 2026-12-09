# cc-dialog Specification

This directory holds the specification for cc-dialog. The stage artifacts come in this order: intent (`../intent.md`), then the spec (this directory), then the plan (`../plan.md`).

## Files

| File | Content |
|------|---------|
| `business-requirements.md` | What users need (BR-n). |
| `technical-requirements.md` | Constraints on the solution (TR-n), not implementation. |
| `out-of-scope.md` | What v0.1 deliberately does not do, with reasons. |
| `acceptance-criteria.md` | Testable criteria (AC-n) in Given/When/Then form. |

Each file holds only its own kind of content.

## IDs

- IDs are stable. They are never renumbered or reused; a removed item leaves a gap.
- BR-n is a business requirement, TR-n a technical requirement, AC-n an acceptance criterion.
- A requirement that carries two ideas may be split into sub-IDs such as BR-2a and BR-2b.
- Every acceptance criterion names the BR and TR IDs it traces to and how it is verified (unit, integration, mod, e2e, manual, CI).
- Plans and commits refer to IDs rather than copying text.

## Traceability

Traceability is the "Traces to" line of each AC in `acceptance-criteria.md`. There are no separate traceability tables.
