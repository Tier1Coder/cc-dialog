# Local voice conversation for Claude Code

## Options

| Option | For | Against |
|---|---|---|
| Built-in `/voice` plus a TTS add-on | Almost no work | Dictation audio goes to Anthropic: **fails** local processing |
| [VoiceMode](https://github.com/mbailey/voicemode) (MIT) with local servers | Established | Whisper + Kokoro by default (no Polish voice, from memory); the model drives turns through tool calls |
| [parlar](https://github.com/agent-sh/parlar) (MIT/Apache) | Closest fit: Linux, Parakeet, Piper for some languages | No Polish voice listed; listens and steers while Claude works; very small project |
| Agent SDK wrapper | Full control | Replaces the normal terminal UI |
| [Channel](https://code.claude.com/docs/en/channels-reference) | Pushes speech into a session | Research preview; custom ones need a "dangerously" flag |
| **New plugin: mod + audio helper** | Code, not the model, controls turns | New code on a young API |

## Recommendation: mod plus local Python helper

A [mod](https://code.claude.com/docs/en/plugins/mods/api) is a JavaScript plugin inside Claude Code. It needs no Stop-hook loops (capped at [8 continuations](https://code.claude.com/docs/en/hooks)):

1. `/talk` starts the helper (`$.process.open`, needs 2.1.336+) and tells Claude replies are spoken: brief, no code, prefixed with a language tag such as `[pl]`.
2. The helper records until silence, transcribes, and the mod calls `$.prompt.submit({text, asUser:true})`. Mic closes.
3. On the first tool call it says "working on it".
4. On `turn.complete` it speaks the final answer, then reopens the mic.
5. Permission prompts and questions are announced but answered on screen, so a misheard word cannot approve a command.

Half-duplex means no echo cancellation. A command stops speech; spoken barge-in is omitted.

**Speech stack, CPU only:**
- Silero VAD for end of speech.
- [Parakeet TDT 0.6B v3](https://huggingface.co/nvidia/parakeet-tdt-0.6b-v3), int8 ONNX: 25 European languages, CC-BY-4.0, FLEURS word error 7.31% Polish, 4.85% English (full model, not int8).
- [Piper](https://github.com/OHF-Voice/piper1-gpl): voices in [58 languages](https://raw.githubusercontent.com/OHF-Voice/piper1-gpl/main/docs/VOICES.md); three Polish voices [listed as CC0](https://github.com/OHF-Voice/piper1-gpl/blob/main/docs/COMMERCIAL_USE.md).
- PipeWire for audio. The MX150 stays unused.

## Trade-offs

- **Voice quality vs. maintenance and licence.** [Supertonic 3](https://huggingface.co/Supertone/supertonic-3) (31 languages, including Polish) may sound better (unproven), but was [archived in September 2026](https://github.com/supertone-inc/supertonic) and its weights carry OpenRAIL-M use restrictions. I would offer it only as an optional backend.
- **MIT.** Piper is GPL-3.0. Keep it a separate, user-installed program and check this arrangement before release. Models keep their own licences.
- **Languages.** "Every language Claude handles" is not achievable. Parakeet stops at 25. An optional Whisper large-v3-turbo backend widens input, at more CPU time; speech output is still limited to available voices.
- **Reuse vs. fit.** Adding Polish to parlar is probably less work, if its always-listening behaviour is acceptable or can be switched off.

## Verified vs. estimated

**Read in documentation (linked):** the mod calls and events above, [events](https://code.claude.com/docs/en/plugins/mods/events), [`/voice` being cloud-based](https://code.claude.com/docs/en/voice-dictation), model coverage and licences. Nothing was run or heard.

**Estimated:** 1.5–2 GB RAM while active; near-idle CPU when waiting; 0.5–2 s to transcribe a short turn on the i7; Piper faster than real time; Whisper turbo several seconds per turn. parlar [reports](https://github.com/agent-sh/parlar) about 1.4 GB and 1–2 s recognition on a newer laptop. An 8 GB laptop should cope; much older CPUs are unknown.

## Test before committing (in this order)

1. **Polish with English programming terms:** record 50 real sentences; compare Parakeet and Whisper turbo. This is the largest risk. Check whether Claude recovers the intent from errors.
2. **Piper Polish voices** reading mixed text: expect English terms to be mispronounced.
3. **Mod spike on 2.1.340:** helper survives across turns; submit works from its read loop; behaviour after Esc (submissions are refused until typed input), permission prompts, background tasks and subagents (the turn may "complete" while work continues).
4. Latency, RAM and fan noise on the reference laptop, with a build running.
5. Silence cut-off with thinking pauses.
6. Each chosen voice's model card.

## What would change the recommendation

- Parakeet fails test 1: use Whisper turbo and accept the delay.
- The mod spike fails, or an organisation blocks mods: use an `asyncRewake` Stop hook, as parlar does.
- parlar accepts Polish and half-duplex: contribute instead of publishing a new project.
- A maintained, permissively licensed, better Polish CPU voice appears: replace Piper.

*Note: I briefly saved Anthropic's public mod type file to the scratchpad, then deleted it.*
