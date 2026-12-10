# Speech benchmark sentences

This directory holds the test set for the stage 1 speech benchmark. See `docs/sdlc/plan.md` for the stage plan and its acceptance criteria.

## Sentence set

`sentences.tsv` is tab-separated with the header `id	lang	category	text`. It has 50 utterances:

| Category | ids | Count | Description |
|---|---|---|---|
| `conversation` | `pl-01`..`pl-16` | 16 | Everyday Polish conversation with Claude about work |
| `mixed` | `mix-01`..`mix-16` | 16 | Polish mixed with English programming terms (pull request, merge, refactor, deploy, TypeScript, Docker, JSON, README, npm, async, hook, CI, lint) |
| `english` | `en-01`..`en-10` | 10 | English, including technical requests |
| `short` | `short-01`..`short-08` | 8 | Short replies and commands ("tak", "nie, cofnij to", "stop", "yes", "no, undo that") |

The `lang` column is the language of the utterance (`pl` or `en`).

## Recording

The owner reads the sentences aloud. Recordings stay local in `evals/speech/recordings/`. That directory is git-ignored and recordings are never committed.

## Language note

The Polish text is test data. It is an allowed exception to the repository's English-only rule.

## Results

Results are stored in `evals/speech/results/` as summary Markdown only. No audio is stored there. `stt.md` compares speech-to-text models, `tts.md` ranks voices and `tts-mixed.md` ranks ways of voicing English terms in Polish sentences. The raw per-utterance JSON stays local (git-ignored). The decision is in [ADR 0002](../../docs/decisions/0002-speech-models.md).
