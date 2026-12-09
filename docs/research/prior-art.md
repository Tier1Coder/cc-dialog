# Prior art

This document lists existing projects reviewed before cc-dialog was designed, and why none of them meets the requirements: local processing, reliable turn-taking, spoken replies, Polish and English, and the normal Claude Code interface. Details were taken from project pages and from the design review; star counts and licences may have changed.

## Projects reviewed

### VoiceMode (mbailey/voicemode)

MIT licence, about 1.5k stars. An MCP server and Claude Code plugin. The model calls a `converse` tool to speak and to listen, with silence detection ending the recording. It can use local Whisper.cpp and Kokoro, or the OpenAI API. It does not meet our needs because Kokoro has no Polish voice and, more fundamentally, the model rather than code decides when to listen, so turn-taking is a prompt convention instead of a guarantee.

### duck_talk (dhuynh95/duck_talk)

MIT licence. A relay server with an iPhone client. Listening uses Gemini Live (a cloud service); replies are spoken with sentence-streaming text-to-speech, and saying "stop" interrupts. It does not meet our needs because speech recognition is not local.

### aglink-voice (tyranno/aglink-voice)

No licence. A Windows VS Code extension using local Whisper and Supertonic. A Stop hook reads answers aloud and transcripts are pasted into VS Code. It does not meet our needs because it targets Windows and VS Code, and, with no licence, its code cannot be reused.

### claude-voice (jvosloo/claude-voice)

MIT licence. macOS only. A push-to-talk hotkey types transcripts into the terminal; a hook speaks short notices or summaries and skips code blocks. It does not meet our needs because it is limited to macOS and relies on keystroke injection and push-to-talk rather than a hands-free loop.

### Claude Code built-in /voice

Part of Claude Code. Dictation only: audio is processed by Anthropic's cloud and replies are not spoken. It does not meet our needs because processing is not local and there is no spoken output.

## Also mentioned by reviewers

These were named during the design review and have not been verified.

- Local-VoiceMode-LLM (MIT): Parakeet and Supertonic, driven by a skill; no stated Polish support.
- parlar: supports barge-in.
- roilanrodriguez55/claude-voice: a Linux mod; Spanish only.
- talk-mode: a Linux mod that needs a browser.

## Conclusion

No reviewed project combines local CPU-only recognition and synthesis, Polish, code-enforced turn-taking, and the normal terminal interface. This gap is the reason cc-dialog is a new project; see [ADR 0001](../decisions/0001-mod-plus-sidecar.md).
