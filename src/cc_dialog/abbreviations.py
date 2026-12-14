"""Expand ranges, units, abbreviations and acronyms into plain words (pl, en) before numbers."""

import re

from cc_dialog.numbers import (
    _DEC,
    _SEP,
    MONTHS,
    date_words,
    fraction_words,
    gendered,
    genitive,
    noun_form,
    ordinal,
    time_words,
)
from cc_dialog.spelling import readable, say_tokens, spell

_DASH = "[-–—−]"
# Polish: singular, nominative plural (2-4), genitive plural, genitive singular (decimals)
_UNITS = {
    "pl": {
        "zł|PLN": "złoty złote złotych złotego", "gr": "grosz grosze groszy grosza",
        r"USD|\$": "dolar dolary dolarów dolara", r"EUR|€": "euro euro euro euro n",
        "GB": "gigabajt gigabajty gigabajtów gigabajta",
        "MB": "megabajt megabajty megabajtów megabajta",
        "TB": "terabajt terabajty terabajtów terabajta",
        "[kK]B": "kilobajt kilobajty kilobajtów kilobajta",
        "GHz": "gigaherc gigaherce gigaherców gigaherca",
        "MHz": "megaherc megaherce megaherców megaherca",
        "kHz": "kiloherc kiloherce kiloherców kiloherca", "Hz": "herc herce herców herca",
        "ms": "milisekunda milisekundy milisekund milisekundy f",
        "s": "sekunda sekundy sekund sekundy f", r"£": "funt funty funtów funta",
        "km": "kilometr kilometry kilometrów kilometra",
        "kg": "kilogram kilogramy kilogramów kilograma",
        "cm": "centymetr centymetry centymetrów centymetra",
        "mm": "milimetr milimetry milimetrów milimetra", "px": "piksel piksele pikseli piksela",
        "godz\\.?": "godzina godziny godzin godziny f",
        "min": "minuta minuty minut minuty f",
    },
    "en": {
        "zł|PLN": "zlotys", r"USD|\$": "dollars", r"EUR|€": "euros",
        "GB": "gigabytes", "MB": "megabytes", "TB": "terabytes", "[kK]B": "kilobytes",
        "GHz": "gigahertz", "MHz": "megahertz", "ms": "milliseconds", "s": "seconds",
        r"£": "pounds", "km": "kilometers", "kg": "kilograms", "cm": "centimeters",
        "mm": "millimeters", "kHz": "kilohertz", "Hz": "hertz", "px": "pixels",
        "min": "minutes",
    },
}  # fmt: skip
_SCALES = {"pl": "tysięcy|milionów|miliardów", "en": "thousand|million|billion"}
# (pattern, words, keeps its period when a sentence ends there)
_ABBREVIATIONS = {
    "pl": [
        (r"(?<!\w)ok\.(?=\s*[\d~$€])", "około", False),
        (r"(?<=\d)\s*tys\.", " tysięcy", True),
        (r"(?<!\w)tys\.(?=\s+[a-ząćęłńóśźż])", "tysiąc", False),
        (r"(?<=\d)\s*mln\b\.?", " milionów", True),
        (r"(?<=\d)\s*mld\b\.?", " miliardów", True),
        (r"(?<=\d)\s*r\.", " roku", True),
        (r"(?<=\b[IVX])\s*w\.", " wieku", True),
        (r"(?<!\w)np\.", "na przykład", False),
        (r"(?<!\w)itd\.", "i tak dalej", True),
        (r"(?<!\w)itp\.", "i tym podobne", True),
        (r"(?<!\w)tj\.", "to jest", False),
        (r"(?<!\w)tzn\.", "to znaczy", False),
        (r"(?<!\w)m\.in\.", "między innymi", False),
        (r"(?<!\w)j\.w\.", "jak wyżej", True),
        (r"(?<!\w)ww\.", "wyżej wymienione", False),
        (r"(?<!\w)wg\b\.?", "według", False),
        (r"(?<!\w)godz\.(?=\s*\d)", "godzina", False),
        (r"(?<!\w)nr\.?(?=\s*\d)", "numer", False),
        (r"(?<!\w)ul\.(?=\s+[A-ZĄĆĘŁŃÓŚŹŻ])", "ulica", False),
        (r"(?<!\w)dr\.?(?=\s+[A-ZĄĆĘŁŃÓŚŹŻ])", "doktor", False),
        (r"(?<!\w)mgr\.?(?=\s+[A-ZĄĆĘŁŃÓŚŹŻ])", "magister", False),
        (r"(?<!\w)inż\.(?=\s+[A-ZĄĆĘŁŃÓŚŹŻ])", "inżynier", False),
        (r"(?<!\w)prof\.(?=\s+[A-ZĄĆĘŁŃÓŚŹŻ])", "profesor", False),
        (r"~\s*(?=\d)", "około ", False),
    ],
    "en": [
        (r"(?<!\w)e\.g\.", "for example", False),
        (r"(?<!\w)i\.e\.", "that is", False),
        (r"(?<!\w)approx\.", "approximately", False),
        (r"(?<!\w)etc\.", "et cetera", True),
        (r"(?<!\w)vs\.?(?=\s)", "versus", False),
        (r"(?<!\w)dr\.(?=\s+[A-Z])", "doctor", False),
        (r"(?<!\w)mr\.(?=\s+[A-Z])", "mister", False),
        (r"(?<!\w)mrs\.(?=\s+[A-Z])", "missus", False),
        (r"(?<!\w)no\.(?=\s*\d)", "number", False),
        (r"~\s*(?=\d)", "about ", False),
    ],
}
_SENTENCE_START = re.compile(r"\s*$|\s+[A-ZĄĆĘŁŃÓŚŹŻ]")


