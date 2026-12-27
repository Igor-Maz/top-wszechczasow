# PRD: Top Wszech Czasów Dashboard

Wersja 1.2, 27.12.2026. Status: **zaakceptowany kierunek, poprawki autora naniesione**. Rozwija opis z `Top Wszechczasów dashboard.docx`; przy różnicach obowiązuje ten dokument.

## 1. Cel
Podczas słuchania Topu Radia 357 za 2026 rok (emisja 1-3.01.2027) słuchacz w kilka sekund sprawdza, jak utwór, wykonawca lub dekada wypadały w pięciu poprzednich edycjach.

Drugi cel: nauka na realnym projekcie (Python, PostgreSQL, Power BI).

## 2. Odbiorcy
| Odbiorca | Co dostaje | Czego potrzebuje |
|---|---|---|
| Rodzina i znajomi, nietechniczni, głównie na telefonie | Link do strony i PDF | Znaleźć piosenkę bez instrukcji |
| Autor projektu | Raport Power BI (styczeń) | Analizować dane i rozwijać model |

## 3. Zakres MVP (do środy 30.12)

**Dane:** wyłącznie „N. Top Radia 357", edycje 1-5, za lata 2021-2025. Dla utworu: tytuł, wykonawca, rok wydania, dekada, miejsce i punkty w każdej edycji.

**Widoki, w kolejności ważności:**
1. **Szukaj:** wpisuję tytuł lub wykonawcę, widzę miejsca w każdej edycji, najlepszy wynik i rok wydania.
2. **Edycje:** pełna lista 357 miejsc wybranego roku ze zmianą względem poprzedniego.
3. **Ranking łączny:** suma punktów z pięciu edycji.
4. **Wykonawcy:** punkty, liczba utworów, lista ich piosenek.
5. **Dekady:** udział dekad w każdej edycji.

Strona jest niezależna od Power BI: powstaje w kodzie i czyta dane prosto z bazy. PDF zawiera ranking łączny, listy edycji i wykonawców.

## 4. Kolejność dalszego rozwoju
1. **Trójka, 27 edycji (1983, 1994-2019).** Jeśli wersja 357 będzie gotowa we wtorek, próbujemy przed środą. Jeśli nie, styczeń.
2. **Power BI i edycja za 2026:** styczeń.
3. **Albumy**, potem **kraje**, potem **gatunki**. Wytwórnie: niepewne.
4. **Rozdzielanie duetów** na osobnych wykonawców.

**Poza projektem:** topy polskie, metalowe i tematyczne; hosting, konta użytkowników, aktualizacja na żywo, odtwarzanie muzyki.

