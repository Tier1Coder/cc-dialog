# Intent: cc-dialog

## Problem

Claude Code has a built-in `/voice` command, but it is dictation only. It sends the user's audio to a cloud service and never speaks back, so the user can talk to Claude but cannot hold a conversation with it. Third-party projects that add spoken replies exist, but they are macOS-only, depend on cloud speech services, or do not support Polish. A developer who wants to talk through an idea, or drive Claude Code without looking at the screen, has no local, cross-language option on Linux.

## Proposed outcome

cc-dialog is an open-source (MIT) Claude Code plugin for two-way spoken conversation in the terminal. The user speaks, Claude answers aloud, and turns strictly alternate. All speech processing (voice activity detection, speech recognition, speech synthesis) runs on the user's machine; only the recognised text reaches Claude.

When Claude starts working with tools, it says so and stops listening. When the work is finished it gives a short spoken report and listening resumes. Permission requests are announced by voice but are always approved on the keyboard. The mode is easy to leave by a spoken phrase or by pressing Esc.

Polish and English are supported at launch. Installation is one `/plugin install` command plus a one-time setup command that downloads the speech models.

## Users

Developers who want to talk through ideas with Claude Code and drive it hands-free: while walking, with eyes off the screen, or for accessibility reasons. The first user speaks Polish and English.

## Affected systems

- Claude Code terminal session: a mod (TypeScript, function hooks) integrates with turn events, tool calls and permission requests.
- A Python speech sidecar process started by the mod, which owns microphone capture, playback and the speech models.
- The user's data directory, where downloaded speech models are stored.
- The audio stack of the host (PipeWire or ALSA).
- The project repository: README, CI, and the protocol document that defines the mod-sidecar interface.

## Constraints

- Audio never leaves the machine; no telemetry; network access only during setup.
- CPU only; must run on the reference laptop or a weaker one without excessive load.
- Linux only for v0.1.
- Code is MIT-licensed; third-party models keep their own licences, are downloaded rather than bundled, and have their licences shown to the user.
- Code stays short and simple, with static checks enforced in CI.
- Detailed requirements are in `docs/sdlc/spec/`; exclusions are in `docs/sdlc/spec/out-of-scope.md`.

## Open questions

- Are the performance targets in TR-4 achievable on the reference machine? Answered by the stage 1 benchmark: yes, after revising the latency target (ADR 0003).
- Which speech models give acceptable Polish and English quality within the TR-4 budget, and under which licences?
- Which spoken exit phrases beyond "koniec rozmowy" and "stop dialog" are worth supporting, and how are they kept from firing on ordinary speech?
- How should the mod learn that subagents and background tasks have finished, so the microphone reopens at the right moment?

## Status

Approved by the owner on 2026-12-09 (stage 0 gate).