def _num(lang: str) -> str:
    return rf"(?:\d{{1,3}}(?:{_SEP[lang]}\d{{3}})+(?!\d)|\d+)(?:{_DEC[lang]}\d+)?"


def _abbreviate(text: str, lang: str) -> str:
    for pattern, words, ends in _ABBREVIATIONS[lang]:

        def sub(m: re.Match[str], words=words, ends=ends) -> str:
            out = words.capitalize() if m[0][:1].isupper() else words
            if ends and m[0].endswith(".") and _SENTENCE_START.match(m.string, m.end()):
                out += "."
            return out

        text = re.sub(pattern, sub, text, flags=re.IGNORECASE)
    return text


_SYMBOLS = {
    "pl": {
        "&": "i", "+": "plus", "==": "równa się", "=": "równa się", "!=": "różne od",
        "<=": "mniejsze lub równe", ">=": "większe lub równe", "<": "mniejsze niż",
        ">": "większe niż", "->": "strzałka", "=>": "strzałka", "→": "strzałka", "@": "małpa",
        "×": "razy", "±": "plus minus", "≈": "około", "≠": "różne od", "≤": "mniejsze lub równe",
        "≥": "większe lub równe", "%": "procent", "/": "ukośnik", "~": "", "\ue000": "link",
        "\ue001": "adres e-mail", "\ue003": "to polecenie", "\ue004": "kod",
    },
    "en": {
        "&": "and", "+": "plus", "==": "equals", "=": "equals", "!=": "is not equal to",
        "<=": "is at most", ">=": "is at least", "<": "is less than", ">": "is greater than",
        "->": "arrow", "=>": "arrow", "→": "arrow", "@": "at", "×": "times", "±": "plus or minus",
        "≈": "about", "≠": "is not equal to", "≤": "is at most", "≥": "is at least",
        "%": "percent", "/": "slash", "~": "", "\ue000": "link", "\ue001": "email address",
        "\ue003": "this command", "\ue004": "code",
    },
}  # fmt: skip
_DEGREES = {
    "pl": ("stopień stopnie stopni stopnia", "Celsjusza", "Fahrenheita", "kelwina"),
    "en": ("degrees", "Celsius", "Fahrenheit", "Kelvin"),
}
_SENTENCE_START = re.compile(r"\s*$|\s+[A-ZĄĆĘŁŃÓŚŹŻ]")
_LOWER_NEXT = r"(?=\s+[a-ząćęłńóśźż\d])"


