# Decyzje

Dziennik ważnych decyzji: co wybraliśmy, dlaczego i co odpadło. Szczegółowe zasady są w [PRD](PRD.md), pojęcia w [słowniku](glossary.md). Nowe decyzje dopisujemy na końcu; zmienionej nie kasujemy, tylko oznaczamy, co ją zastąpiło.

| Nr | Data | Decyzja | Dlaczego | Odrzucone |
|---|---|---|---|---|
| D01 | 2026-12-27 | Tylko główny „N. Top Radia 357", bez topów tematycznych (do ponownej oceny w 1.3, patrz D41) | Temat projektu to Top Wszech Czasów | Polski Top, Metal Top, topy zespołów |
| D02 | 2026-12-27 | Rok edycji to rok, za który jest top | Emisja wypada zwykle 1 stycznia następnego roku | Rok emisji |
| D03 | 2026-12-27 | Dane z publicznego JSON-a radia | Osobne pola na wykonawcę, tytuł i rok; stary adres HTML wygasł | Scraping HTML, Selenium |
| D04 | 2026-12-27 | Bez Spotify | Radio podaje wykonawcę i rok wydania | Spotify API, MusicBrainz |
| D05 | 2026-12-27 | Wykonawca dokładnie tak, jak podaje radio | Prostota; duety to osobne pozycje | Dzielenie duetów (możliwe później) |
| D06 | 2026-12-27 | Utwór to tytuł i wykonawca, kluczem jest identyfikator z radia | „One" U2 i „One" Metalliki to dwa utwory | Łączenie po tytule |
| D07 | 2026-12-27 | Trójka z archiwum lpmn.pl i strony Trójki, Wikipedia tylko do kontroli | Archiwum nie ma luk i podaje rok oraz album | Wikipedia jako główne źródło |
| D08 | 2026-12-27 | To samo miejsce daje tyle samo punktów na każdej liście | Setne miejsce nie jest gorsze przez to, że lista jest krótsza | Punkty jako procent długości listy |
| D09 | 2026-12-27 | Łącznie ma dwa widoki: „Najwyżej oceniane" (domyślny) i „Stale obecne" | Skala 100 premiuje miejsca, skala 357 obecność | Jeden kompromisowy wzór |
| D10 | 2026-12-27 | Strona dla rodziny jako jeden plik HTML udostępniany linkiem (hosting: patrz D48) | Działa na telefonie bez instalacji i hostingu | .exe, załącznik HTML |
| D11 | 2026-12-27 | Strona nie zależy od Power BI, Power BI w styczniu | Strona ma termin 1 stycznia | Budowa obu naraz |
| D12 | 2026-12-27 | Kolory: 357 pomarańczowy, Trójka różowy, Łącznie fioletowy, tło grafitowe | Skojarzenia z radiami | Pierwsza wersja, granatowa |
| D13 | 2026-12-27 | Oś miejsc na wykresie dopasowuje się do utworu | Widać zmiany; tracimy porównanie wykresów na oko | Stała oś 1-357 |
| D14 | 2026-12-27 | Strona główna to edycja za 2025 | Najczęstsze pytanie podczas audycji: jak było rok temu | Start od rankingu |
| D15 | 2026-12-27 | Nieaktualne pliki trafiają do `archiwum/` | Autor nie chce trwałego usuwania | Kasowanie |
| D16 | 2026-12-27 | Wersja 1.0 bez PDF-a | Strona działa na telefonie, więc zapas nie jest dziś potrzebny | PDF w wersji 1.0 |
| D17 | 2026-12-27 | Przycisk „i" obok wyszukiwarki otwiera zasady, źródła i kontakt do autora | Stopka jest pod długą listą i prawie nikt do niej nie dotrze | Sama stopka |
| D18 | 2026-12-27 | Zasady pracy i pilnowanie dokumentacji są w `CLAUDE.md` | Każda nowa sesja wczytuje ten plik sama | Przypominanie w każdym prompcie |
| D19 | 2026-12-27 | Wersja 1.0 zostaje pod starym linkiem, a 1.1 ma własny link i branch `wersja-1.1` | Autor porównuje obie wersje na telefonie i komputerze | Nadpisanie strony 1.0 |
| D20 | 2026-12-27 | Trzy poziomy zakładek: radio, Rankingi albo Edycje, widok | Miejsce na kraje, albumy i kolejne widoki | Jeden rząd zakładek |
| D21 | 2026-12-27 | Nowości, powroty i skoki to osobne widoki w Edycjach | Lista edycji nie jest przeładowana | Podsumowanie nad listą |
| D22 | 2026-12-27 | Wiek utworu tylko na jego karcie | Ciekawostka przy roku wydania, bez nowego widoku | Osobny ranking wieku |
| D23 | 2026-12-27 | Bez podziału na solistów i zespoły oraz bez długości utworu | Autora to nie interesuje | Atrybuty z Wikidata i iTunes |
| D24 | 2026-12-27 | Kraj to miejsce powstania zespołu lub rozwoju kariery | Zgodne z tym, jak słuchacz kojarzy wykonawcę | Kraj urodzenia lub obywatelstwo |
| D25 | 2026-12-27 | Album to pierwszy studyjny z danym utworem, „singiel" to ostateczność; poprawiamy też obecne albumy | Prawie każdy przebój był singlem, więc to nic nie mówi | Pierwsze wydawnictwo z utworem |
| D26 | 2026-12-27 | Brak gotowych krajów lub albumów nie wstrzymuje publikacji 1.1 | Termin 1 stycznia jest ważniejszy | Czekanie na komplet |
| D27 | 2026-12-28 | Lata zawsze od lewej do prawej, najnowszy top jest największy; przy miejscach w lewo jest wyższe | Jeden kierunek w karcie, na wykresie i przy strzałkach | Najnowszy rok z lewej, jak w 1.0 |
| D28 | 2026-12-28 | Nawigacja edycji jest przypięta; na telefonie zastępuje tytuł listy | Rok i miejsce zmienia się bez powrotu na górę, a na ekranie mieści się prawie tyle samo miejsc | Dodatkowy rząd na telefonie |
| D29 | 2026-12-28 | Wiek utworu liczymy względem najnowszego topu (zastąpiona przez D30) | Jedna zasada dla wszystkich utworów, uzupełnia D22 | Ostatni top, w którym był utwór |
| D30 | 2026-12-28 | Wiek utworu liczymy na 2027 | Strona będzie używana 1-3.01.2027 | Najnowszy top (D29, zastąpiona przez D30) |
| D31 | 2026-12-28 | Na telefonie karta utworu to osobny ekran po wybraniu piosenki | Strona startowa od razu pokazuje listę | Karta nad listą, jak w 1.0 |
| D32 | 2026-12-28 | Przewodnik zaczyna się od przycisku, ma 13-14 kroków i pokazuje wyszukiwarkę | Dłuższej trasy mało kto dokończy, a wyszukiwarka jest najważniejsza podczas audycji | Trasa z 14-15 kliknięć, automatyczny start |
| D33 | 2026-12-28 | Edycje obu radiów to jedna oś lat, a kolor idzie za rokiem; Łącznie ma tylko rankingi | Strzałką przechodzi się od 2025 do 1983 bez zmiany zakładki | Osobne osie Radia 357, Trójki i fioletowe Łącznie |
| D34 | 2026-12-28 | Sprawdzone kraje i albumy leżą w `db/korekty/*.csv`, a import Trójki uzupełnia tylko puste albumy | Poprawki autora przetrwają ponowny import i są w historii Gita | Poprawki tylko w bazie |
| D35 | 2026-12-28 | Ranking albumów obejmuje płyty z co najmniej dwiema piosenkami, bez singli | Jedna piosenka to ranking piosenek, nie płyt | Wszystkie albumy; średnia punktów |
| D36 | 2026-12-28 | Wskazanie w przewodniku jest limonkowe, z falami i dłonią, niezależnie od koloru radia | Obwoluta w kolorze strony wyglądała jak ozdoba, a nie polecenie | Kolor radia; czerwony, zbyt bliski różowemu i pomarańczowemu |
| D37 | 2026-12-28 | Jasny motyw używa ciemniejszych odcieni akcentów dla cyfr, linii i napisów, a wypełnienia zostają bez zmian; domyślny jest ciemny | Oryginalne kolory na bieli mają kontrast 2,6-2,8, a nowe co najmniej 5,0 (na szarym panelu co najmniej 4,5) | Te same kolory wszędzie, nieczytelne; motyw według ustawień telefonu |
| D38 | 2026-12-28 | Dwa języki w jednym pliku: każdy napis stoi w kodzie obok tłumaczenia, `T(polski, angielski)` | Jeden link, przełączanie bez przeładowania, tłumaczenie trudno przeoczyć | Osobna strona angielska; tłumacz przeglądarki |
| D39 | 2026-12-28 | Przewodnik idzie zawsze na ciemnym tle, a teksty „O stronie" są w pierwszej osobie | Decyzja autora: to projekt jednej osoby | Przewodnik w obu motywach; liczba mnoga |
| D40 | 2026-12-28 | Okno „O stronie" otwiera się samo raz, przy pierwszym wejściu; przewodnik nadal startuje tylko z przycisku | Nowa osoba od razu wie, co to za strona i gdzie jest przewodnik | Okno tylko pod przyciskiem „i" |
| D41 | 2026-12-28 | (tryb na żywo: patrz D49) Kolejność wersji: 1.1 zamknięta, 1.2 z poprawkami po testach, 1.3 w styczniu z edycją za 2026 i ewentualnie innymi topami 357 | Pusta edycja przed emisją zaburzałaby wygląd, a wyniki będą dopiero 3.01.2027 | Kod na edycję za 2026 w wersji 1.1 |
| D42 | 2026-12-28 | Filtr nazywa się „Polscy wykonawcy", bo wybiera według kraju, nie języka | Basia śpiewa po angielsku i ma dwa utwory w Radiu 357 | „Tylko polskie" |
| D43 | 2026-12-28 | `powerbi/` jest do stycznia całe w `.gitignore` | Jedno `git add .` dodałoby prywatne pliki do publicznego repo | Sam zapis w zasadach |
| D44 | 2026-12-28 | (część o strażniku zastąpiona przez D56) Dużą wersję zaczyna skill `architekt`, zamyka skill `wydanie`, a strażnik działa też po zmianach w danych | Lekcje z 1.1: stare statusy, późne zmiany całości, kontrola dopiero na końcu | Osobny subagent do testów; dotyku i zagubienia nie oceni |
| D45 | 2026-12-28 | Zmiana miejsca ma kolor: zielony w górę, czerwony w dół, brązowy bez zmian; strzałka i liczba zostają | Uwaga testerki; kolor nie może być jedyną informacją | Pomarańczowy „bez zmian", bo to kolor Radia 357 |
| D46 | 2026-12-28 | Tylko edycja 1983 jest czerwona zamiast różowej, także jej kropka na wykresie; strona tego nie opisuje | Easter egg dla testerki: dawna Trójka była czerwona | Czerwony dla wszystkich dawnych lat, bo nie znamy daty zmiany koloru |
| D47 | 2026-12-28 | Stały test klikania w repo: Playwright na Edge zainstalowanym w Windows, 360 px i komputer | Skrypty do klikania ginęły razem z rozmową | Selenium; osobna przeglądarka do pobrania |
| D48 | 2026-12-28 | (zawieszona w D53, wraca w D77; hosting do potwierdzenia) Publiczny adres na Cloudflare Pages, zapas na GitHub Pages (branch `gh-pages`); zmienia D10, bo artefakt zostaje na 1.1 | 0 zł, ruch bez limitu, darmowe statystyki; strona to jeden plik | Netlify: ok. 20 publikacji miesięcznie, potem strona znika. Hostinger: 575,52 zł z góry za 48 miesięcy, bez korzyści dla jednego pliku |
| D49 | 2026-12-28 | 6. Top pokazujemy w trakcie emisji, ale każdą listę zatwierdza autor; częściowo zmienia D41 | JSON radia wychodzi dopiero 3.01 o 22:00, a forum miesza miejsca z tabelą skoków | Pełny automat; automatyczne czytanie Facebooka |
| D50 | 2026-12-28 | Miejsca na żywo leżą w `data/top6/`, nie w bazie; rankingi ich nie liczą | Niepełny top fałszowałby sumy, a import wymaga kompletu 357 miejsc | Osobny stan „w trakcie" w bazie |
| D51 | 2026-12-28 | „Pewny" jest tylko dokładny zapis, przy miejscu i utworze, które padły pierwszy raz | W próbie na 5. Topie prostsza reguła dała 16 błędnych „pewnych", ta zero | Automatyczne przyjmowanie podobnych nazw |
| D52 | 2026-12-28 | Widok „Jeszcze nie zabrzmiały" pojawia się od 50. miejsca w dół | Wcześniej lista byłaby prawie całym topem | Widok od pierwszego dnia |
| D53 | 2026-12-28 | (zastąpiona przez D77) Własna strona czeka na decyzję autora; do tego czasu używamy artefaktów. Zawiesza D48 | Autor chce spokojnie porównać opcje, a artefakt 1.1 jest już publiczny | Publikacja przed 1.01 jako warunek zamknięcia 1.2 |
| D54 | 2026-12-28 | Do końca 1.01 link pokazuje 5. Top. Pierwsze miejsca za 2026 wchodzą w nocy z 1 na 2.01 albo 2.01 rano, potem partiami po 10-50 | Mniejsze ryzyko; pierwszego dnia ćwiczymy lokalnie. Niedzielny rytm zależy od zainteresowania | Aktualizacja od pierwszej godziny |
| D55 | 2026-12-28 | Strona 1.1 dostaje poprawki testerów pod tym samym linkiem, a 1.2 ma osobny szkic | Testerzy widzą zmiany bez nowego linku | Zamrożenie strony 1.1 |
| D56 | 2026-12-28 | Strażnik to wyjątek: tylko przy ryzyku dla prawdziwej bazy, haseł lub dostępu albo przy dużej wersji z nowym mechanizmem, zawsze po zgodzie autora | Projekt hobbystyczny, bez cudzych danych; kontrola kosztuje czas i tokeny | Strażnik przed każdym pushem i po każdej zmianie w danych |
| D57 | 2026-12-28 | Strona nazywa się „Top Topów Wszech Czasów" | Własna nazwa, mniej udaje oficjalną audycję | „Top Wszech Czasów", „3top57" |
| D58 | 2026-12-28 | Lata na wykresie to dwie cyfry: 83, 94 i dalej równo co 2 lata, na telefonie co 3 | Więcej lat w równym rytmie, bez nachodzenia napisów | Pełne lata w nierównych odstępach |
| D59 | 2026-12-28 | Nazwisko i e-mail autora pokazuje dopiero przycisk „Pokaż dane"; w kodzie strony nie ma ich otwartym tekstem | Odsiewa najprostsze boty, a kontakt dla rekruterów zostaje | Otwarty adres; formularz, bo artefakt blokuje wysyłkę |
| D60 | 2026-12-28 | Strona 1.1 dostaje też nazwę, oś lat i „Pokaż dane". Tryb na żywo zostaje tylko w szkicu 1.2 | Testerzy widzą to samo, co wejdzie na Top | Osobny wygląd 1.1 i 1.2 |
| D61 | 2026-12-29 | (import edycji za 2026: patrz D76) Wersja 1.2 to strona bez 6. Topu; 6. Top, razem z importem edycji za 2026, to 1.3 w osobnej gałęzi. Zmienia D41 i D60 | Testerzy i GitHub dostają sprawdzoną całość, a nad 6. Topem pracujemy dalej | Jedna wersja z trybem na żywo |
| D62 | 2026-12-29 | Udostępniony link jest stałym draftem dla testerów, o nazwie z numerem, np. `TopTopów_draft_v1.2` | Numer w nazwie mówi, którą wersję ktoś ogląda, a link się nie zmienia | Nowy link przy każdej wersji |
| D63 | 2026-12-29 | „Top" piszemy na stronie wielką literą w każdej odmianie; po angielsku zostaje „chart" i „the top hundred" | To nazwa własna; test pilnuje pisowni | Wielka litera tylko w pełnej nazwie |
| D64 | 2026-12-29 | Logo: duże „Top Topów" i mniejsze „Wszech Czasów" kursywą | Mocniejsza nazwa własna; kursywa jest już przy wykonawcach i mieści się na telefonie | Nawias: szerszy i cięższy |
| D65 | 2026-12-29 | Odsłuch badamy w osobnej gałęzi `proba-odsluch`, bez numeru wersji; numer dostanie dopiero, gdy autor go przyjmie | Nie wiadomo, czy wejdzie, a 1.2 i 1.3 mają zostać stabilne | Wersja 1.4 z góry |
| D66 | 2026-12-29 | ▶ na karcie utworu prowadzi do wyszukiwania w YouTube, w nowej karcie | Prośba testerki; działa od razu dla wszystkich utworów, także w artefakcie, i nie trzymamy u siebie muzyki | Filmy wybrane na stałe: 649 do sprawdzenia; odtwarzacz Apple: nie działa w artefakcie |
| D67 | 2026-12-29 | Limonkowa obwoluta na „Pokaż mi, jak to działa" tylko przy pierwszym wejściu | Zachęca do przewodnika, a potem nie przeszkadza | Obwoluta zawsze |
| D68 | 2026-12-29 | Na własnej stronie ▶ otwiera odtwarzacz Apple Music, w artefakcie zostaje YouTube. Uzupełnia D66, kończy próbę z D65 | Autorowi podoba się słuchanie bez wychodzenia ze strony; artefakt blokuje obce odtwarzacze | YouTube wszędzie |
| D69 | 2026-12-29 | Obie wersje powstają jednym poleceniem z jednego szablonu, a test sprawdza, że poza ▶, tytułem i opisem są identyczne | Dwa osobne pliki szybko by się rozjechały | Osobne szablony |
| D70 | 2026-12-29 | 6. Top jest w kodzie, ale ukryty; do 1.01 w jego miejscu świeci zapowiedź „6. Top już 1 stycznia 2027" | Pierwsza zatwierdzona lista włącza tryb na żywo bez zmian w kodzie | Pusta edycja 2026; osobna gałąź do końca Topu |
| D71 | 2026-12-29 | (w Rankingach zastąpiona przez D73) Wybór z wyszukiwarki zawsze otwiera ostatni Top utworu, także z widoku rankingu lub starszej edycji | Zgadza się z podpowiedzią, która pokazuje miejsce i rok tego Topu | Zostawanie w oglądanej edycji |
| D72 | 2026-12-29 | (w sprawie „Białej flagi" zastąpiona przez D74) „Biała flaga" ma ▶ do YouTube, a przesłuchana lista Apple nie zmienia się przy kolejnym dopasowaniu | W Apple są tylko remix i koncerty; autor odrzucił remix i sprawdził resztę | Wersja koncertowa; ponowne dopasowanie całości |
| D73 | 2026-12-29 | Wyszukiwarka działa w obrębie zakładki: w Edycjach otwiera ostatni Top utworu, w Rankingach zostaje włączony ranking z filtrami i przewija do utworu | Autor nie chce tracić widoku, w którym szuka | Zawsze ostatni Top (D71) |
| D74 | 2026-12-29 | „Biała flaga" w odtwarzaczu Apple to koncert z płyty „Koncerty w Trójce" | Dla autora koncert jest lepszy niż wyjście do YouTube, remix odpada | YouTube (D72); koncert z reedycji 2011 |
| D75 | 2026-12-29 | (kolejność zmienia D83) Zmiany na stronie trafiają od razu także do publicznego draftu | Autor chce mieć obie wersje równolegle | Osobna zgoda na każdą zmianę draftu |
| D76 | 2026-12-29 | (numer importu zastąpiony przez D82) Wersja 1.3 zamyka się przed 6. Topem, z trybem na żywo ukrytym w kodzie. Import edycji za 2026 to 1.4 w styczniu. Zmienia D61 | Na Top idzie sprawdzona i oznaczona całość, a pełne wyniki będą dopiero 3.01 o 22:00 | 1.3 otwarta do stycznia |
| D77 | 2026-12-29 | Własna strona powstaje; zakładamy ją razem z autorem, zaczynając 29.12 wieczorem. Zastępuje D53 | Autor chce mieć stronę online z odtwarzaczem Apple jeszcze przed Topem | Sam artefakt, bez odtwarzacza |
| D78 | 2026-12-29 | Pod „Pokaż dane" jest też link do LinkedIn, w nowej karcie; w kodzie zapisany tak jak e-mail. Uzupełnia D59 | Naturalna droga kontaktu dla rekruterów | Otwarty link, z którego bot odczyta nazwisko |
| D79 | 2026-12-29 | Strona działa pod `toptopow.pages.dev`, na klasycznym Cloudflare Pages, plan darmowy. Domyka D77 | Krótki adres, wejścia bez limitu, gotowy skrypt | Workers: polecane przez Cloudflare dla nowych stron, ale z dłuższym adresem `nazwa.konto.workers.dev` |
| D80 | 2026-12-30 | Odwiedziny liczy Cloudflare Web Analytics, tylko na `toptopow.pages.dev`. Sekcja „Prywatność" w „O stronie" jest taka sama na stronie i w drafcie | Za darmo, bez cookies i bez zapisu w przeglądarce; licznik dokłada Cloudflare, więc w kodzie strony nic nie przybywa | Google Analytics: cookies i baner zgody. Bez statystyk: autor nie wie, czy ktoś zagląda |
| D81 | 2026-12-31 | Nad wykresem „Trójka" i „357" stoją na środku swoich lat, w kolorach swoich linii. W instrukcji „obu rozgłośni" zamiast „obu radiów" | Podpisy przy prawej krawędzi, w szarym kolorze, nie mówiły, czego dotyczą | Osobna legenda pod wykresem: zajmuje miejsce na telefonie |
| D82 | 2026-12-31 | Poprawki po wydaniu 1.3 dostają numer 1.4, a import edycji za 2026 przechodzi do 1.5. Zmienia D76 | 1.3 jest już na GitHubie i ma zostać taka, jaka jest | Dopisywanie drobnych poprawek do 1.3 |
| D83 | 2026-12-31 | Draft testerów pokazuje wersję w pracy i jest nadpisywany pod stałym linkiem. Po akceptacji autora push na GitHub oznacza też publikację na stronie, więc `main` i strona są równe. Zmienia D75 | Autor ogląda zmianę, zanim zobaczą ją wszyscy, i pilnuje dwóch miejsc, a nie czterech | Osobny prywatny artefakt do podglądu: mylił wersje |
| D84 | 2027-01-02 | Miejsca 6. Topu bierzemy z postów radia na Facebooku. Lista wstępna (316-183, stan na 2.01, 12:00) trafia do draftu 1.5 przed akceptacją autora, a na stronę dopiero po niej | Posty publikuje samo radio, w stałym formacie i z rokiem; autor chce widzieć wyniki od razu w drafcie | Forum LP3: piszą różne osoby; czekanie na pełne wyniki 3.01 o 22:00 |
