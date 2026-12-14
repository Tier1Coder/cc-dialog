"""Turn Claude's reply text into text a TTS voice can read."""

import math
import re
from functools import cache
from itertools import pairwise

from wordfreq import word_frequency

from cc_dialog.abbreviations import expand
from cc_dialog.numbers import spell_numbers
from cc_dialog.spelling import readable

FENCE = re.compile(r"(```|~~~).*?(\1|\Z)", re.DOTALL)
LIST_ITEM = re.compile(r"^\s*(?:[-*+]|\d+[.)])\s+")
INLINE_CODE = re.compile(r"`([^`\n]+)`")
SHELL = re.compile(
    r"\$ |(?:sudo |npx? |uvx? |pnpm |yarn |pip |git |gh |cd |ls |cat |curl |docker |make |"
    r"python3? |pytest |ruff |cargo |claude |brew |apt |bash |echo |rm |mv |cp |mkdir |grep |node )"
)
LINK = re.compile(r"!?\[([^\]]*)\]\([^)]*\)")
HTML_TAG = re.compile(r"</?[A-Za-z][^>]*>|<!--.*?-->", re.DOTALL)
URL = re.compile(r"(?:https?://|www\.)\S*[^\s.,;:!?)\]]")
EMAIL = re.compile(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+")
EMOJI = re.compile("[\U0001f000-\U0001faff\u2600-\u27bf\u2b00-\u2bff\ufe0f\u200d\u20e3]")
RULE_LINE = re.compile(r"^[\s|:\-=*_]+$")
HEADING = re.compile(r"^\s*#{1,6}\s*")
QUOTE = re.compile(r"^\s*(?:>\s*)+")
EMPHASIS = re.compile(r"\*+|(?<!\w)_+|_+(?!\w)|~~|`")
TITLE = re.compile(r"(?<!\w)(?:dr|mgr|inż|prof|ul|mr|mrs)\.$", re.I)  # a name follows
NUMBERED = re.compile(r"(?<!\w)(?:godz|nr|no)\.$", re.I)  # a number follows
TOKEN = re.compile(r"\S+")
EDGE = re.compile(r"^[(\[{\"'<]*(.*?)([.,;:!?)\]}\"'>]*)$")
END_PUNCT = ".!?:;…"
MIN_SENTENCE = 20  # shorter fragments are joined to the next sentence
LANGS = ("pl", "en")
FLOOR = 1e-7  # frequency floor: unknown words are equally unlikely in both languages
SWITCH, SWITCH_AFTER_BREAK, OFF_DEFAULT = 4.0, 1.0, 0.5  # Viterbi costs in nats
BREAK = re.compile(r"[,.;:!?\u2013\u2014)]$")
COMMA_PAUSE, WORD_PAUSE = 0.12, 0.04  # seconds between runs of one sentence


def _inline_code(m: re.Match[str]) -> str:
    inner = m.group(1)
    if len(inner.split()) <= 3:
        return inner
    return "\ue003" if SHELL.match(inner) else "\ue004"  # spoken as "command" or "code"


def _readable_pair(core: str) -> bool:
    """A fraction (1/2) or two common words (and/or) are spoken; anything else with / is a path."""
    a, _, b = core.partition("/")
    if a.isdigit() and b.isdigit():
        return True
    return (
        a.isalpha()
        and b.isalpha()
        and all(any(readable(w, lang) for lang in LANGS) for w in (a, b))
    )


def _drop_paths(text: str) -> str:
    def token(m: re.Match[str]) -> str:
        lead = m.group(0)
        edge = EDGE.match(lead)
        assert edge  # always matches a non-space token
        core, tail = edge.groups()
        return tail if "/" in core and not _readable_pair(core) else lead

    return TOKEN.sub(token, text)


def split_sentences(text: str) -> list[str]:
    """Split at . ! ? … plus whitespace; join fragments under MIN_SENTENCE chars.

    A period followed by a lowercase letter ends no sentence (np. to, e.g. when, 12. grudnia),
    nor does the period of dr. or godz. before a name or number.
    """
    out, cur = [], ""
    parts: list[str] = []
    for part in re.split(r"(?<=[.!?…])\s+", text.strip()):
        last = parts[-1] if parts else ""
        glued = part[:1].islower() and last.endswith(".")
        if glued or TITLE.search(last) or (part[:1].isdigit() and NUMBERED.search(last)):
            parts[-1] += " " + part
        else:
            parts.append(part)
    for part in parts:
        cur = f"{cur} {part}" if cur else part
        if len(cur) >= MIN_SENTENCE:
            out.append(cur)
            cur = ""
    if cur:
        out[-1:] = [f"{out[-1]} {cur}"] if out else [cur]
    return out


@cache
def _emit(token: str) -> tuple[float, ...]:
    """Log frequency of the token's word in each language; numbers say nothing."""
    word = re.sub(r"[^\w'’]", "", token)
    if not re.search(r"[^\W\d_]", word):
        return (0.0,) * len(LANGS)
    # English writes the pronoun as capital "I"; a lowercase "i" is Polish ("and")
    return tuple(
        math.log(FLOOR if word == "i" and lang == "en" else max(word_frequency(word, lang), FLOOR))
        for lang in LANGS
    )


def warm_up() -> None:
    """Load the word-frequency lists now (about 0.2 s) instead of at the first reply."""
    _emit("warm")


def runs(sentence: str, default: str) -> list[tuple[str, str, float]]:
    """Split a sentence into (text, lang, pause after) runs, the likeliest language per word.

    A two-state Viterbi path over tokens: emission is word frequency per language, switching
    costs more inside a clause than after punctuation.
    """
    toks = list(TOKEN.finditer(sentence))
    if not toks:
        return []
    ks = range(len(LANGS))
    cost = [-_emit(toks[0].group())[k] + (OFF_DEFAULT if LANGS[k] != default else 0) for k in ks]
    back = []
    for prev, tok in pairwise(toks):
        sw = SWITCH_AFTER_BREAK if BREAK.search(prev.group()) else SWITCH
        best = [min(ks, key=lambda j: cost[j] + (0 if j == k else sw)) for k in ks]
        cost = [cost[best[k]] + (0 if best[k] == k else sw) - _emit(tok.group())[k] for k in ks]
        back.append(best)
    k = min(ks, key=lambda k: cost[k])
    path = [k]
    for best in reversed(back):
        k = best[k]
        path.append(k)
    path.reverse()
    out: list[tuple[str, str, float]] = []
    for tok, k in zip(toks, path, strict=True):
        if out and out[-1][1] == LANGS[k]:
            out[-1] = (f"{out[-1][0]} {tok.group()}", LANGS[k], 0.0)
        else:
            out.append((tok.group(), LANGS[k], 0.0))
    pauses = [COMMA_PAUSE if t[-1] in ",;:)–—" else WORD_PAUSE for t, _, _ in out]
    return [(t, lang, p) for (t, lang, _), p in zip(out, [*pauses[:-1], 0.0], strict=True)]


def segments(text: str, default: str) -> list[tuple[str, str, float]]:
    """Speakable (run, lang, pause after) triples; each run is prepared in its own language."""
    out = []
    for sentence in split_sentences(_clean(text)):
        out += [(speak(t, lang), lang, p) for t, lang, p in runs(sentence, default)]
    return out


def speak(text: str, lang: str) -> str:
    return spell_numbers(expand(text, lang), lang)


def prepare(text: str, lang: str) -> str:
    """Return plain speakable text for `lang`; code, links and paths are removed."""
    return speak(_clean(text), lang)


def _clean(text: str) -> str:
    text = EMOJI.sub("", FENCE.sub("\n", text))
    chunks: list[str] = []
    buffer: list[str] = []

    def flush() -> None:
        sentence = " ".join(" ".join(buffer).split())
        buffer.clear()
        if sentence := sentence.strip(" |"):
            chunks.append(sentence if sentence[-1] in END_PUNCT else sentence + ".")

    for line in text.splitlines():
        if line.startswith(("    ", "\t")) and not LIST_ITEM.match(line):
            continue
        line = INLINE_CODE.sub(_inline_code, line)
        line = LINK.sub(r"\1", HTML_TAG.sub(" ", line))
        line = EMAIL.sub("\ue001", URL.sub("\ue000", line))
        if line.strip() and RULE_LINE.match(line):
            flush()
            continue
        structured = bool(HEADING.match(line) and line.lstrip().startswith("#"))
        structured = structured or bool(LIST_ITEM.match(line) or QUOTE.match(line))
        structured = structured or "|" in line
        line = HEADING.sub("", line) if line.lstrip().startswith("#") else line
        line = QUOTE.sub("", LIST_ITEM.sub("", line)).replace("|", " ")
        line = _drop_paths(EMPHASIS.sub("", line))
        if structured or not line.strip():
            flush()
        buffer.append(line)
        if structured:
            flush()
    flush()
    return " ".join(chunks)