### Trójka: co wiemy o źródle
[Lista piosenek Topu wszech czasów](https://pl.wikipedia.org/wiki/Lista_piosenek_Topu_wszech_czas%C3%B3w) podaje miejsca w top 100 dla wszystkich 27 edycji.
- W latach 1994-2019 jest od 89 do 114 wpisów na rok; są pojedyncze luki i powtórzone miejsca.
- Najsłabszy jest rok 1983. W 2018 brakuje 11 miejsc.
- Kolumny 2021-2024 to ten sam Top Radia 357, tylko top 100. Miejsca zgadzają się w 396 z 400 wpisów; 4 błędy są po stronie Wikipedii, więc dla 357 źródłem zostaje radio.
- Od 2021 w topie nie ma polskich utworów, a w Trójce były. W zestawieniu łącznym polskie utwory zbierają punkty tylko z Trójki; strona musi to jasno napisać i dać filtr.
- Na stronie podajemy Wikipedię jako źródło (licencja CC BY-SA).

### Docelowo trzy zakładki
**Radio 357**, **Trójka** i **Łącznie**, każda z tymi samymi widokami. Do środy powstaje na pewno pierwsza; miejsce na pozostałe przewidujemy od razu.

### Dopasowanie nazw Trójka-357
- Nazwę wyświetlaną podaje radio. Wikipedia służy tylko do miejsc w latach 1983-2019.
- 190 utworów pasuje automatycznie, 4 pary potwierdzamy ręcznie, 121 nie ma pary w 357 (m.in. polskie). Tę listę przeglądamy przed importem.
- Różne nagrania to różne utwory, np. „Layla" Derek And The Dominos i „Layla (Unplugged)" Erica Claptona.
- Wyszukiwarka pomija nawiasy, wielkość liter i polskie znaki.

### Punktacja łączna (propozycja, do decyzji autora)
**Każda edycja liczy się po równo: miejsca 1-100 dają od 100 do 1 punktu (`101 - miejsce`).** Miejsca 101-357 widać w historii, ale nie dają punktów łącznych, bo dla Trójki ich nie znamy.

| Wariant | Miejsce 10 w 357 / w top 100 | Udział pięciu edycji 357 w punktach | Ocena |
|---|---|---|---|
| Proporcja do długości listy | 97,5 / 91 | 40% | Zawyża 357: setne miejsce daje 72 pkt, a w Trójce 1 pkt |
| **Wspólne top 100** | 91 / 91 | 16%, czyli 5 z 32 edycji | Najprostsze i równe dla każdej edycji |
| Logarytm | 60,8 / 60,8 | 23% | Mocniej nagradza podium, trudniejszy do wyjaśnienia |

## 5. Zasady danych
| Temat | Zasada |
|---|---|
| Rok edycji | Rok, **za który** jest top, nie rok emisji. Edycja 5 = 2025. Etykieta: „5. Top za 2025" |
| Punkty w zakładce 357 | `358 - miejsce`: 1. miejsce to 357 pkt, 357. miejsce to 1 pkt. To nasza punktacja, nie liczba głosów |
| Wykonawca | Dokładnie tak, jak podaje radio, bez dzielenia i łączenia. „Queen" i „Queen & David Bowie" to dwie osobne pozycje. Świadome uproszczenie |
| Ten sam tytuł | Utwór to tytuł **i** wykonawca. „One" U2 i „One" Metalliki mają osobne punkty i osobną historię |
| Covery i wersje live | Rok danego wykonania |
| Dekada | Wyliczana z roku wydania, bez ręcznego wpisywania |
| Ile razy w topie | Liczone z naszych danych i porównane z liczbą podaną przez radio |

## 6. Rozwiązanie
Publiczny JSON strony wyników → import w Pythonie → PostgreSQL → strona i PDF, a w styczniu także Power BI.

| Decyzja | Dlaczego | Alternatywa i koszt wyboru |
|---|---|---|
| Czytamy JSON, nie HTML | Strona wczytuje listę JavaScriptem, więc w samym HTML-u jej nie ma. JSON ma osobne pola na wykonawcę, tytuł i rok | Selenium: wolniejsze i bardziej kruche. Tracimy ćwiczenie z parsowania HTML |
| Nowy moduł importu, stary scraper zostaje w historii Gita | Zmienia się źródło i sposób odczytu | Przeróbka starego pliku: mniej plików, ale miesza dwa podejścia |
| Identyfikator utworu z radia jako klucz w `dim_songs` | Różne utwory mogą mieć ten sam tytuł, np. „One" U2 i Metalliki | Klucz wykonawca + tytuł: psuje się przy zmianie pisowni |
| Dekada liczona w bazie | Jedna definicja dla obu wersji raportu | Liczenie osobno w Power BI i na stronie: ryzyko różnic |
| PBIP zamiast PBIX | Model i miary są tekstem w Gicie | PBIX: jeden plik, ale bez czytelnej historii zmian |
| Strona jako artefakt i PDF | Działa na telefonie bez instalacji | Plik HTML: na iPhonie może się nie uruchomić |

## 7. Kryteria ukończenia
**Dane**
- [ ] 5 × 357 miejsc bez luk i powtórzeń; 471 utworów, każdy z wykonawcą i rokiem.
- [ ] Drugi import nie dodaje ani jednego wiersza.
- [ ] Instalacja od zera działa: `requirements.txt` i `schema.sql`.
- [ ] Hasło do bazy nie pojawia się w logach ani w repo.

**Strona i PDF**
- [ ] Link otwiera się na telefonie bez logowania.
- [ ] Osoba nietechniczna znajduje historię wybranej piosenki bez pomocy.
- [ ] Strona ma dopisek o źródle danych i o tym, że jest nieoficjalna.

**Power BI (styczeń)**
- [ ] Raport odświeża się z lokalnej bazy.
- [ ] Top 10, suma punktów i liczba utworów są identyczne w SQL, na stronie i w Power BI.

## 8. Plan
| Dzień | Claude | Autor |
|---|---|---|
| Nd 27.12 | PRD | Akceptacja PRD |
| Pn 28.12 | Naprawa instalacji i schematu, import, testy, pierwsza wersja strony | Uwagi do strony |
| Wt 29.12 | Poprawki strony, PDF. Potem Trójka, jeśli wersja 357 jest gotowa | Decyzja, czy strona 357 jest gotowa |
| Śr 30.12 | Kontrola liczb, ostatnie poprawki | Test na telefonie, włączenie udostępniania, wysyłka |
| Styczeń | Import edycji za 2026, Trójka (jeśli nie weszła), model i miary Power BI | Układ raportu Power BI |

**Jeśli zabraknie czasu**, wypada najpierw Trójka, potem widok Dekady. Szukaj, Edycje i Ranking zostają zawsze.

### Co autor robi sam w Power BI Desktop
1. Tworzy projekt `.pbip` w folderze `powerbi/` (zrobione 27.12).
2. Łączy się z lokalnym PostgreSQL i wpisuje hasło do bazy.
3. Zamyka Desktop tylko wtedy, gdy Claude edytuje pliki w `powerbi/`, i otwiera go po zmianach.
4. Układa wizualizacje i odświeża dane.

## 9. Ryzyka
| Ryzyko | Co robimy |
|---|---|
| Radio zmieni lub wyłączy publiczny JSON | Zapisujemy surowe odpowiedzi lokalnie przy pierwszym imporcie |
| Trójka opóźni wersję dla rodziny | Zaczynamy ją dopiero po gotowej wersji 357; można ją pominąć |
| Link trafi dalej, niż planowano | Na stronie są tylko publiczne wyniki, bez danych osobowych |
| Zmiana psuje dane | Kopia bazy z 27.12 sprawdzona próbnym odtworzeniem |