def _num(lang: str) -> str:
    return rf"(?:\d{{1,3}}(?:{_SEP[lang]}\d{{3}})+(?!\d)|\d+)(?:{_DEC[lang]}\d+)?"


def _abbreviate(text: str, lang: str) -> str:
    for pattern, words, ends in _ABBREVIATIONS[lang]:

        def sub(m: re.Match[str], words=words, ends=ends) -> str:
            out = words.capitalize() if m[0][:1].isupper() else words
            if ends and m[0].endswith(".") and _SENTENCE_START.match(m.string, m.end()):
                out += "."
            return out

        text = re.sub(pattern, sub, text, flags=re.IGNORECASE)
    return text


def _unknown_abbreviations(text: str, lang: str) -> str:
    """Dotted abbreviations the table lacks: read as a word if it is one, else letter by letter."""

    def sub(m: re.Match[str]) -> str:
        letters = m[1].replace(".", "")
        out = letters if readable(letters, lang) else spell(letters, lang)
        return out + (
            "." if _SENTENCE_START.match(m.string, m.end()) and m[0].endswith(".") else ""
        )

    text = re.sub(r"(?<![\w.])((?:[^\W\d_]{1,3}\.){2,})", sub, text)
    # a short lowercase word without a vowel before a period and a lowercase word: tzn. dr. wg.
    return re.sub(
        rf"(?<![\w.])([a-ząćęłńóśźż]{{2,4}})\.{_LOWER_NEXT}",
        lambda m: m[0] if readable(m[1], lang) else spell(m[1], lang),
        text,
    )


def _noun(forms: str, num: str | None, lang: str) -> str:
    words = forms.split()
    return words[noun_form(num)] if lang == "pl" else words[0]


def _agree(m: re.Match[str], words: str) -> str:
    """The number as digits, or as words when the noun's gender changes them."""
    n, forms = m["n"].strip("\ue002"), words.split()
    if len(forms) < 5 or m.string[m.start() - 1 : m.start()] == "-":
        return n
    return gendered(n, forms[4]) or n


def _count(n: str) -> str | None:
    """The number a noun agrees with; scale words and the range marker take the genitive plural."""
    return n if n[:1].isdigit() else None


def _symbols(text: str, lang: str) -> str:
    table = _SYMBOLS[lang]
    text = re.sub(r"#(?=\d)", " number " if lang == "en" else " numer ", text)
    text = re.sub(r"#(?=\w)", "", text).replace("#", " hash " if lang == "en" else " hasz ")
    text = re.sub(r"(?<=[^\W\d_])/(?=[^\W\d_])", ", ", text)  # input/output: a pause
    pattern = "|".join(re.escape(k) for k in sorted(table, key=len, reverse=True))
    return re.sub(pattern, lambda m: f" {table[m[0]]} ", text)


