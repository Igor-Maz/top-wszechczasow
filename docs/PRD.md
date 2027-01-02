# PRD: Top Wszech Czasów Dashboard

Wersja 2.7, 2.01.2027. Nazwa strony: „Top Topów Wszech Czasów" (D57). Status: **wersja 1.5 w pracy**: 6. Top na żywo jest już na stronie, potem import edycji za 2026 (sekcja 3d). Powody wyborów: [decisions.md](decisions.md), pojęcia: [glossary.md](glossary.md). Rozwija opis z `Top Wszechczasów dashboard.docx`; przy różnicach obowiązuje ten dokument.

## 1. Cel
Podczas słuchania Topu Radia 357 za 2026 rok (emisja 1-3.01.2027) słuchacz w kilka sekund sprawdza, jak utwór, wykonawca lub dekada wypadały w pięciu poprzednich edycjach.

Drugi cel: nauka na realnym projekcie (Python, PostgreSQL, Power BI).

## 2. Odbiorcy
| Odbiorca | Co dostaje | Czego potrzebuje |
|---|---|---|
| Autor, główny użytkownik strony | Strona podczas trzech dni Topu | Słyszy piosenkę, wpisuje tytuł i od razu widzi miejsca z trzech ostatnich lat |
| Rodzina i znajomi, nietechniczni, głównie na telefonie | Link do strony | Znaleźć piosenkę bez instrukcji |
| Autor projektu | Raport Power BI (styczeń) | Analizować dane i rozwijać model |

## 3. Zakres wersji 1.0 (gotowa 27.12)

**Dane:** „N. Top Radia 357", edycje 1-5 (2021-2025), oraz Trójkowy Top Wszech Czasów, 27 edycji (1983, 1994-2019), miejsca 1-100. Dla utworu: tytuł, wykonawca, rok wydania, dekada, miejsce i punkty w każdej edycji.

**Widoki, w kolejności ważności:**
1. **Szukaj:** wpisuję tytuł lub wykonawcę, widzę miejsca w każdej edycji, najlepszy wynik i rok wydania.
2. **Edycje:** pełna lista 357 miejsc wybranego roku ze zmianą względem poprzedniego.
3. **Ranking:** suma punktów ze wszystkich edycji danej zakładki.
4. **Wykonawcy:** punkty, liczba utworów, lista ich piosenek.
5. **Dekady:** udział dekad w każdej edycji.

Strona jest niezależna od Power BI: powstaje w kodzie i czyta dane prosto z bazy.

**Wygląd strony (uwagi autora, 27.12):** grafitowe tło; pomarańczowy dla Radia 357, różowy dla Trójki, fioletowy dla Łącznie. Kliknięcie utworu na dowolnej liście pokazuje go w panelu na górze. Na osi czasu rok 1983 stoi tuż przed 1994, ze znakiem przerwy. Oś miejsc dopasowuje się do zakresu utworu (plus 20%), więc wykresów dwóch utworów nie porównuje się na oko. Kliknięcie słupka w Dekadach pokazuje listę utworów.

**Nawigacja:** strona główna to Radio 357, edycja za 2025, z zaznaczonym pierwszym miejscem; wraca do niej logo. Logo i wyszukiwarka zostają na górze w małej wersji (na telefonie zmniejszają się płynnie od początku przewijania), a pod zakładkami zostaje tytuł listy. Liczby w panelu i kropki wykresu prowadzą do danego topu, z utworem na środku ekranu. Przycisk „i" obok wyszukiwarki otwiera okno z zasadami, źródłami i kontaktem. Dane autora (nazwisko, e-mail i LinkedIn) odkrywa przycisk „Pokaż dane".

**PDF: wstrzymany.** Autor zdecyduje po próbach strony na telefonie.

## 3a. Wersja 1.1 (gotowa 28.12)

**Układ, trzy poziomy:** radio (Radio 357, Trójka, Łącznie) → Rankingi albo Edycje → widok.

| Poziom 2 | Widoki |
|---|---|
| Rankingi | Piosenki, Wykonawcy, Kraje, Albumy, Dekady |
| Edycje | Lista, Nowości, Powroty, Skoki (awanse i spadki) |

**Edycje to jedna oś lat obu radiów:** od 2025 strzałką w lewo do 1983. Kolor i skala radia idą za rokiem (2021-2025 Radio 357, 1983-2019 Trójka). Kliknięcie „Radio 357" lub „Trójka" przenosi do ostatnio oglądanego topu tego radia. „Łącznie" ma tylko rankingi, więc z Edycji prowadzi do nich. Zmiany miejsc, nowości i powroty nadal liczymy w obrębie jednego radia. „W innych latach" pokazuje zawsze oba radia.

