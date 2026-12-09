# Out of Scope for v0.1

Items listed here are deliberately excluded from v0.1. "Later" states whether the item may be reconsidered in a future version.

| Item | Reason | Later? |
|------|--------|--------|
| Barge-in (interrupting speech) | Needs echo cancellation and full-duplex audio; v0.1 is half-duplex. | Possibly |
| Wake word | Needs an always-listening loop, which conflicts with the idle-load goal. | Possibly |
| macOS and Windows | v0.1 targets the Linux audio stack only. | Possibly |
| GPU acceleration | v0.1 is CPU only to keep setup simple and portable. | Possibly |
| Cloud speech recognition or synthesis | Contradicts the local-processing principle. | No |
| Approving permissions by voice | A misrecognised word must never grant access. | No |
| Reading code aloud | Code is not useful as speech; replies are stripped of it. | No |
| Speaker identification | Not needed for a single-user local session. | Possibly |
| Voice cloning | Adds licensing, ethical and model-size burdens. | No |
| IDE extensions and mobile or phone clients | v0.1 is a terminal plugin only. | Possibly |
| Translation between languages | Out of the conversational purpose; adds models and latency. | Possibly |
| Streaming partial speech output | Complicates turn ordering; v0.1 speaks complete replies. | Possibly |