def expand(text: str, lang: str) -> str:
    """Rewrite dates, times, ranges, units, symbols, abbreviations and identifiers as words."""
    if lang not in _UNITS:
        return text
    num = _num(lang)
    valid = lambda d, m: 1 <= int(m) <= 12 and 1 <= int(d) <= 31  # noqa: E731
    text = re.sub(
        r"(?<![\d.-])(\d{4})-(\d\d)-(\d\d)(?![\d-])",
        lambda m: date_words(int(m[3]), int(m[2]), int(m[1]), lang) if valid(m[3], m[2]) else m[0],
        text,
    )
    text = re.sub(
        r"(?<![\d.])(\d{1,2})\.(\d{1,2})\.(\d{4})(?![\d.]\d)",
        lambda m: date_words(int(m[1]), int(m[2]), int(m[3]), lang) if valid(m[1], m[2]) else m[0],
        text,
    )
    text = re.sub(
        r"(?P<at>(?<!\w)o\s+)?(?<![\d:.])([01]?\d|2[0-3]):([0-5]\d)(?![\d:])",
        lambda m: (m["at"] or "") + time_words(int(m[2]), int(m[3]), lang, bool(m["at"])),
        text,
    )
    text = re.sub(
        r"(?P<w>(?<!\w)(?i:wersj\w+|versions?)\s+)?(?<!\w)[vV](?=\d+(?:\.\d+)+)",
        lambda m: m["w"] or ("wersja " if lang == "pl" else "version "),
        text,
    )
    if lang == "pl":
        text = re.sub(
            r"(?P<w>(?<!\w)[wW]e?\s+)?(?<![\d.,])(?P<y>[12]\d{3})\s*(?P<r>r\.|roku)",
            lambda m: (
                (m["w"] or "")
                + ordinal(int(m["y"]), lang, "mloc" if m["w"] else "gen")
                + " roku"
                + ("." if m["r"] == "r." and _SENTENCE_START.match(m.string, m.end()) else "")
            ),
            text,
        )
    text = re.sub(
        r"(?<![\w.])(?:\+\d{1,3}(?:[ -]\d{2,4}){2,4}|\d{2,4}(?:-\d{2,4}){2,3})(?![\w-])",
        lambda m: (
            ("plus " if m[0][0] == "+" else "")
            + ", ".join(" ".join(g) for g in re.findall(r"\d+", m[0]))
        ),
        text,
    )

    def span(m: re.Match[str]) -> str:
        a, b = (genitive(m[k]) if lang == "pl" else None for k in "ab")
        if lang == "pl" and a and b:  # genitive cardinals; \ue002 makes the unit a genitive plural
            out = f"od {a} do {b}\ue002"
        else:
            out = ("od {} do {}" if lang == "pl" else "{} to {}").format(m["a"], m["b"])
        return out + (f" {m['c']}" if m["c"] else "")

    about = r"(?i:około\s+|ok\.\s*|~\s*)?" if lang == "pl" else ""  # "od" already says it
    text = re.sub(
        rf"{about}(?P<c>[$€£])?(?<![\w-])(?P<a>{num})\s*{_DASH}\s*[$€£]?(?P<b>{num})(?!\d|-\d)",
        span,
        text,
    )
    text = re.sub(
        r"(?<![\d/.,])(\d{1,3})/(\d{1,3})(?![\d/])",
        lambda m: fraction_words(int(m[1]), int(m[2]), lang) if int(m[2]) > 1 else m[0],
        text,
    )
    if lang == "pl":
        text = re.sub(
            r"(?<![\d.,])(\d{1,2})\.(?=\s+([a-ząćęłńóśźż]+))",
            lambda m: ordinal(int(m[1]), lang, "gen" if m[2] in MONTHS["pl"] else "nom"),
            text,
        )
    else:
        text = re.sub(
            r"\b(\d{1,3})(?:st|nd|rd|th)\b", lambda m: ordinal(int(m[1]), lang), text, flags=re.I
        )
    text = _abbreviate(text, lang)
    text = _unknown_abbreviations(text, lang)
    text = re.sub(rf"([$€£])\s*({num})", r"\2 \1", text)
    after = rf"(?P<n>(?<![\d.,]){num}|{_SCALES[lang]}|\ue002)"
    for unit, words in _UNITS[lang].items():
        text = re.sub(
            rf"{after}\s*(?:{unit})(?![^\W\d_])",
            lambda m, words=words: f"{_agree(m, words)} {_noun(words, _count(m['n']), lang)}",
            text,
        )
    deg = _DEGREES[lang]
    text = re.sub(
        rf"(?P<n>(?<![\d.,]){num}|\ue002)?\s*°\s*([CFK])?(?![^\W\d_])",
        lambda m: (
            f"{(m['n'] or '').strip(chr(0xE002))} {_noun(deg[0], _count(m['n']), lang)}"
            + (f" {deg['CFK'.index(m[2]) + 1]}" if m[2] else "")
        ),
        text,
    )
    text = text.replace("\ue002", "")
    return re.sub(r" ([.,;:!?])", r"\1", " ".join(say_tokens(_symbols(text, lang), lang).split()))