**Kraje:** punkty i piosenki według kraju wykonawcy; „Międzynarodowe" na końcu, bez miejsca. **Albumy:** tylko płyty z co najmniej dwiema piosenkami w topach danej zakładki, według sumy punktów; „singiel" się nie liczy. Wiersz kraju, albumu i wykonawcy rozwija listę piosenek, po 10.

Strona startowa i przypięty nagłówek zostają jak w 1.0. Na telefonie skala radia chowa się przy przewijaniu.

**Nawigacja edycji** (strzałki, rok, numer miejsca, „Idź", „W innych latach") jest przypięta i mieści się w jednym rzędzie. Na telefonie zajmuje miejsce tytułu listy, a tytuł przewija się z listą. Zmiana roku w środku listy zostawia nas przy tym samym miejscu.

**Karta utworu na telefonie** otwiera się dopiero po wybraniu piosenki, na cały ekran pod paskiem z wyszukiwarką. „Wróć do listy" wraca w to samo miejsce, a po wyszukiwaniu do wybranego utworu. Strona startowa na telefonie to sama lista; na komputerze karta stoi obok niej.

**Karta utworu:** rok, album i wiek jako podpisane wiersze; potem najwyższe miejsca i ranking łączny, a za kreską 2023, 2024 i większy 2025. Lata zawsze rosną od lewej do prawej, tak jak na wykresie i przy strzałkach. Przycisk ▶ przy tytule w artefakcie otwiera wyszukiwanie piosenki w YouTube, zawsze w nowej karcie, a na własnej stronie rozwija odtwarzacz Apple Music z fragmentem. Utwór bez dopasowania w Apple ma YouTube w obu wersjach.

| Krok | Status |
|---|---|
| 1. Nowy układ zakładek | Gotowe |
| 2. „Co było na tym miejscu": przycisk „W innych latach" przy numerze miejsca | Poprawione po błędzie na telefonie, sprawdzone przez autora na telefonie |
| 3. Nowości, powroty, awanse i spadki każdej edycji | Gotowe |
| 4. Wiek utworu na jego karcie | Gotowe |
| 5. Tekst okna „i" i stopki, 2-3 propozycje | Gotowe, tekst autora |
| 6. Kraje: źródło, lista do ręcznej kontroli, ranking | Gotowe, 324 wykonawców |
| 7. Albumy: źródło, poprawa obecnych 360, panel i ranking | Gotowe, 649 utworów, w tym 9 singli |
| 8. Kod gotowy na edycję za 2026 | Tryb na żywo w 1.3, pełny import w 1.5 |
| 9. Interaktywny przewodnik | Gotowy, z krokiem o albumach; do sprawdzenia ponownie po imporcie edycji za 2026 |
| 10. Wspólna oś edycji obu radiów | Gotowe |
| 11. Jasny i ciemny motyw, przełączany jednym przyciskiem | Gotowe |
| 12. Wersja angielska całej strony i przewodnika | Gotowe |

