"""Spell out numbers as words (pl, en) so a TTS voice reads them clearly."""

import re


def _w(s: str) -> list[str]:
    return s.split()


_PL_ONES = _w(
    "zero jeden dwa trzy cztery pięć sześć siedem osiem dziewięć dziesięć jedenaście dwanaście "
    "trzynaście czternaście piętnaście szesnaście siedemnaście osiemnaście dziewiętnaście"
)
_PL_TENS = _w(
    "dwadzieścia trzydzieści czterdzieści pięćdziesiąt sześćdziesiąt siedemdziesiąt "
    "osiemdziesiąt dziewięćdziesiąt"
)
_PL_HUNDREDS = _w("sto dwieście trzysta czterysta pięćset sześćset siedemset osiemset dziewięćset")
_PL_SCALES = (
    ("tysiąc", "tysiące", "tysięcy"),
    ("milion", "miliony", "milionów"),
    ("miliard", "miliardy", "miliardów"),
)
_PL_ONES_GEN = _w(
    "zera jednego dwóch trzech czterech pięciu sześciu siedmiu ośmiu dziewięciu dziesięciu "
    "jedenastu dwunastu trzynastu czternastu piętnastu szesnastu siedemnastu osiemnastu "
    "dziewiętnastu"
)
_PL_TENS_GEN = _w(
    "dwudziestu trzydziestu czterdziestu pięćdziesięciu sześćdziesięciu siedemdziesięciu "
    "osiemdziesięciu dziewięćdziesięciu"
)
_PL_HUNDREDS_GEN = _w(
    "stu dwustu trzystu czterystu pięciuset sześciuset siedmiuset ośmiuset dziewięciuset"
)
_PL_SCALES_GEN = (("tysiąca", "tysięcy"), ("miliona", "milionów"), ("miliarda", "miliardów"))
_EN_ONES = _w(
    "zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen "
    "fifteen sixteen seventeen eighteen nineteen"
)
_EN_TENS = _w("twenty thirty forty fifty sixty seventy eighty ninety")
_EN_SCALES = ("thousand", "million", "billion")
_WORDS = {
    "pl": ("przecinek", "kropka", "procent", "minus"),
    "en": ("point", "point", "percent", "minus"),
}

_SEP = {"pl": r"[ \u00a0]", "en": r"[ \u00a0,]"}
_DEC = {"pl": "[.,]", "en": "[.]"}
_LETTER_DIGIT = re.compile(r"(?<=[^\W\d_])(?=\d)|(?<=\d)(?=[^\W\d_])")


def _pl_plural(n: int) -> int:
    if n == 1:
        return 0
    return 1 if 2 <= n % 10 <= 4 and not 12 <= n % 100 <= 14 else 2


def noun_form(num: str | None) -> int:
    """Polish noun form after a number: 0 singular, 1 nominative plural, 2 genitive plural,
    3 genitive singular (decimals); no number means genitive plural."""
    if num is None:
        return 2
    if re.search(r"[.,]\d", num):
        return 3
    return _pl_plural(int(re.sub(r"\D", "", num)))


_GENDER = {"f": ("jedna", "dwie", "półtorej"), "n": ("jedno", "dwa", "półtora")}


def gendered(num: str, gender: str) -> str | None:
    """Polish cardinal of a number before a feminine ("f") or neuter ("n") noun; None if it
    reads the same as the masculine one."""
    m = re.fullmatch(r"(\d{1,3}(?:[ \u00a0]\d{3})+|\d+)(?:[.,](\d+))?", num)
    if not m:
        return None
    n, frac = int(re.sub(r"\D", "", m[1])), m[2]
    one, two, half = _GENDER[gender]
    if n == 1 and frac == "5":
        return half
    whole = _cardinal(str(n), "pl")
    if n == 1 and not frac:
        return one
    if n % 10 == 2 and _pl_plural(n) == 1 and two != "dwa" and not frac:
        return spell_numbers(num, "pl").replace(whole, f"{whole.removesuffix('dwa')}{two}", 1)
    return None


