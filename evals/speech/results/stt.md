# Speech-to-text results

Utterances were VAD-trimmed (Silero) with 0.3 s padding before transcription.

| model | median s | p90 s | peak RSS MB | load s | mean WER | non-Latin |
| --- | --- | --- | --- | --- | --- | --- |
| parakeet | 0.28 | 0.33 | 996 | 2.4 | conversation 0.00, mixed 0.18, english 0.05, short 0.17 | 0 |
| whisper | 3.11 | 3.95 | 1641 | 3.7 | conversation 0.00, mixed 0.07, english 0.02, short 0.12 | 0 |

## Per utterance

| id | reference | parakeet | WER parakeet | whisper | WER whisper |
| --- | --- | --- | --- | --- | --- |
| pl-01 | Co myślisz o tym pomyśle? | Co myślisz o tym pomyśle? | 0.00 | Co myślisz o tym pomyśle? | 0.00 |
| pl-02 | Zrób przerwę i podsumuj, co zrobiłeś. | Zrób przerwę i podsumuj, co zrobiłeś. | 0.00 | Zrób przerwę i podsumuj co zrobiłeś. | 0.00 |
| pl-03 | Wytłumacz mi, dlaczego ten test przestał przechodzić. | Wytłumacz mi, dlaczego ten test przestał przechodzić. | 0.00 | Wytłumacz mi dlaczego ten test przestał przechodzić. | 0.00 |
| pl-04 | Jaki masz plan na resztę dnia? | Jaki masz plan na resztę dnia? | 0.00 | Jaki masz plan na resztę dnia? | 0.00 |
| pl-05 | Pokaż mi, które pliki zmieniłeś. | Pokaż mi, które pliki zmieniłeś. | 0.00 | Pokaż mi, które pliki zmieniłeś. | 0.00 |
| pl-06 | Nie jestem pewien, czy to dobre rozwiązanie. | Nie jestem pewien, czy to dobre rozwiązanie. | 0.00 | Nie jestem pewien, czy to dobre rozwiązanie. | 0.00 |
| pl-07 | Możesz to napisać prościej i krócej? | Możesz to napisać prościej i krócej. | 0.00 | Możesz to napisać prościej i krócej. | 0.00 |
| pl-08 | Przeczytaj mi jeszcze raz ostatnią wiadomość. | Przeczytaj mi jeszcze raz ostatnią wiadomość. | 0.00 | Przeczytaj mi jeszcze raz ostatnią wiadomość. | 0.00 |
| pl-09 | Zapytaj mnie, jeśli czegoś nie rozumiesz. | Zapytaj mnie, jeśli czegoś nie rozumiesz. | 0.00 | Zapytaj mnie, jeśli czegoś nie rozumiesz. | 0.00 |
| pl-10 | Najpierw sprawdź, czy ten błąd się powtarza. | Najpierw sprawdź czy ten błąd się powtarza. | 0.00 | Najpierw sprawdź, czy ten błąd się powtarza. | 0.00 |
| pl-11 | Wróćmy do poprzedniego zadania i dokończmy je. | Wróćmy do poprzedniego zadania i dokończmy je. | 0.00 | Wróćmy do poprzedniego zadania i dokończmy je. | 0.00 |
| pl-12 | Który z tych dwóch wariantów jest bezpieczniejszy? | Który z tych dwóch wariantów jest bezpieczniejszy? | 0.00 | Który z tych dwóch wariantów jest bezpieczniejszy? | 0.00 |
| pl-13 | Nie zmieniaj niczego, dopóki nie zatwierdzę planu. | Nie zmieniaj niczego, dopóki nie zatwierdzę planu. | 0.00 | Nie zmieniaj niczego dopóki nie zatwierdzę planu. | 0.00 |
| pl-14 | Dziękuję, na dzisiaj to wszystko, jutro kontynuujemy. | Dziękuję, na dzisiaj to wszystko. Jutro kontynuujemy. | 0.00 | Dziękuję. Na dzisiaj to wszystko. Jutro kontynuujemy. | 0.00 |
| pl-15 | Zacznij od najprostszej wersji, a potem ją rozbudujemy. | Zacznij od najprostszej wersji, a potem ją rozbudujemy. | 0.00 | Zacznij od najprostszej wersji, a potem ją rozbudujemy. | 0.00 |
| pl-16 | Podaj trzy największe ryzyka w tym projekcie. | Podaj trzy największe ryzyka w tym projekcie. | 0.00 | Podaj trzy największe ryzyka w tym projekcie. | 0.00 |
| mix-01 | Odpal pytest na module speech i pokaż, co failuje. | Pal PyTest na module Speech i pokaż, co failuje. | 0.11 | Odpal PyTest na module Speech i pokaż co failuje. | 0.00 |
| mix-02 | Zrób commit i wypchnij brancha na origin. | Zrób komit i wypchnij brancza na Origin. | 0.29 | Zrób komit i wypchnij brancha na origin. | 0.14 |
| mix-03 | Dodaj endpoint GET do API i napisz test integracyjny. | Dodaj endpoint GET do API i napisz test integracyjny. | 0.00 | Dodaj endpoint get do API i napisz test integracyjny. | 0.00 |
| mix-04 | Otwórz pull request i dopisz opis zmian. | Otwórz pult request i dopisz opis zmian. | 0.14 | Otwórz po request i dopisz opis zmian. | 0.14 |
| mix-05 | Zrób merge brancha main i rozwiąż konflikty. | Zrób merch, branch, a main i rozwiąż konflikty. | 0.43 | Zrób merch brancha main i rozwiąż konflikty. | 0.14 |
| mix-06 | Zrefaktoruj tę funkcję, żeby była async. | Zrefaktoruj te funkcje, żeby była asynk. | 0.50 | Zrefaktoruj te funkcje, żeby była async. | 0.33 |
| mix-07 | Zrób deploy na staging i sprawdź logi. | Zrób deploy na staging i sprawdź logi. | 0.00 | Zrób deploy na staging i sprawdź logi. | 0.00 |
| mix-08 | Przepisz ten moduł na TypeScript. | Przepisz ten moduł na TypeScript. | 0.00 | Przepisz ten moduł na TypeScript. | 0.00 |
| mix-09 | Zbuduj obraz Dockera i uruchom kontener lokalnie. | Zbuduj obraz do Kera i uruchom kontener lokalnie. | 0.29 | Zbuduj obraz dockera i uruchom kontener lokalnie. | 0.00 |
| mix-10 | Sparsuj ten JSON i obsłuż brakujące pola. | Sparsuj ten Jason i obsłuż brakujące pola. | 0.14 | Sparsuj ten JSON i obsłuż brakujące pola. | 0.00 |
| mix-11 | Zaktualizuj README i dodaj instrukcję instalacji. | Zaktualizuj Radmi i dodaj instrukcję instalacji. | 0.17 | Zaktualizuj Rydmi i dodaj instrukcję instalacji. | 0.17 |
| mix-12 | Uruchom npm install i napraw ostrzeżenia. | Uruchom NPM instal i napraw ostrzeżenia. | 0.17 | Uruchom NPM install i napraw ostrzeżenia. | 0.00 |
| mix-13 | Dodaj hook, który odpali się przed każdym commitem. | Dodaj huk, który odpali się przed każdym komitem. | 0.25 | Dodaj hook, który odpali się przed każdym komitem. | 0.12 |
| mix-14 | CI się wywala na etapie lint, popraw to. | CI się wywala na etapie Lint. Poprawto. | 0.25 | CI się wywala na etapie lint. Popraw to. | 0.00 |
| mix-15 | Odpal lint i popraw wszystkie błędy formatowania. | Odpal Lint i popraw wszystkie błędy formatowania. | 0.00 | Odpal lint i popraw wszystkie błędy formatowania. | 0.00 |
| mix-16 | Sprawdź, dlaczego build w CI trwa tak długo. | Sprawdź, dlaczego build w Si trwa tak długo. | 0.12 | Sprawdź dlaczego build w CI trwa tak długo. | 0.00 |
| en-01 | Run the unit tests and tell me which ones fail. | Run the unit tests and tell me which ones fail. | 0.00 | Run the unit tests and tell me which ones fail. | 0.00 |
| en-02 | What do you think about this approach? | What do you think about this approach? | 0.00 | What do you think about this approach? | 0.00 |
| en-03 | Summarize what you changed in the last commit. | Summarize what you changed in the last comment. | 0.12 | Summarize what you changed in the last commit. | 0.00 |
| en-04 | Create a new branch and open a pull request. | Create a new branch and open a pull request. | 0.00 | Create a new branch and open a pull request. | 0.00 |
| en-05 | Refactor this function to use async and await. | Refactor this function to use async and aite. | 0.12 | Refactor this function to use async and elate. | 0.12 |
| en-06 | Why is the build failing on CI? | Why is the build failing on CE? | 0.14 | Why is the build failing on CI? | 0.00 |
| en-07 | Add a README section explaining how to install the dependencies. | Add a readme section explaining how to install the dependencies. | 0.00 | Add a readme section explaining how to install the dependencies. | 0.00 |
| en-08 | Read the config file and explain what each option does. | read the config file and explain what each option does. | 0.00 | read the config file and explain what each option does. | 0.00 |
| en-09 | Please stop and wait for my confirmation before continuing. | Please stop and wait for my confirmation before continuing. | 0.00 | Please stop and wait for my confirmation before continuing. | 0.00 |
| en-10 | Show me the diff for the TypeScript files only. | Show me the div for the TypeScript files only. | 0.11 | Show me the div for the typescript files only. | 0.11 |
| short-01 | tak | Tak. | 0.00 | Tak. | 0.00 |
| short-02 | nie | Yeah. | 1.00 | Nie | 0.00 |
| short-03 | nie, cofnij to | Nie, copnij to. | 0.33 | Nie, cofnij to. | 0.00 |
| short-04 | dobra | Dobra. | 0.00 | Dobra. | 0.00 |
| short-05 | stop | Stop. | 0.00 | Stop! | 0.00 |
| short-06 | koniec rozmowy | Koniec rozmowy. | 0.00 | Koniec rozmowy. Koniec rozmowy | 1.00 |
| short-07 | yes | Yes. | 0.00 | Yes. | 0.00 |
| short-08 | no, undo that | No. Undo that. | 0.00 | No undo that. | 0.00 |
