import pytest

from cc_dialog.speakable import prepare

PL = [
    ("0", "zero"),
    ("1", "jeden"),
    ("2", "dwa"),
    ("5", "pięć"),
    ("11", "jedenaście"),
    ("12", "dwanaście"),
    ("19", "dziewiętnaście"),
    ("20", "dwadzieścia"),
    ("100", "sto"),
    ("101", "sto jeden"),
    ("212", "dwieście dwanaście"),
    ("1000", "tysiąc"),
    ("1001", "tysiąc jeden"),
    ("2000", "dwa tysiące"),
    ("4080", "cztery tysiące osiemdziesiąt"),
    ("5000", "pięć tysięcy"),
    ("12 345", "dwanaście tysięcy trzysta czterdzieści pięć"),
    ("21 000", "dwadzieścia jeden tysięcy"),
    ("22 000", "dwadzieścia dwa tysiące"),
    ("1 000 000", "milion"),
    ("2 000 000", "dwa miliony"),
    ("2 500 000", "dwa miliony pięćset tysięcy"),
    ("5 000 000", "pięć milionów"),
    ("1 000 000 000", "miliard"),
    (
        "999 999 999 999",
        "dziewięćset dziewięćdziesiąt dziewięć miliardów "
        "dziewięćset dziewięćdziesiąt dziewięć milionów dziewięćset dziewięćdziesiąt dziewięć "
        "tysięcy dziewięćset dziewięćdziesiąt dziewięć",
    ),
    ("2,5", "dwa przecinek pięć"),
    ("2.5", "dwa przecinek pięć"),
    ("3,14", "trzy przecinek jeden cztery"),
    ("2.1.340", "dwa kropka jeden kropka trzysta czterdzieści"),
    (
        "192.168.0.1",
        "sto dziewięćdziesiąt dwa kropka sto sześćdziesiąt osiem kropka zero kropka jeden",
    ),
    ("15%", "piętnaście procent"),
    ("2,5%", "dwa przecinek pięć procent"),
    ("-5", "minus pięć"),
    ("1234567890123", "jeden dwa trzy cztery pięć sześć siedem osiem dziewięć zero jeden dwa trzy"),
    ("007", "zero zero siedem"),
    ("RTX4080", "er te iks cztery tysiące osiemdziesiąt"),
    ("v2", "v dwa"),
    ("mp3", "mp trzy"),
    ("4080p", "cztery tysiące osiemdziesiąt p"),
]

EN = [
    ("0", "zero"),
    ("1", "one"),
    ("2", "two"),
    ("5", "five"),
    ("11", "eleven"),
    ("19", "nineteen"),
    ("20", "twenty"),
    ("21", "twenty one"),
    ("100", "one hundred"),
    ("101", "one hundred one"),
    ("212", "two hundred twelve"),
    ("1000", "one thousand"),
    ("1001", "one thousand one"),
    ("2000", "two thousand"),
    ("4080", "four thousand eighty"),
    ("5000", "five thousand"),
    ("12 345", "twelve thousand three hundred forty five"),
    ("4,080", "four thousand eighty"),
    ("4 080", "four thousand eighty"),
    ("1,000,000", "one million"),
    ("1 000 000", "one million"),
    ("2 500 000", "two million five hundred thousand"),
    ("3 000 000 000", "three billion"),
    ("2.5", "two point five"),
    ("4,080.5", "four thousand eighty point five"),
    ("2.1.340", "two point one point three hundred forty"),
    ("15%", "fifteen percent"),
    ("-5", "minus five"),
    ("1234567890123", "one two three four five six seven eight nine zero one two three"),
    ("RTX4080", "ar tee ex four thousand eighty"),
    ("v2", "v two"),
    ("mp3", "mp three"),
]


@pytest.mark.parametrize(("text", "expected"), PL, ids=[c[0] for c in PL])
def test_pl(text: str, expected: str) -> None:
    assert prepare(f"Mam {text} tu.", "pl") == f"Mam {expected} tu."


@pytest.mark.parametrize(("text", "expected"), EN, ids=[c[0] for c in EN])
def test_en(text: str, expected: str) -> None:
    assert prepare(f"I have {text} here.", "en") == f"I have {expected} here."


def test_other_language_keeps_digits() -> None:
    assert prepare("Es ist 4080.", "de") == "Es ist 4080."


def test_sentence_end_and_list_marker() -> None:
    assert prepare("1. Mam 12.", "pl") == "Mam dwanaście."
    assert prepare("W 2024, 5 razy", "pl") == "W dwa tysiące dwadzieścia cztery, pięć razy."