**Zasady:**
- Nowość: utworu nie było w żadnym wcześniejszym topie tego samego radia. Powrót: był wcześniej, ale nie w poprzednim topie. W Trójce liczy się pierwsza setka.
- Wiek („Aktualnie"): 2027 minus rok wydania, bo strona służy podczas emisji 1-3.01.2027. Od 2028 liczy się bieżący rok.
- Kraj: tam, gdzie powstał zespół lub rozwinęła się kariera (Bryan Adams: Kanada, Hey: Polska).
- Album: pierwszy album studyjny z tym utworem. „Singiel" tylko wtedy, gdy żadnego albumu nie ma.

### Przewodnik
Zaproszenie „Pokaż mi, jak to działa" nad zakładkami i przycisk w oknie „i", bez automatycznego startu. Przy pierwszym wejściu przycisk w oknie „O stronie" ma tę samą limonkową obwolutę, co miejsca do kliknięcia w przewodniku. Ekran ciemnieje poza fragmentem, o którym mowa (karta utworu, kawałek listy, wyniki wyszukiwania). Miejsce do kliknięcia ma limonkową obwolutę z rozchodzącymi się falami i dłoń, a polecenie w dymku jest pogrubione. Obok stoi dymek z „Zakończ", „Wstecz" i „Dalej". „Wstecz" odtwarza ekran sprzed kroku. Po przejściu lub zamknięciu zaproszenie znika na tym urządzeniu; przewodnik zostaje w oknie „i".

Przewodnik idzie zawsze na ciemnym tle i w wybranym języku. Po zakończeniu wraca wybrany motyw.

**Okno „O stronie".** Otwiera się samo przy pierwszym wejściu w danej przeglądarce, potem tylko przyciskiem „i". Na komputerze ma 80% szerokości treści. „Skąd mam wyniki", „Dlaczego 2025" i „Jak liczę rankingi" są mniejszą czcionką, na komputerze w trzech kolumnach.

**Motyw i język.** Dwa okrągłe przyciski w nagłówku. Domyślnie strona jest ciemna i po polsku, a wybór pamięta przeglądarka. W jasnym motywie wypełnienia mają te same kolory, a cyfry, linie i napisy ciemniejszy odcień. Na telefonie przyciski są widoczne na górze strony i znikają, gdy pasek się kurczy. Tytuły, wykonawcy i logo nie są tłumaczone.

Trasa: Again w topie za 2025 → kropka 2019 na wykresie → rok wcześniej → (telefon: karta) → ranking łączny → pokazanie 24. miejsca → Stale obecne → Albumy → najlepsza płyta → Wykonawcy → Pink Floyd → Another Brick in the Wall → wyszukiwarka → logo. 14 kroków na telefonie, 13 na komputerze. Liczby w dymkach pochodzą z danych. Po dodaniu edycji za 2026 trasę trzeba sprawdzić ponownie.

### Źródła krajów i albumów, próba z 28.12
| Źródło | Kraje (324 wykonawców) | Albumy |
|---|---|---|
| Wikidata, całość w 35 s | 261 jednoznacznych, 63 do rozstrzygnięcia | Z 289 brakujących 161 z pasującym rokiem, 7 z innym rokiem, 121 bez wyniku. Z obecnych 360: 182 potwierdzone, 24 inne, 154 bez wyniku |
| iTunes, próbka 17 ze 121 bez wyniku | nie dotyczy | Właściwy album ok. co drugi raz, reszta to składanki lub brak |
| MusicBrainz | nie użyto | Większość zapytań odrzucona, odpada |

Plan: Wikidata, potem iTunes, potem propozycja Claude dla reszty. Autor dostał plik z 94 wątpliwymi pozycjami i zmienił 4 (U8, „Jolka, Jolka pamiętasz", „Take My Breath Away", „GoldenEye"). Wynik leży w `db/korekty/*.csv` i jest źródłem prawdy; import Trójki go nie nadpisuje. 136 albumów pochodzi tylko z archiwum LPMN, bez drugiego źródła.

## 3b. Wersja 1.2 (gotowa 29.12)

Strona bez 6. Topu, tag `v1.2.0`. Stały link testerów pokazuje już wersję 1.3.

| Zmiana | Status |
|---|---|
| Rok 2020 w oknie „O stronie", kolory zmian miejsc, czerwony 1983, podgląd linku | Gotowe, przyjęte przez autora |
| Nazwa „Top Topów Wszech Czasów", lata na wykresie jako dwie cyfry, przycisk „Pokaż dane" | Gotowe, przyjęte przez autora |
| Słowo „Top" wielką literą w całej stronie | Gotowe |
| Stały test klikania w przeglądarce | Gotowy |

**Rok 2020:** 1.01.2021 Radio 357 nadało „Top Zerowy", prywatne listy prowadzących bez głosowania (Spider's Web 28.12.2020, Antyweb 29.11.2021). Nie jest edycją w danych.

## 3c. Wersja 1.3 (gotowa 29.12, tag `v1.3.0`)

Dwie wersje tej samej strony. Różnią się tylko przyciskiem ▶, tytułem i opisem karty:

| Wersja | Plik | ▶ |
|---|---|---|
| Na własną stronę | `build/index.html` | Odtwarzacz Apple Music: 648 utworów, jeden prowadzi do YouTube |
| Dla testerów, artefakt `TopTopów_draft_v1.5` | `build/index-artefakt.html` | Wyszukiwanie w YouTube, nowa karta |

| Krok | Status |
|---|---|
| 1. 6. Top na żywo, każda lista zatwierdzana przez autora | Gotowe; autor przeszedł próbę w Excelu, 10 z 10 miejsc |
| 2. „Jeszcze nie zabrzmiały", od ostatnich 50 miejsc | Gotowe, szkic obejrzany przez autora |
| 3. Zapowiedź „6. Top już 1 stycznia 2027" w miejscu przycisku „Na żywo" | Gotowe. Znika 2.01 albo z pierwszymi miejscami 6. Topu; wtedy wraca „Na żywo, 6. Top, już do miejsca X" |
| 4. Dwie wersje z jednego szablonu: artefakt z ▶ do YouTube i strona z odtwarzaczem Apple | Gotowe; różnią się tylko ▶ i tytułem, pilnuje tego test |
| 5. Odsłuch: lista Apple Music | Gotowe, przesłuchane przez autora 29.12 |
| 6. Wyszukiwarka: strzałki i Enter, wybrany utwór na środku listy, działanie w obrębie rankingu | Gotowe, przyjęte przez autora |

**Własna strona internetowa** działa od 29.12 pod adresem https://toptopow.pages.dev (Cloudflare Pages, plan darmowy; [decyzja-publikacja.md](decyzja-publikacja.md)). Nowa wersja była widoczna po 16 s. Od 30.12 liczy odwiedziny statystykami Cloudflare, a „O stronie" ma sekcję „Prywatność", tę samą w drafcie. Zostają: test na prawdziwym telefonie, kopia na GitHub Pages i adres w drafcie.

### Wyszukiwarka
- Pomija nawiasy, wielkość liter i polskie znaki. Po podpowiedziach chodzi się strzałkami, a Enter otwiera podświetlony wiersz (bez strzałek pierwszy).
- Wybrany utwór staje na środku listy. Na telefonie widać to po „Wróć do listy".
- W Edycjach otwiera się ostatni Top, w którym był.
- W Rankingach zostaje włączony ranking z filtrami, a wykonawca, kraj lub album się rozwija. Podpowiedzi pokazują miejsce w tym rankingu albo „poza rankingiem"; wtedy otwiera się sama karta. W Dekadach nie ma listy piosenek, więc też otwiera się sama karta.

### Co strona pamięta
| Co | Gdzie | Jak długo |
|---|---|---|
| Motyw, język, pierwsza wizyta, ukryte zaproszenie do przewodnika | `localStorage` przeglądarki, osobno dla każdego adresu | Do wyczyszczenia danych |
| Widok albo karta utworu | Końcówka adresu, np. `#lacznie-ranking` | Dopóki jest w adresie |
| Filtry i wybrany rok | Pamięć otwartej karty | Do odświeżenia |

Nic z tego nie trafia na serwer. Pismo ładuje się z Google Fonts przy każdym wejściu. Odtwarzacz Apple łączy się z Apple dopiero po kliknięciu ▶.

### 6. Top na żywo
```
forum LP3 (co 15 min) ─┐
wyniki radia (JSON)  ──┼─► do_akceptacji.csv ─► autor ─► zatwierdzone.csv ─► budowa ─► publikacja
wklejona lista       ──┘
```
- **Źródło 2.01 (D84):** posty radia na profilu facebook.com/TopRadia357, bez komentarzy. Zaczynają się od miejsca 316; miejsc 317-357 na razie nie mamy. Partia 316-183 (stan na 2.01, 12:00) zaakceptowana przez autora i opublikowana 2.01. Następne najpierw w drafcie, na stronie po akceptacji.
- **Rytm (D54):** do końca 1.01 link pokazuje 5. Top, a tryb na żywo ćwiczymy lokalnie. Od nocy z 1 na 2.01 lub 2.01 rano partie po 10-50 miejsc, każda po akceptacji autora. W sobotę wieczorem decyzja, czy w niedzielę aktualizować częściej.
- Strona startowa zostaje na topie za 2025, a przycisk „Na żywo" prowadzi do 2026.
- Na żywo działają lista edycji, nowości, powroty, skoki, wykres i „W innych latach". Rankingi, Dekady i trzy ostatnie lata na karcie liczą się bez 2026.
- Utwór spoza bazy ma kartę bez albumu, a rok tylko wtedy, gdy autor go wpisał.
- Gdy edycja za 2026 trafi do bazy (wersja 1.5), tryb na żywo sam znika.

**Próba z 28.12 na wątku o 5. Topie:** znalezione wszystkie 310 miejsc, które podało forum: 296 pewnych bez błędu i 14 do sprawdzenia przez autora. Do tego 18 fałszywych wierszy z tabeli skoków, wszystkie oznaczone „PODEJRZANE". Miejsc 311-357 forum rok temu nie podało.

## 3d. Wersje 1.4 i 1.5
**1.4, poprawki po 1.3** (gotowa 31.12, tag `v1.4.0`):
- „Trójka" i „357" nad swoją częścią wykresu, w kolorach swoich linii.
- „Obu rozgłośni" zamiast „obu radiów" w instrukcji.

**1.5, styczeń:**
1. Po 3.01.2027, 22:00: import edycji za 2026 i porównanie z listą na żywo.
2. Edycja za 2026 w rankingach, na karcie utworu i na stronie startowej.
3. Nowe utwory: kraj, album i nagranie w Apple Music.
4. Przewodnik sprawdzony od nowa, bo zmienią się liczby i trasa.

## 3e. Później
Inne topy Radia 357 (polskie, metalowe, topy zespołów) jako osobne zakładki, bez doliczania do Łącznie.

## 4. Kolejność dalszego rozwoju
1. **Trójka, 27 edycji (1983, 1994-2019):** gotowe w wersji 1.0.
2. **Power BI i edycja za 2026:** styczeń.
3. **Albumy i kraje:** gotowe w 1.1. Potem **gatunki**. Wytwórnie: niepewne.
4. **Rozdzielanie duetów** na osobnych wykonawców.

**Poza projektem:** podział na solistów i zespoły, długość utworu; konta użytkowników, własne pliki z muzyką (prawa autorskie; jest link do YouTube i osadzony odtwarzacz Apple).

### Trójka: źródła
| Lata | Źródło |
|---|---|
| 1983, 1994-2017 | Archiwum audycji Marka Niedźwieckiego (lpmn.pl), kopia w Internet Archive |
| 2018, 2019 | Artykuły z wynikami na stronie Trójki |
| Kontrola | Wikipedia: 2657 z 2704 wpisów zgodnych, połowa różnic to jeden błąd w wierszu „Smells Like Teen Spirit" |

- Każda edycja ma komplet miejsc. Powtórzone miejsca w 1983 i 2001-2006 to prawdziwe remisy.
- 1983 to top 85 z remisami (132 utwory).
- Od 2021 w topie nie ma piosenek po polsku, a w Trójce były. W zestawieniu łącznym zbierają punkty tylko z Trójki i strona to pisze. Filtr „Polscy wykonawcy" wybiera według kraju wykonawcy, nie języka, więc obejmuje też anglojęzyczne piosenki Basi z Radia 357.

### Trzy zakładki
**Radio 357**, **Trójka** i **Łącznie**, każda z rankingami. Edycje mają Radio 357 i Trójka, na wspólnej osi lat (D33).

### Dopasowanie nazw Trójka-357
- Nazwę, wykonawcę i rok podaje Radio 357. Dla utworów znanych tylko z Trójki: archiwum LPMN.
- 182 utwory są wspólne dla obu radiów (171 dopasowanych automatycznie, 11 ręcznie), 178 jest tylko w Trójce.
- Różne nagrania to różne utwory, np. „Layla" Derek And The Dominos i „Layla (Unplugged)" Erica Claptona.

### Punktacja łączna: dwa widoki
Zasada: to samo miejsce daje tyle samo punktów na każdej liście, niezależnie od jej długości.

| Widok | Punkty za miejsce | Co premiuje |
|---|---|---|
| **Najwyżej oceniane** (domyślny) | `101 - miejsce`, poniżej setki 0 | Wysokie miejsca |
| **Stale obecne** (przełącznik) | `358 - miejsce` | Liczbę edycji, w których utwór był na liście |

- W „Stale obecne" między 1. a 100. miejscem jest tylko 28% różnicy, więc o wyniku decyduje głównie obecność (korelacja z liczbą edycji 0,99).
- Miejsca 101-357 znamy w komplecie tylko dla Radia 357. W „Najwyżej oceniane" widać je w historii utworu, ale nie dają punktów.
- Zakładka Radio 357 używa `358 - miejsce`, zakładka Trójka `101 - miejsce`, także dla roku 1983 z 85 miejscami.
- Odrzucone: procent długości listy, bo setne miejsce dawało 72 punkty w 357, a w Trójce 1.
- Archiwum LPMN ma dłuższe listy dla lat 2008-2017. Możliwe wzbogacenie historii utworów, bez wpływu na punkty.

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
Publiczny JSON strony wyników → import w Pythonie → PostgreSQL → strona, a w styczniu także Power BI.

| Decyzja | Dlaczego | Alternatywa i koszt wyboru |
|---|---|---|
| Czytamy JSON, nie HTML | Strona wczytuje listę JavaScriptem, więc w samym HTML-u jej nie ma. JSON ma osobne pola na wykonawcę, tytuł i rok | Selenium: wolniejsze i bardziej kruche. Tracimy ćwiczenie z parsowania HTML |
| Nowy moduł importu, stary scraper w `archiwum/` | Zmienia się źródło i sposób odczytu | Przeróbka starego pliku: mniej plików, ale miesza dwa podejścia |
| Identyfikator utworu z radia jako klucz w `dim_songs` | Różne utwory mogą mieć ten sam tytuł, np. „One" U2 i Metalliki | Klucz wykonawca + tytuł: psuje się przy zmianie pisowni |
| Dekada liczona w bazie | Jedna definicja dla obu wersji raportu | Liczenie osobno w Power BI i na stronie: ryzyko różnic |
| PBIP zamiast PBIX | Model i miary są tekstem w Gicie | PBIX: jeden plik, ale bez czytelnej historii zmian |
| Artefakt dla testerów i własna strona z jednego szablonu | Artefakt działa od razu, a własna strona ma czytelny adres i odtwarzacz Apple | Tylko artefakt: bez odtwarzacza; tylko strona: testerzy tracą znany link |

## 7. Kryteria ukończenia
**Dane**
- [x] 5 × 357 miejsc bez luk i powtórzeń; 471 utworów, każdy z wykonawcą i rokiem.
- [x] Drugi import nie dodaje ani jednego wiersza.
- [x] Instalacja od zera działa: `requirements.txt` i `schema.sql`.
- [x] Hasło do bazy nie pojawia się w logach ani w repo.

**Strona**
- [ ] Własna strona otwiera się na telefonie bez logowania, a odtwarzacz Apple gra (29.12 sprawdzone w przeglądarce o szerokości telefonu; prawdziwy telefon czeka).
- [ ] Osoba nietechniczna znajduje historię wybranej piosenki bez pomocy (do sprawdzenia z kimś z rodziny).
- [x] Strona ma dopisek o źródle danych i o tym, że jest nieoficjalna.

**Power BI (styczeń)**
- [ ] Raport odświeża się z lokalnej bazy.
- [ ] Top 10, suma punktów i liczba utworów są identyczne w SQL, na stronie i w Power BI.

## 8. Co dalej
| Kiedy | Claude | Autor |
|---|---|---|
| 29.12 wieczorem | Projekt na hostingu i próbna wysyłka, po zgodzie autora | Konto, nazwa adresu, logowanie, test na telefonie |
| Do 31.12 | Poprawki po testach | Dalsze testy obu wersji |
| 1-3.01 | Pomoc przy skrypcie | Link do wątku na forum, akceptacja list |
| Po 3.01, 22:00 | Wersja 1.5: import edycji za 2026 i odświeżenie strony | Sprawdzenie wyników |
| Styczeń | Model i miary Power BI | Układ raportu Power BI |

### Co autor robi sam w Power BI Desktop
1. Tworzy projekt `.pbip` w folderze `powerbi/` (zrobione 27.12).
2. Łączy się z lokalnym PostgreSQL i wpisuje hasło do bazy.
3. Zamyka Desktop tylko wtedy, gdy Claude edytuje pliki w `powerbi/`, i otwiera go po zmianach.
4. Układa wizualizacje i odświeża dane.

## 9. Ryzyka
| Ryzyko | Co robimy |
|---|---|
| Radio zmieni lub wyłączy publiczny JSON | Zapisujemy surowe odpowiedzi lokalnie przy pierwszym imporcie |
| Link trafi dalej, niż planowano | Na stronie są tylko publiczne wyniki, bez danych osobowych |
| Forum nie założy wątku albo zmieni format | Lista wklejona do pliku, dalej to samo |
| Zepsuta lub stara strona trafi do sieci | Skrypt sprawdza dane, listę Apple, składnię kodu i zgodność z zatwierdzoną listą przed wysyłką; przy błędzie zostaje poprzednia wersja |
| Apple zmieni odtwarzacz albo usunie nagranie | ▶ przestaje grać tylko przy tym utworze; w liście wystarczy wyczyścić adres i wraca YouTube |
| Zmiana psuje dane | Kopia bazy z 27.12 sprawdzona próbnym odtworzeniem |
