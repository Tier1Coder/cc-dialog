"""Spell acronyms and identifiers for a TTS voice; wordfreq decides what is a common word."""

import re
from functools import cache

from wordfreq import word_frequency

LETTERS = {
    "pl": "a be ce de e ef gie ha i jot ka el em en o pe ku er es te u fau wu iks igrek zet",
    "en": "ay bee see dee ee eff gee aitch eye jay kay el em en oh pee cue ar ess tee you vee "
    "double-you ex why zee",
}
DOT = {"pl": "kropka", "en": "dot"}
UP, LO = "A-ZĄĆĘŁŃÓŚŹŻ", "a-ząćęłńóśźż"
PART = re.compile(rf"[A-Z]{{2,}}(?![{LO}])|[{UP}]?[{LO}]+|[{UP}]|\d+")
SEPARATOR = re.compile(r"(?<=[^\W\d_])[-_](?=[^\W\d_])")
DOTTED = re.compile(rf"[^\W\d_][\w-]*(?:\.[^\W\d_][\w-]*)+(?<![{UP}])")
CVC = re.compile("[^aeiouyąęó][aeiouyąęó][^aeiouyąęó]")
VOWEL, CLUSTER = re.compile("[aeiouyąęó]", re.I), re.compile("[^aeiouyąęó]{3}", re.I)


def spell(word: str, lang: str) -> str:
    names = LETTERS[lang].split()
    return " ".join(names[ord(c) - 97] if "a" <= c <= "z" else c for c in word.lower())


@cache
def readable(word: str, lang: str) -> bool:
    """A common word in `lang` by wordfreq; else a lowercase word with a vowel, or caps without
    consonant clusters (CVC at three letters)."""
    w = word.lower()
    if not VOWEL.search(w) or (len(w) < 3 and word_frequency(w, lang) < 1e-4):
        return False
    if word_frequency(w, lang) >= 2e-5 or word.islower():
        return True
    return not CLUSTER.search(w) and (len(w) > 3 or bool(CVC.fullmatch(w)))


def _ident(core: str, lang: str) -> str | None:
    """Split snake_case, kebab-case, camelCase and letter-digit joins; spell unreadable caps."""
    parts = [p for seg in SEPARATOR.split(core) for p in PART.findall(seg)]
    if "".join(parts) != SEPARATOR.sub("", core):
        return None
    out = []
    for p in parts:
        spelled = p.isupper() and ((len(p) > 1 and not readable(p, lang)) or len(parts) > 1)
        out.append(spell(p, lang) if spelled else p)
    return " ".join(out)


def _part(p: str, lang: str) -> str:
    if p.islower() and not readable(p, lang):
        return spell(p, lang)
    return _ident(p, lang) or p


def say_tokens(text: str, lang: str) -> str:
    """Rewrite each word-like token: identifiers split, acronyms spelled, dotted names voiced."""

    def token(m: re.Match[str]) -> str:
        edge = re.fullmatch(r"([(\[{\"'<]*)(.*?)([.,;:!?)\]}\"'>]*)", m[0])
        assert edge  # always matches
        lead, core, tail = edge.groups()
        if DOTTED.fullmatch(core):
            core = f" {DOT[lang]} ".join(_part(p, lang) for p in core.split("."))
        else:
            core = _ident(core, lang) or core
        after = m.string[m.end() :].lstrip()
        comma = "," * (
            after[:1].isdigit()
            and core != m[0]
            and (core.split() or [""])[-1] in LETTERS[lang].split()
        )
        return lead + core + comma + tail

    return re.sub(r"\S+", token, text)
