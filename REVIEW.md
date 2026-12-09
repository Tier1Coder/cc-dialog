# Review checklist

Check each item against the diff. Cite the AC, BR or TR ID for any finding.

- Correctness: does the change meet the acceptance criteria it claims (`docs/sdlc/spec/acceptance-criteria.md`)?
- Half-duplex: the microphone is never open while Claude works or speaks, and opens no earlier than the TR-5 delay after playback ends.
- Permissions: no spoken input can approve anything (BR-8).
- Network: none outside setup; no telemetry (TR-7).
- Secrets and data: no secrets, voice recordings or models committed.
- Licences: every downloaded model has its licence listed in the README; models are downloaded and SHA-256 verified, never bundled.
- Tests: written at the right level (unit, integration, mod, e2e); no slow or hardware-dependent test in the default run.
- Simplicity: no needless abstraction or dependency; code is short and readable.
- Dependencies: latest versions; toolchain per TR-2.
- Language: everything is in English.
- Docs: requirements are referenced by ID, not copied; decisions are recorded as ADRs.
