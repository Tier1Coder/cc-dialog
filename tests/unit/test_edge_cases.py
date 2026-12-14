# ruff: noqa: E501
"""Edge-case corpus: reply text -> exactly what each voice run is given (text, language)."""

import pytest

from cc_dialog.speakable import segments, split_sentences

CASES = [
    # (name, text, default language, [(spoken text, run language), ...])
    (
        "pl node version",
        "Zainstaluj Node.js w wersji 24.",
        "pl",
        [("Zainstaluj Node kropka jot es w wersji dwadzieścia cztery.", "pl")],
    ),
    (
        "en api 404",
        "The API returns a 404, e.g. when the token expired.",
        "en",
        [("The ay pee eye returns a four hundred four, for example when the token expired.", "en")],
    ),
    (
        "pl ram gpu",
        "Masz 2 GB RAM, tj. za mało na RTX 4080.",
        "pl",
        [
            (
                "Masz dwa gigabajty RAM, to jest za mało na er te iks, cztery tysiące osiemdziesiąt.",
                "pl",
            )
        ],
    ),
    (
        "pl meeting",
        "Spotkanie 12.12.2026 o 14:30.",
        "pl",
        [
            (
                "Spotkanie dwunastego grudnia dwa tysiące dwudziestego szóstego roku o czternastej trzydzieści.",
                "pl",
            )
        ],
    ),
    (
        "pl readme",
        "Użyj `uv run` i sprawdź README.md.",
        "pl",
        [("Użyj uv run i sprawdź README kropka em de.", "pl")],
    ),
    (
        "en price",
        "It costs $1,299.99 or about 5 200 zł.",
        "en",
        [
            (
                "It costs one thousand two hundred ninety nine point nine nine dollars or about",
                "en",
            ),
            ("pięć tysięcy dwieście złotych.", "pl"),
        ],
    ),
    (
        "pl typescript",
        "TypeScript i JavaScript to nie to samo 🙂",
        "pl",
        [("Type Script i Java Script to nie to samo.", "pl")],
    ),
    (
        "en iso date",
        "The release is on 2026-12-12.",
        "en",
        [("The release is on December twelfth twenty twenty six.", "en")],
    ),
    (
        "en dmy date",
        "Released on 3.1.2005 and 31.12.1999.",
        "en",
        [
            (
                "Released on January third two thousand five and December thirty first nineteen ninety nine.",
                "en",
            )
        ],
    ),
    (
        "pl date month",
        "Przyjdź 3. maja o 9:05.",
        "pl",
        [("Przyjdź trzeciego maja o dziewiątej zero pięć.", "pl")],
    ),
    ("en time o'clock", "Come at 9:00 sharp.", "en", [("Come at nine o'clock sharp.", "en")]),
    (
        "pl ordinal",
        "To jest 1. wersja i 22. poprawka.",
        "pl",
        [("To jest pierwszy wersja i dwudziesty drugi poprawka.", "pl")],
    ),
    (
        "en ordinal",
        "The 1st, 2nd, 3rd and 21st items.",
        "en",
        [("The first, second, third and twenty first items.", "en")],
    ),
    (
        "pl fraction",
        "Zostało 1/2 i 3/4 oraz 2/3.",
        "pl",
        [("Zostało jedna druga i trzy czwarte oraz dwie trzecie.", "pl")],
    ),
    (
        "en fraction",
        "Add 1/2 cup and 3/4 teaspoon.",
        "en",
        [("Add one half cup and three quarters teaspoon.", "en")],
    ),
    (
        "pl range",
        "Potrzeba 2–3 godzin i 10-20 minut.",
        "pl",
        [("Potrzeba od dwóch do trzech godzin i od dziesięciu do dwudziestu minut.", "pl")],
    ),
    (
        "en range",
        "It takes 2–3 hours or 10-20 minutes.",
        "en",
        [("It takes two to three hours or ten to twenty minutes.", "en")],
    ),
    (
        "pl percent",
        "Wzrost o 15% i 2,5% rocznie.",
        "pl",
        [("Wzrost o piętnaście procent i dwa przecinek pięć procent rocznie.", "pl")],
    ),
    (
        "en percent",
        "Up by 15% and 2.5% a year.",
        "en",
        [("Up by fifteen percent and two point five percent a year.", "en")],
    ),
    (
        "pl temperature",
        "Na zewnątrz jest -5°C, w środku 21 °C.",
        "pl",
        [
            (
                "Na zewnątrz jest minus pięć stopni Celsjusza, w środku dwadzieścia jeden stopni Celsjusza.",
                "pl",
            )
        ],
    ),
    (
        "en temperature",
        "It is 72°F outside.",
        "en",
        [("It is seventy two degrees Fahrenheit outside.", "en")],
    ),
    (
        "pl currency after",
        "Kosztuje 5 zł, 5 PLN albo 10 €.",
        "pl",
        [("Kosztuje pięć złotych, pięć złotych albo dziesięć euro.", "pl")],
    ),
    (
        "en currency before",
        "That is $5, €10 or £7.",
        "en",
        [("That is five dollars, ten euros or seven pounds.", "en")],
    ),
    (
        "pl big numbers",
        "Mamy 4 500 plików i 1 250 000 linii.",
        "pl",
        [
            (
                "Mamy cztery tysiące pięćset plików i milion dwieście pięćdziesiąt tysięcy linii.",
                "pl",
            )
        ],
    ),
    (
        "en big numbers",
        "We have 4,500 files and 1 250 000 lines.",
        "en",
        [
            (
                "We have four thousand five hundred files and one million two hundred fifty thousand lines.",
                "en",
            )
        ],
    ),
    ("pl decimal", "Wynik to 2,5 sekundy.", "pl", [("Wynik to dwa przecinek pięć sekundy.", "pl")]),
    (
        "en decimal",
        "The result is 2.5 seconds.",
        "en",
        [("The result is two point five seconds.", "en")],
    ),
    (
        "pl negative",
        "Temperatura spadła do -12.",
        "pl",
        [("Temperatura spadła do minus dwanaście.", "pl")],
    ),
    (
        "en negative",
        "The delta is -3.5 today.",
        "en",
        [("The delta is minus three point five today.", "en")],
    ),
    (
        "pl phone",
        "Zadzwoń pod +48 123 456 789.",
        "pl",
        [
            (
                "Zadzwoń pod plus cztery osiem, jeden dwa trzy, cztery pięć sześć, siedem osiem dziewięć.",
                "pl",
            )
        ],
    ),
    (
        "en phone",
        "Call 555-123-4567 now.",
        "en",
        [("Call five five five, one two three, four five six seven now.", "en")],
    ),
    (
        "pl long digits",
        "Numer zamówienia to 1234567890.",
        "pl",
        [
            (
                "Numer zamówienia to jeden dwa trzy cztery pięć sześć siedem osiem dziewięć zero.",
                "pl",
            )
        ],
    ),
    (
        "pl version",
        "Mam wersję v2.1.3 oraz 2.1.340.",
        "pl",
        [
            (
                "Mam wersję dwa kropka jeden kropka trzy oraz dwa kropka jeden kropka trzysta czterdzieści.",
                "pl",
            )
        ],
    ),
    (
        "en version",
        "Upgrade from v1.0.2 to 2.1.340 today.",
        "en",
        [
            (
                "Upgrade from version one point zero point two to two point one point three hundred forty today.",
                "en",
            )
        ],
    ),
    (
        "pl acronyms",
        "GPU, CPU i API są potrzebne.",
        "pl",
        [("gie pe u, ce pe u i a pe i są potrzebne.", "pl")],
    ),
    (
        "en acronyms",
        "The GPU and the USB hub need an API.",
        "en",
        [("The gee pee you and the you ess bee hub need an ay pee eye.", "en")],
    ),
    ("pl common caps", "OK, UWAGA: NIE rób tego.", "pl", [("OK, UWAGA: NIE rób tego.", "pl")]),
    (
        "en common caps",
        "OK, this is NOT the NASA API.",
        "en",
        [("OK, this is NOT the NASA ay pee eye.", "en")],
    ),
    (
        "pl acronym digits",
        "Sprawdź HTTP2 i USB-C.",
        "pl",
        [("Sprawdź ha te te pe dwa i u es be ce.", "pl")],
    ),
    (
        "en acronym digits",
        "Check HTTP2 and USB-C now.",
        "en",
        [("Check aitch tee tee pee two and you ess bee see now.", "en")],
    ),
    (
        "en camel",
        "Rename parseHTTPResponse to camelCase.",
        "en",
        [("Rename parse aitch tee tee pee Response to camel Case.", "en")],
    ),
    ("pl camel", "Zmień nazwę na getUserName.", "pl", [("Zmień nazwę na get User Name.", "pl")]),
    (
        "en snake kebab",
        "Use snake_case or kebab-case here.",
        "en",
        [("Use snake case or kebab case here.", "en")],
    ),
    (
        "en iphone",
        "The iPhone and JavaScript both work.",
        "en",
        [("The i Phone and Java Script both work.", "en")],
    ),
    (
        "pl dotted com",
        "Wejdź na example.com teraz.",
        "pl",
        [("Wejdź na example kropka com teraz.", "pl")],
    ),
    (
        "en dotted names",
        "Open package.json and Node.js docs.",
        "en",
        [("Open package dot json and Node dot jay ess docs.", "en")],
    ),
    (
        "en email",
        "Write to anna@example.com please.",
        "en",
        [("Write to email address please.", "en")],
    ),
    (
        "pl email",
        "Napisz na anna@example.com proszę.",
        "pl",
        [("Napisz na adres e mail proszę.", "pl")],
    ),
    ("en url", "See https://example.com/docs?a=1 for more.", "en", [("See link for more.", "en")]),
    (
        "pl url",
        "Zobacz https://example.com/docs, tam jest opis.",
        "pl",
        [("Zobacz link, tam jest opis.", "pl")],
    ),
    (
        "en markdown link",
        "Read [the guide](https://example.com/guide) first.",
        "en",
        [("Read the guide first.", "en")],
    ),
    ("pl emoji", "Gotowe 🎉 działa ✅ świetnie.", "pl", [("Gotowe działa świetnie.", "pl")]),
    (
        "en markdown leftovers",
        "This is ~~old~~ **bold** and `x` text.",
        "en",
        [("This is old bold and x text.", "en")],
    ),
    ("pl hash", "Zobacz #5 oraz #hashtag.", "pl", [("Zobacz numer pięć oraz hashtag.", "pl")]),
    ("en hash", "See issue #42 and #tag.", "en", [("See issue number forty two and tag.", "en")]),
    ("pl symbols", "a + b = c & d @ domu.", "pl", [("a plus b równa się c i d małpa domu.", "pl")]),
    (
        "en symbols",
        "a + b = c & d, x >= 5.",
        "en",
        [("a plus b equals c and d, x is at least five.", "en")],
    ),
    ("en cpp", "Compile the C++ code.", "en", [("Compile the C plus plus code.", "en")]),
    (
        "pl abbrev np",
        "Użyj narzędzi, np. git, itd. i tak dalej.",
        "pl",
        [("Użyj narzędzi, na przykład git, i tak dalej i tak dalej.", "pl")],
    ),
    (
        "pl abbrev unknown",
        "Zapytaj dr. Kowalskiego, tzn. teraz.",
        "pl",
        [("Zapytaj doktor Kowalskiego, to znaczy teraz.", "pl")],
    ),
    (
        "pl abbrev sentence",
        "Mamy to, tzn. już. Potem coś.",
        "pl",
        [("Mamy to, to znaczy już. Potem coś.", "pl")],
    ),
    (
        "en abbrev ie",
        "Use tools, i.e. the CLI, etc. Then go.",
        "en",
        [("Use tools, that is the see el eye, et cetera. Then go.", "en")],
    ),
    (
        "en abbrev unknown dotted",
        "Also known as a.k.a. the tool, p.s. later.",
        "en",
        [("Also known as aka the tool, pee ess later.", "en")],
    ),
    (
        "en and or",
        "Use input/output and/or files.",
        "en",
        [("Use input, output and, or files.", "en")],
    ),
    (
        "pl units",
        "Dysk 512 GB, 3,5 GHz, 20 ms i 5 km.",
        "pl",
        [
            (
                "Dysk pięćset dwanaście gigabajtów, trzy przecinek pięć gigaherca, dwadzieścia milisekund i pięć kilometrów.",
                "pl",
            )
        ],
    ),
    (
        "en units",
        "Disk 512 GB, 3.5 GHz, 20 ms and 5 km.",
        "en",
        [
            (
                "Disk five hundred twelve gigabytes, three point five gigahertz, twenty milliseconds and five kilometers.",
                "en",
            )
        ],
    ),
    (
        "mixed pl en",
        "Zrób commit i push, then run the tests on GPU.",
        "pl",
        [("Zrób commit i", "pl"), ("push, then run the tests on gee pee you.", "en")],
    ),
    (
        "mixed 2",
        "Since the 4080 costs 5 200 zł, kup RTX 4080 albo AMD.",
        "en",
        [
            ("Since the four thousand eighty costs", "en"),
            (
                "pięć tysięcy dwieście złotych, kup er te iks, cztery tysiące osiemdziesiąt albo a em de.",
                "pl",
            ),
        ],
    ),
    (
        "pl years",
        "W 2024 r. było 12 razy więcej.",
        "pl",
        [("W dwa tysiące dwudziestym czwartym roku było dwanaście razy więcej.", "pl")],
    ),
    (
        "pl list",
        "- Zainstaluj Node.js\n- Uruchom `pytest`\n- Sprawdź README.md",
        "pl",
        [("Zainstaluj Node kropka jot es. Uruchom pytest. Sprawdź README kropka em de.", "pl")],
    ),
    ("en caps sentence", "DO NOT push to main.", "en", [("DO NOT push to main.", "en")]),
    (
        "pl price range",
        "Cena $5–10 albo 100-200 zł.",
        "pl",
        [("Cena od pięciu do dziesięciu dolarów albo od stu do dwustu złotych.", "pl")],
    ),
    (
        "en fine",
        "Version 3.0 is out. Version 4 is next.",
        "en",
        [("Version three point zero is out. Version four is next.", "en")],
    ),
    (
        "pl units plural",
        "Mamy 1 GB, 2 GB, 5 GB, 12 GB, 22 GB i 2,5 GB.",
        "pl",
        [
            (
                "Mamy jeden gigabajt, dwa gigabajty, pięć gigabajtów, dwanaście gigabajtów, dwadzieścia dwa gigabajty i dwa przecinek pięć gigabajta.",
                "pl",
            )
        ],
    ),
    (
        "pl currency forms",
        "Kosztuje 1 zł, 3 zł, 15 zł, 2,50 zł, 5 $ i 2 €.",
        "pl",
        [
            (
                "Kosztuje jeden złoty, trzy złote, piętnaście złotych, dwa przecinek pięć zero złotego, pięć dolarów i dwa euro.",
                "pl",
            )
        ],
    ),
    (
        "pl degrees plural",
        "Jest 1°C, 3°C i 25 °C.",
        "pl",
        [
            (
                "Jest jeden stopień Celsjusza, trzy stopnie Celsjusza i dwadzieścia pięć stopni Celsjusza.",
                "pl",
            )
        ],
    ),
    (
        "pl range unit",
        "Dysk 2–3 GB, 5-10 km i 1000-2000 zł.",
        "pl",
        [
            (
                "Dysk od dwóch do trzech gigabajtów, od pięciu do dziesięciu kilometrów i od tysiąca do dwóch tysięcy złotych.",
                "pl",
            )
        ],
    ),
    (
        "pl range thousands",
        "Było 1500-2500 sztuk, czyli 21-22 osób.",
        "pl",
        [
            (
                "Było od tysiąca pięciuset do dwóch tysięcy pięciuset sztuk, czyli od dwudziestu jeden do dwudziestu dwóch osób.",
                "pl",
            )
        ],
    ),
    (
        "pl time at",
        "Spotkanie o 8:15 i o 23:00, a potem 14:30 w biurze.",
        "pl",
        [
            (
                "Spotkanie o ósmej piętnaście i o dwudziestej trzeciej, a potem czternasta trzydzieści w biurze.",
                "pl",
            )
        ],
    ),
    (
        "pl year in",
        "Było to w 1999 roku i we 2024 r. też.",
        "pl",
        [
            (
                "Było to w tysiąc dziewięćset dziewięćdziesiątym dziewiątym roku i we dwa tysiące dwudziestym czwartym roku też.",
                "pl",
            )
        ],
    ),
    (
        "pl year sentence end",
        "Stało się to w 2024 r. Potem nic.",
        "pl",
        [("Stało się to w dwa tysiące dwudziestym czwartym roku. Potem nic.", "pl")],
    ),
    (
        "pl year bare",
        "Od 2024 r. mamy wersję.",
        "pl",
        [("Od dwa tysiące dwudziestego czwartego roku mamy wersję.", "pl")],
    ),
    (
        "pl abbreviations",
        "Prof. Nowak, ul. Długa, nr 5, godz. 10, wg mgr. Kowala, ww. tys. osób, j.w.",
        "pl",
        [
            (
                "Profesor Nowak, ulica Długa, numer pięć, godzina dziesięć, według magister Kowala, wyżej wymienione tysiąc osób, jak wyżej.",
                "pl",
            )
        ],
    ),
    (
        "en abbreviations",
        "Mr. Smith vs. Dr. Jones, approx. No. 5, etc.",
        "en",
        [("Mister Smith versus Doctor Jones, approximately Number five, et cetera.", "en")],
    ),
    (
        "pl code two words",
        "Wpisz `git status` albo `git commit -m wiadomość`.",
        "pl",
        [("Wpisz git status albo to polecenie.", "pl")],
    ),
    ("pl slash words", "Użyj i/lub tego.", "pl", [("Użyj i, lub tego.", "pl")]),
    (
        "en version point",
        "Needs v2.1.3 or version 4.0.1.",
        "en",
        [("Needs version two point one point three or version four point zero point one.", "en")],
    ),
    (
        "pl version word",
        "Wersja v1.2.3 jest gotowa.",
        "pl",
        [("Wersja jeden kropka dwa kropka trzy jest gotowa.", "pl")],
    ),
    ("mixed push", "Zrób commit i push.", "pl", [("Zrób commit i push.", "pl")]),
    (
        "pl feminine units",
        "Czekaj 1 min, potem 2 s.",
        "pl",
        [("Czekaj jedna minuta, potem dwie sekundy.", "pl")],
    ),
    (
        "pl feminine decimals",
        "Czekaj 2,5 s lub 1,5 s.",
        "pl",
        [("Czekaj dwa przecinek pięć sekundy lub półtorej sekundy.", "pl")],
    ),
    (
        "pl feminine twenty-two",
        "Zajęło 22 ms i 22 min.",
        "pl",
        [("Zajęło dwadzieścia dwie milisekundy i dwadzieścia dwie minuty.", "pl")],
    ),
    (
        "pl feminine one hour",
        "Minęła 1 godz. od startu.",
        "pl",
        [("Minęła jedna godzina od startu.", "pl")],
    ),
    (
        "pl feminine not for 12 or 21",
        "Zajęło 12 s i 21 s.",
        "pl",
        [("Zajęło dwanaście sekund i dwadzieścia jeden sekund.", "pl")],
    ),
    (
        "pl neuter euro",
        "Kosztuje 1 € albo 2 €.",
        "pl",
        [("Kosztuje jedno euro albo dwa euro.", "pl")],
    ),
    (
        "pl dropped code other",
        "Wpisz `git status` albo `foo bar baz qux`.",
        "pl",
        [("Wpisz git status albo kod.", "pl")],
    ),
    (
        "en dropped code command",
        "Run `git status` or `git commit -m message`.",
        "en",
        [("Run git status or this command.", "en")],
    ),
    (
        "en dropped code other",
        "Run `git status` or `foo bar baz qux`.",
        "en",
        [("Run git status or code.", "en")],
    ),
    (
        "pl fenced code skipped",
        "Oto kod:\n```\ngit commit -m a b c\n```\nGotowe.",
        "pl",
        [("Oto kod: Gotowe.", "pl")],
    ),
    (
        "pl tys after abbreviation",
        "Wyżej wymienione, ww. tys. osób i 5 tys. zł.",
        "pl",
        [("Wyżej wymienione, wyżej wymienione tysiąc osób i pięć tysięcy złotych.", "pl")],
    ),
]


@pytest.mark.parametrize(
    ("text", "lang", "expected"), [c[1:] for c in CASES], ids=[c[0] for c in CASES]
)
def test_edge_case(text: str, lang: str, expected: list[tuple[str, str]]) -> None:
    assert [(t, lang) for t, lang, _ in segments(text, lang)] == expected


@pytest.mark.parametrize(
    ("text", "expected"),
    [
        ("Użyj narzędzi, np. git, oraz coś innego.", 1),
        ("The API returns a 404, e.g. when the token expired.", 1),
        ("Przyjdź 12. grudnia, będzie fajnie i miło.", 1),
        ("Zadzwoń do mnie, tzn. dziś wieczorem. Potem porządnie odpocznij.", 2),
    ],
)
def test_abbreviations_do_not_end_sentences(text: str, expected: int) -> None:
    assert len(split_sentences(text)) == expected
