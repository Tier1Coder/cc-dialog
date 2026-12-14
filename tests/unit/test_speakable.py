import pytest

from cc_dialog.speakable import prepare, runs, segments, split_sentences

CASES = [
    # (name, text, lang, expected)
    ("empty", "", "pl", ""),
    ("whitespace only", "  \n\n ", "pl", ""),
    ("only fenced code", "```python\nprint(1)\n```", "pl", ""),
    ("only unclosed fence", "```\nprint(1)", "en", ""),
    ("fence between text", "Before.\n```sh\nls\n```\nAfter.", "en", "Before. After."),
    ("tilde fence", "~~~\nx = 1\n~~~\nDone.", "en", "Done."),
    ("indented code", "Example:\n\n    x = 1\n    y = 2\n\nDone.", "en", "Example: Done."),
    ("short inline code kept", "Run `pytest` now.", "en", "Run pytest now."),
    ("long inline code dropped", "Run `uv run pytest -m slow` now.", "en", "Run this command now."),
    ("inline code with slash dropped", "See `src/app` now.", "en", "See now."),
    ("heading", "# Title\nText here.", "en", "Title. Text here."),
    (
        "emphasis",
        "This is **bold**, *italic* and __strong__ text.",
        "en",
        "This is bold, italic and strong text.",
    ),
    ("snake case split", "Use my_var here.", "en", "Use my var here."),
    ("blockquote", "> quoted line", "en", "quoted line."),
    ("bullets", "- one\n- two\n* three", "en", "one. two. three."),
    ("numbered list", "1. first\n2) second", "en", "first. second."),
    ("nested bullet", "- a\n    - b", "en", "a. b."),
    ("table", "| a | b |\n|---|---|\n| 1 | 2 |", "en", "a b. one two."),
    ("html tags", "Hello <b>world</b><br/> again.", "en", "Hello world again."),
    ("link", "See [the docs](https://example.com/x) please.", "en", "See the docs please."),
    ("bare url", "Open https://example.com/a?b=1 now.", "en", "Open link now."),
    ("path with slash", "Edit src/cc_dialog/cli.py today.", "en", "Edit today."),
    ("file extension", "Edit cli.py today.", "en", "Edit cli dot pee why today."),
    ("path keeps sentence end", "I changed src/a.py.", "en", "I changed."),
    ("lines joined", "one\ntwo\nthree", "en", "one two three."),
    ("paragraphs", "One.\n\nTwo", "en", "One. Two."),
    ("adds period", "Done", "en", "Done."),
    ("keeps question mark", "Done?", "en", "Done?"),
    ("unknown language", "Zrób commit.", "xx", "Zrób commit."),
    ("bad language name", "Zrób commit.", "../pl", "Zrób commit."),
    (
        "mixed reply",
        "## Plan\n- Zrób `commit`\n- Edytuj `src/a.py`\n\n```sh\ngit push\n```",
        "pl",
        "Plan. Zrób commit. Edytuj.",
    ),
]


@pytest.mark.parametrize(
    ("text", "lang", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES]
)
def test_prepare(text: str, lang: str, expected: str) -> None:
    assert prepare(text, lang) == expected


def test_segments_prepare_each_sentence_in_its_language():
    got = segments("To jest dość długie zdanie. The price is 5% of the total cost.", "pl")
    assert got == [
        ("To jest dość długie zdanie.", "pl", 0.0),
        ("The price is five percent of the total cost.", "en", 0.0),
    ]


def test_split_sentences():
    assert split_sentences("Jeden dwa trzy cztery. Pięć sześć siedem osiem! Dziewięć?") == [
        "Jeden dwa trzy cztery.",
        "Pięć sześć siedem osiem! Dziewięć?",
    ]
    assert split_sentences("") == []
    assert split_sentences("No bez kropki") == ["No bez kropki"]
    # short fragments join the next sentence; a short tail joins the previous one
    assert split_sentences("Np. to jest dłuższe zdanie. Ok.") == ["Np. to jest dłuższe zdanie. Ok."]


@pytest.mark.parametrize(
    ("sentence", "expected"),
    [
        ("Mów śmiało, I'm ready to help.", [("Mów śmiało,", "pl"), ("I'm ready to help.", "en")]),
        (
            "Siema, u mnie wszystko gra, dzięki! "
            "I'm doing great and ready to help, so co dziś robimy?",
            [
                ("Siema, u mnie wszystko gra, dzięki!", "pl"),
                ("I'm doing great and ready to help, so", "en"),
                ("co dziś robimy?", "pl"),
            ],
        ),
        (
            "Sure thing! Today is a great day, żeby zrobić coś fajnego, so let me know what you'd "
            "like to work on, a ja chętnie pomogę.",
            [
                ("Sure thing! Today is a great day,", "en"),
                ("żeby zrobić coś fajnego,", "pl"),
                ("so let me know what you'd like to work on,", "en"),
                ("a ja chętnie pomogę.", "pl"),
            ],
        ),
        (
            "Super, to zrobimy tak: first we run the tests, a potem robimy deploy.",
            [
                ("Super, to zrobimy tak:", "pl"),
                ("first we run the tests,", "en"),
                ("a potem robimy deploy.", "pl"),
            ],
        ),
        (
            "To jest naprawdę great idea, I love it.",
            [("To jest naprawdę", "pl"), ("great idea, I love it.", "en")],
        ),
        (
            "Since the 4080 is mostly sold out, a newer card might be better value.",
            [("Since the 4080 is mostly sold out, a newer card might be better value.", "en")],
        ),
        ("Kosztuje od 4500 do 5000 złotych.", [("Kosztuje od 4500 do 5000 złotych.", "pl")]),
        ("OK.", [("OK.", "pl")]),
        ("Tak.", [("Tak.", "pl")]),
        (
            "Mam nadzieję, że wszystko działa, let me know.",
            [("Mam nadzieję, że wszystko działa,", "pl"), ("let me know.", "en")],
        ),
        (
            "Odpaliłem testy i wszystkie przeszły, więc możemy zrobić merge.",
            [("Odpaliłem testy i wszystkie przeszły, więc możemy zrobić", "pl"), ("merge.", "en")],
        ),
    ],
)
def test_runs(sentence, expected):
    assert [(t, lang) for t, lang, _ in runs(sentence, "pl")] == expected


def test_runs_pauses():
    got = runs("Mów śmiało, I'm ready to help, so let me know.", "pl")
    assert [p for *_, p in got] == [0.12, 0.0]
    got = runs("To jest naprawdę great idea, I love it.", "pl")
    assert [p for *_, p in got] == [0.04, 0.0]


def test_runs_empty():
    assert runs("", "pl") == []