def genitive(num: str) -> str | None:
    """Polish genitive cardinal of a whole number written in digits; None for decimals."""
    digits = (
        re.sub(r"[ \u00a0,]", "", num) if re.fullmatch(r"\d{1,3}(?:[ \u00a0]\d{3})+", num) else num
    )
    return _cardinal(digits, "pl", gen=True) if re.fullmatch(r"[1-9]\d{0,11}", digits) else None


def _below_1000(n: int, lang: str, gen: bool = False) -> list[str]:
    h, r = divmod(n, 100)
    pl = lang == "pl"
    hundreds, tens, ones = (
        (_PL_HUNDREDS_GEN, _PL_TENS_GEN, _PL_ONES_GEN)
        if gen
        else (_PL_HUNDREDS, _PL_TENS, _PL_ONES)
    )
    out: list[str] = [(hundreds[h - 1] if pl else f"{_EN_ONES[h]} hundred")] if h else []
    if r >= 20:
        out.append((tens if pl else _EN_TENS)[r // 10 - 2])
        r %= 10
        if r:
            out.append("jeden" if gen and r == 1 else (ones if pl else _EN_ONES)[r])
    elif r or not h:
        out.append("jeden" if gen and r == 1 and h else (ones if pl else _EN_ONES)[r])
    return out


def _cardinal(digits: str, lang: str, by_digit: bool = False, gen: bool = False) -> str:
    """Cardinal words for up to 12 digits (Polish genitive with `gen`); longer or zero-led strings
    are read digit by digit."""
    ones = _PL_ONES if lang == "pl" else _EN_ONES
    if by_digit or len(digits) > 12 or (len(digits) > 1 and digits[0] == "0"):
        return " ".join(ones[int(d)] for d in digits)
    n = int(digits)
    if n == 0:
        return _PL_ONES_GEN[0] if gen else ones[0]
    groups = []
    while n:
        n, g = divmod(n, 1000)
        groups.append(g)
    out: list[str] = []
    for i in reversed(range(len(groups))):
        g = groups[i]
        if not g:
            continue
        if i and gen:
            out += _below_1000(g, lang, True) * (g != 1)
            out.append(_PL_SCALES_GEN[i - 1][g != 1])
        elif i and lang == "pl":
            if g != 1:
                out += _below_1000(g, lang)
            out.append(_PL_SCALES[i - 1][_pl_plural(g)])
        else:
            out += _below_1000(g, lang, gen)
            if i:
                out.append(_EN_SCALES[i - 1])
    return " ".join(out)


def spell_numbers(text: str, lang: str) -> str:
    """Replace numbers in `text` with words; other languages are returned unchanged."""
    if lang not in _WORDS:
        return text
    point, vsep, percent, minus = _WORDS[lang]
    pattern = re.compile(
        rf"(?P<neg>(?<!\w)-)?(?<!\d)(?:(?P<ver>\d+(?:\.\d+){{2,}})"
        rf"|(?P<int>\d{{1,3}}(?:{_SEP[lang]}\d{{3}})+(?!\d)|\d+)(?:{_DEC[lang]}(?P<frac>\d+))?)(?P<pct>%)?"
    )

    def convert(m: re.Match[str]) -> str:
        if m["ver"]:
            words = f" {vsep} ".join(_cardinal(p, lang) for p in m["ver"].split("."))
        else:
            digits = re.sub(r"\D", "", m["int"])
            words = _cardinal(digits, lang, by_digit=len(digits) == len(m["int"]) >= 9)
            if m["frac"]:
                words += f" {point} " + _cardinal("0" + m["frac"], lang).split(" ", 1)[1]
        words = f"{minus} {words}" if m["neg"] else words
        return f"{words} {percent}" if m["pct"] else words

    return pattern.sub(convert, _LETTER_DIGIT.sub(" ", text))


_PL_ORD_ONES = _w(
    "zerowy pierwszy drugi trzeci czwarty piąty szósty siódmy ósmy dziewiąty dziesiąty "
    "jedenasty dwunasty trzynasty czternasty piętnasty szesnasty siedemnasty osiemnasty "
    "dziewiętnasty"
)
_PL_ORD_TENS = _w(
    "dwudziesty trzydziesty czterdziesty pięćdziesiąty sześćdziesiąty siedemdziesiąty "
    "osiemdziesiąty dziewięćdziesiąty"
)
_EN_ORD_ONES = _w(
    "zeroth first second third fourth fifth sixth seventh eighth ninth tenth eleventh twelfth "
    "thirteenth fourteenth fifteenth sixteenth seventeenth eighteenth nineteenth"
)
_EN_ORD_TENS = _w("twentieth thirtieth fortieth fiftieth sixtieth seventieth eightieth ninetieth")
_FORM = ("nom", "gen", "fem", "pl", "gpl", "loc", "mloc")
MONTHS = {
    "pl": _w(
        "stycznia lutego marca kwietnia maja czerwca lipca sierpnia września października "
        "listopada grudnia"
    ),
    "en": _w(
        "January February March April May June July August September October November December"
    ),
}


def _pl_form(o: str, i: int) -> str:
    """Genitive, feminine, plural, genitive plural, feminine locative or masculine locative of a
    Polish ordinal in -y or -i."""
    if o[-1] == "y":
        return o[:-1] + ("", "ego", "a", "e", "ych", "ej", "ym")[i]
    soft = o[:-1] if o.endswith(("gi", "ki")) else o
    return (o, o + "ego", soft + "a", o + "e", o[:-1] + "ich", o + "ej", o + "m")[i]


def _inflect(word: str, form: str) -> str:
    return word if form == "nom" else _pl_form(word, _FORM.index(form))


def ordinal(n: int, lang: str, form: str = "nom") -> str:
    """Ordinal words for n; Polish words take a `form` (nom gen fem pl gpl loc mloc)."""
    pl = lang == "pl"
    if n % 100 == 0:
        return _cardinal(str(n), lang)
    head = _cardinal(str(n - n % 100), lang) + " " if n >= 100 else ""
    r = n % 100
    if r < 20:
        last = (_PL_ORD_ONES if pl else _EN_ORD_ONES)[r]
    elif r % 10 == 0:
        last = (_PL_ORD_TENS if pl else _EN_ORD_TENS)[r // 10 - 2]
    elif pl:
        head += _inflect(_PL_ORD_TENS[r // 10 - 2], form) + " "
        last = _PL_ORD_ONES[r % 10]
    else:
        head += _EN_TENS[r // 10 - 2] + " "
        last = _EN_ORD_ONES[r % 10]
    return head + (_inflect(last, form) if pl else last)


def _year(y: int, lang: str) -> str:
    if lang == "pl":
        return ordinal(y, lang, "gen") + " roku"
    hi, lo = divmod(y, 100)
    if y < 1100 or 2000 <= y < 2010 or lo == 0:
        return _cardinal(str(y), lang)
    return f"{_cardinal(str(hi), lang)} {'oh ' if lo < 10 else ''}{_cardinal(str(lo), lang)}"


def date_words(day: int, month: int, year: int, lang: str) -> str:
    if lang == "pl":
        return f"{ordinal(day, lang, 'gen')} {MONTHS[lang][month - 1]} {_year(year, lang)}"
    return f"{MONTHS[lang][month - 1]} {ordinal(day, lang)} {_year(year, lang)}"


def time_words(hour: int, minute: int, lang: str, at: bool = False) -> str:
    c = lambda n: _cardinal(str(n), lang)  # noqa: E731
    if lang == "pl":
        return ordinal(hour, lang, "loc" if at else "fem") + (
            f" {'zero ' * (minute < 10)}{c(minute)}" if minute else ""
        )
    return f"{c(hour)} " + ("o'clock" if not minute else f"{'oh ' * (minute < 10)}{c(minute)}")


def fraction_words(num: int, den: int, lang: str) -> str:
    n = _cardinal(str(num), lang)
    if lang == "pl":
        n = {1: "jedna", 2: "dwie"}.get(num, n)
        return f"{n} {ordinal(den, lang, ('fem', 'pl', 'gpl')[_pl_plural(num)])}"
    if den == 2:
        return f"{n} {'half' if num == 1 else 'halves'}"
    return f"{n} {'quarter' if den == 4 else ordinal(den, lang)}" + ("s" * (num > 1))
