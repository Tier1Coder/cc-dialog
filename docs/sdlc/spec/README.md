# cc-dialog Specification

This directory holds the specification for cc-dialog, following the stage artifacts intent.md, then spec, then plan.md. The intent is in `../intent.md`.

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
- Every acceptance criterion names the BR and TR IDs it traces to and how it is verified (unit, integration, mod, e2e, manual).
- Plans and commits refer to IDs rather than copying text.

## Traceability: AC to BR and TR

| AC | BR | TR | Verified by |
|----|----|----|-------------|
| AC-1 | BR-1, BR-2 | TR-4 | e2e |
| AC-2 | BR-1 | TR-10 | unit |
| AC-3 | BR-5 | TR-5 | mod |
| AC-4 | BR-8 | | mod |
| AC-5 | BR-9 | TR-5 | e2e |
| AC-6 | BR-1 | TR-1, TR-5 | e2e |
| AC-7 | BR-3 | TR-7 | integration |
| AC-8 | BR-6 | TR-3 | manual |
| AC-9 | BR-7 | TR-9 | integration |
| AC-10 | BR-2 | TR-10 | e2e |
| AC-11 | BR-4 | TR-3, TR-4, TR-8 | manual |
| AC-12 | | TR-1 | integration |
| AC-13 | | TR-2 | integration |
| AC-14 | BR-7 | TR-3 | unit |
| AC-15 | | TR-5 | integration |
| AC-16 | | TR-6 | mod |

## Coverage

| Requirement | Covered by |
|-------------|------------|
| BR-1 | AC-1, AC-2, AC-6 |
| BR-2 | AC-1, AC-10 |
| BR-3 | AC-7 |
| BR-4 | AC-11 |
| BR-5 | AC-3 |
| BR-6 | AC-8 |
| BR-7 | AC-9, AC-14 |
| BR-8 | AC-4 |
| BR-9 | AC-5 |
| TR-1 | AC-6, AC-12 |
| TR-2 | AC-13 |
| TR-3 | AC-8, AC-11, AC-14 |
| TR-4 | AC-1, AC-11 |
| TR-5 | AC-3, AC-5, AC-6, AC-15 |
| TR-6 | AC-16 |
| TR-7 | AC-7 |
| TR-8 | AC-11 |
| TR-9 | AC-9 |
| TR-10 | AC-2, AC-10 |
