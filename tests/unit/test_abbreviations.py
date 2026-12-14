import pytest

from cc_dialog.speakable import prepare, split_sentences

PL = [
    # ranges
    ("4500–5000", "od czterech tysięcy pięciuset do pięciu tysięcy"),
    ("4500-5000", "od czterech tysięcy pięciuset do pięciu tysięcy"),
    ("4 500 – 5 000", "od czterech tysięcy pięciuset do pięciu tysięcy"),
    ("około 1,5–2,5", "od jeden przecinek pięć do dwa przecinek pięć"),
    ("2024-12-11", "jedenastego grudnia dwa tysiące dwudziestego czwartego roku"),
    ("Windows-11", "Windows-jedenaście"),
    # units
    ("4500 zł", "cztery tysiące pięćset złotych"),
    ("10 PLN", "dziesięć złotych"),
    ("50 gr", "pięćdziesiąt groszy"),
    ("370 USD", "trzysta siedemdziesiąt dolarów"),
    ("5 €", "pięć euro"),
    ("$5", "pięć dolarów"),
    ("16 GB", "szesnaście gigabajtów"),
    ("16GB", "szesnaście gigabajtów"),
    ("512 MB", "pięćset dwanaście megabajtów"),
    ("3 kB", "trzy kilobajty"),
    ("3,5 GHz", "trzy przecinek pięć gigaherca"),
    ("20 ms", "dwadzieścia milisekund"),
    ("5 s", "pięć sekund"),
    ("1,5 tys. zł", "jeden przecinek pięć tysięcy złotych"),
    ("2 mln zł", "dwa milionów złotych"),
    ("3 mld", "trzy miliardów"),
    # abbreviations
    ("ok. 370", "około trzysta siedemdziesiąt"),
    ("~370", "około trzysta siedemdziesiąt"),
    ("np. tak", "na przykład tak"),
    ("tj. tak", "to jest tak"),
    ("w 2024 r. tak", "w dwa tysiące dwudziestym czwartym roku tak"),
    # acronyms
    ("RTX 4080", "er te iks, cztery tysiące osiemdziesiąt"),
    ("GPU i CPU", "gie pe u i ce pe u"),
    ("USB, API, SSD, PC, AI", "u es be, a pe i, es es de, pe ce, a i"),
    ("8 GB RAM", "osiem gigabajtów RAM"),
    ("PIN i NATO", "PIN i NATO"),
    ("README i 5 GB", "README i pięć gigabajtów"),
]
EN = [
    ("4500–5000", "four thousand five hundred to five thousand"),
    ("$1,000–1,200", "one thousand to one thousand two hundred dollars"),
    ("2024-12-11", "December eleventh twenty twenty four"),
    ("Windows-11", "Windows-eleven"),
    ("10 PLN", "ten zlotys"),
    ("370 USD", "three hundred seventy dollars"),
    ("5 €", "five euros"),
    ("16 GB", "sixteen gigabytes"),
    ("3.5 GHz", "three point five gigahertz"),
    ("20 ms", "twenty milliseconds"),
    ("5 s", "five seconds"),
    ("2 million USD", "two million dollars"),
    ("~5", "about five"),
    ("e.g. this", "for example this"),
    ("i.e. this", "that is this"),
    ("approx. 5", "approximately five"),
    ("RTX 4080 and GPU", "ar tee ex, four thousand eighty and gee pee you"),
]


@pytest.mark.parametrize(("text", "expected"), PL, ids=[c[0] for c in PL])
def test_pl(text: str, expected: str) -> None:
    assert prepare(f"Mam {text} tu.", "pl") == f"Mam {expected} tu."


@pytest.mark.parametrize(("text", "expected"), EN, ids=[c[0] for c in EN])
def test_en(text: str, expected: str) -> None:
    assert prepare(f"I have {text} here.", "en") == f"I have {expected} here."


def test_sentence_final_abbreviation_keeps_its_period() -> None:
    assert prepare("Było to w 2024 r. Potem coś.", "pl") == (
        "Było to w dwa tysiące dwudziestym czwartym roku. Potem coś."
    )
    assert prepare("Kable, itd. Dalej.", "pl") == "Kable, i tak dalej. Dalej."


def test_ok_without_number_is_left_alone() -> None:
    assert prepare("Wszystko ok.", "pl") == "Wszystko ok."


def test_splitter_sees_no_abbreviation_periods() -> None:
    text = prepare(
        "Karta kosztuje ok. 1,5 tys. zł, czyli ok. 370 USD. Dobra cena, np. dla gier.", "pl"
    )
    assert split_sentences(text) == [
        "Karta kosztuje około jeden przecinek pięć tysięcy złotych, czyli około "
        "trzysta siedemdziesiąt dolarów.",
        "Dobra cena, na przykład dla gier.",
    ]


def test_other_language_untouched() -> None:
    assert prepare("Es kostet 4500–5000 zł, ok. 5 GB.", "de") == "Es kostet 4500–5000 zł, ok. 5 GB."
