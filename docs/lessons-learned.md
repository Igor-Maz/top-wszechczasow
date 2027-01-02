# Lessons learned

Notatki robocze do retro (etap 5).

## 2026-12-27: etapy 1-2

- **Dokumentacja opisywała plan, nie stan.** `project_summary.md` mówi „scraper do zrobienia", a dane były w bazie od 5 lutego. Wniosek: stan sprawdzać w bazie i kodzie, status w dokumentacji aktualizować razem ze zmianą.
- **Źródło zniknęło bez ostrzeżenia.** Adresy `wyniki.radio357.pl/top/x` przekierowują z kodem 200, więc samo `raise_for_status()` nic nie wykryło. Wniosek: sprawdzać treść i liczbę rekordów, zapisywać surową odpowiedź źródła.
- **Test bez asercji daje fałszywy sukces.** `test_scraper.py` znalazł 0 wpisów i wypisał „SUCCESS".
- **Najpierw szukać danych strukturalnych.** Publiczny JSON ma osobno wykonawcę i rok wydania, więc Spotify nie jest potrzebne w MVP.
- **Zmiana w bazie poza repo.** Klucz `uq_song_notowanie_pozycja` istnieje w bazie, ale nie w `db/schema.sql`.
- **`requirements.txt` rozjechał się z venv.** Przypięty `psycopg2-binary` 2.9.9 nie ma gotowej paczki dla Pythona 3.14.
- **Błąd Claude:** jedna komenda zawisła na 2 minuty, bo czekała na wejście. Wniosek: krótkie limity czasu przy skryptach diagnostycznych.
- **Co zadziałało:** kopia bazy sprawdzona próbnym odtworzeniem, zanim cokolwiek się zmieniło.
- **Błąd Claude: wyjście poza folder projektu.** Szukając plików Power BI, przeszukał inne foldery i zajrzał do sąsiedniej kopii projektu bez pytania. Wniosek: najpierw pytać, podając miejsca i cel.
- **Rok edycji = rok, za który jest top, nie rok emisji.** Edycja nr 5 to 2025, nr 6 to 2026. Dane w bazie są poprawne, błędna była propozycja etykiet z rokiem emisji.
- **Hasło w logach scrapera** (`radio357.py`, linia 183) wykryło zwykłe czytanie kodu. Do rozważenia w retro: czy wystarczy checklista, czy potrzebny osobny walidator.
- **Pytanie o cel narzędzia przyszło późno.** Dopiero po PRD wyszło, że strona i Power BI to niezależne produkty. Wniosek: na początku wyjaśnić, co od czego zależy.
- **Źródło Trójki okazało się lepsze, niż zakładaliśmy.** „Straszny mess" to jedna strona z miejscami dla wszystkich 27 edycji. Wniosek: sprawdzić źródło, zanim trafi na listę „za trudne".

## 2026-12-27: etap 4, baza i import

- **Próba generalna na kopii się opłaca.** Migracja i import przeszły najpierw na odtworzonej bazie; na właściwej dały identyczną sumę kontrolną.
- **Migracja i `schema.sql` muszą dawać ten sam wynik.** Sprawdzone porównaniem dwóch baz, nie na oko.
- **Niezależna kontrola danych:** „ile razy w topie" policzone z bazy zgadza się z radiem we wszystkich 1785 wpisach.
- **Błąd znaleziony po drodze:** widok `vw_artist_ranking` nazywał średnią na wpis „średnią na rok".
- **Archiwum zamiast usuwania.** Nieaktualne pliki trafiają do `archiwum/` z opisem, co je zastąpiło.
- **Hipotezy o danych sprawdzać na danych.** „Satisfaction" rzadko widać na Wikipedii, bo w 357 zajmuje miejsca 176-282, a tabela kończy się na setnym. Dopiski „Live at Wembley" i „Unplugged" podaje samo radio.
- **Punktację porównywać na liczbach.** Proporcja wyglądała sprawiedliwie, a dawała pięciu edycjom 357 aż 40% wszystkich punktów.

## 2026-12-27: import Trójki

- **Szukać źródła pierwotnego.** Wikipedia miała systematyczny błąd (Metallica i Nirvana na tym samym miejscu w prawie każdym roku). Jej przypisy prowadziły do pełnego archiwum bez luk, z rokiem i albumem.
- **Drugie źródło jako kontrola.** Dwa niezależne zestawienia zgadzają się w 98% wpisów, a różnice da się wyjaśnić.
- **Porównanie dwóch baz wykryło stary błąd kodowania** („TrĂłjkowy") z pierwszego wczytania `schema.sql`. Pliki SQL ustawiają teraz UTF-8 same.
- **Zastrzeżenie Claude do punktacji było słuszne w teorii, mało ważne w praktyce.** Policzenie obu wariantów rozstrzygnęło sprawę szybciej niż dyskusja.

## 2026-12-27: punktacja i pierwsza wersja strony

- **Zastrzeżenia trzeba stawiać wyraźnie i nie wycofywać ich bez nowych danych.** Claude dwa razy ustąpił przy punktacji, choć miał rację co do wady wzoru. Autor musiał sam o to upomnieć.
- **Konkretny przykład przekonuje szybciej niż wzór:** „Light My Fire" (najlepiej 32. miejsce) przed „Again" (3. miejsce).
- **Dwa uczciwe kryteria zamiast jednego kompromisu:** przełącznik „Najwyżej oceniane" / „Stale obecne" to pomysł autora.
- **Strona sprawdzona osobnym SQL-em:** liczba utworów, suma punktów i kolejność zgodne we wszystkich rankingach i edycjach.

## 2026-12-27: druga wersja wyglądu

- **O kolory i klimat trzeba zapytać przed budową.** Claude sam wybrał granat, a autor miał gotowe skojarzenia: 357 to pomarańczowy, Trójka różowy.
- **Link trzeba dostarczyć z instrukcją otwarcia.** „Działa na telefonie" nic nie znaczy, dopóki odbiorca nie umie go tam otworzyć.

## 2026-12-27: droga do wersji 1.0

- **Krótkie rundy uwag działały najlepiej.** Autor testował na telefonie, a następna wersja odpowiadała punkt po punkcie. Cztery rundy od nowego wyglądu do wersji 1.0.
- **Płynność ruchu widać dopiero na telefonie.** Zrzuty ekranu nie pokazały, że nagłówek znika i nagle wraca.
- **Każdy nowy skok w nawigacji wymaga informacji „gdzie jestem".** Klikalne liczby były wygodne, ale bez stałego tytułu listy myliły.
- **Długa rozmowa ma koszt.** Kontekst doszedł do ok. 90%. Wniosek: zamykać rozmowę razem z wersją, a stan trzymać w dokumentach, nie w czacie.
- **Plan w PRD szybko się zestarzał.** Trójka weszła w dniu, w którym miała być „jeśli starczy czasu". Wniosek: status aktualizować przy każdym zamknięciu etapu.

## 2026-12-27: przygotowanie wersji 1.1

- **Źródło sprawdzić na próbce, zanim trafi do planu.** Trzy źródła na 15 utworach w minutę: iTunes Search daje albumy, Wikidata kraje, a MusicBrainz odrzucał co drugie zapytanie (błąd 503).
- **Pierwszy wynik z API to nie odpowiedź.** iTunes przy „Comfortably Numb" podaje składankę zamiast „The Wall", a Wikidata przy „Hey" także koreański zespół. Potrzebna reguła wyboru i ręczna kontrola.

## 2026-12-27: wersja 1.1, układ i edycje

- **Pole liczbowe nie może przewijać strony samo.** Dotknięcie przycisku obok zamykało pole i lista uciekała spod palca. Skok do miejsca działa teraz tylko po „Idź" lub Enterze.
- **Trzeci rząd zakładek nie musi zabierać miejsca.** Skala radia chowa się na telefonie pod paskiem, więc przypięty nagłówek urósł tylko o ok. 5 px.
- **Skrót myślowy w pytaniu wprowadza w błąd.** „Lata wpisane na stałe" autor odczytał jako usunięcie trzech ostatnich lat z panelu. Wniosek: opisywać skutek na stronie, nie szczegół kodu.

## 2026-12-28: błąd „W innych latach" na telefonie

- **Okienko wyśrodkowane w pionie ucieka spod palca.** Jego wysokość zależy od długości tytułów, więc strzałki przesuwały się nawet o 35 px i kolejne dotknięcie trafiało obok. Okienko trzyma się teraz góry ekranu.
- **Klawiatura telefonu to osobny przypadek testowy.** Przewijanie i okienko startowały, gdy klawiatura się jeszcze chowała. Emulacja telefonu w przeglądarce tego nie pokazuje, potrzebna jest próba na prawdziwym urządzeniu.

## 2026-12-28: próba źródeł krajów i albumów

- **Jedno zapytanie zbiorcze zamiast setek pojedynczych.** Wikidata dała dane o wszystkich utworach i wykonawcach w 35 sekund. MusicBrainz przy pytaniu po jednym utworze utknął na szóstym.
- **„Jednoznaczny" wynik też bywa błędny.** Dla Turbo Wikidata wskazała zespół z USA, a wykrył to dopiero kraj zapisany już w bazie. Nowe dane zawsze porównujemy z tymi, które mamy.
- **Pisownia nazw decyduje o trafieniach.** „Kings Of Leon" i „Kings of Leon" to dla Wikidata dwa różne napisy. Pytanie o kilka wariantów zmniejszyło liczbę wykonawców bez wyniku z 37 do 26.
- **W przewodniku ekran nie może przesuwać się sam.** Automatyczny zjazd od 24. miejsca do przełącznika gubił użytkownika. Każda zmiana widoku potrzebuje kliknięcia.

## 2026-12-28: retro wersji 1.0

Dotyczy tylko wersji 1.0.

- **Zabrakło rozmowy o używaniu.** Etap „Architekt" był w prompcie, ale Claude pytał o zakres i dane, a nie o to, kto i w jakiej chwili otworzy stronę. Kolory, strona startowa i rezygnacja z PDF-a wyszły dopiero w trakcie. Wniosek: zaczynać od 3-5 konkretnych sytuacji użycia.
- **Autor chce partnera do pomysłu, nie tylko wykonawcy.** Szkic trzeba rozwinąć, ocenić (realne, ryzykowne, królicza nora) i raz pomyśleć bez ograniczeń. Wniosek: robi to skill `architekt`.
- **Tłumaczenie decyzji zniknęło w trakcie budowania.** Prompt prosił o „dlaczego tak" i diagramy, ale nie miały stałego miejsca. Wniosek: sekcja „Pod maską" po każdym etapie.
- **Kodu nie sprawdził nikt niezależny.** Testy pisał ten sam Claude, który pisał kod. Wniosek: subagent `straznik` przed wydaniem wersji i po zmianach w bazie lub hasłach.
- **Osobny deweloper jest zbędny.** Budowanie wymaga całego kontekstu, a ten ma główna rozmowa. Skill pasuje do rozmowy z autorem, subagent do niezależnej kontroli.
- **Co powtórzyć:** krótkie rundy uwag po teście na telefonie, próba na kopii bazy, porównanie z drugim źródłem oraz decyzje i słownik w osobnych plikach.

## 2026-12-28: kraje, albumy i wspólna oś

- **Ponowny import mógł skasować ręczne poprawki.** Import Trójki wpisywał album z archiwum przy każdym uruchomieniu. Wniosek: przed ręczną poprawką sprawdzić, kto jeszcze zapisuje to samo pole.
- **Ten sam album ma kilka pisowni.** „Love over Gold" i „Love Over Gold" albo dwa rodzaje apostrofu rozbiłyby jedną płytę na dwie. Z drugiej strony „Live" to dwie różne płyty, TSA i Lombardu, więc sam tytuł nie wystarcza.
- **Excel tylko z wątpliwościami działa.** 94 pozycje do przejrzenia zamiast 973, z czego 4 do zmiany.
- **Podświetlenie samego przycisku nie wystarcza.** Przewodnik ma dwie warstwy: co kliknąć i na co patrzeć. Bez jasnego wykresu lub listy dymek opisywał coś, czego nie było widać.
- **Przewodnik gubił krok na telefonie.** Wykres powstawał dopiero po wyświetleniu karty, więc czasem nie było jeszcze kropki do kliknięcia. Teraz karta rysuje wykres od razu, a przewodnik czeka na brakujący element. Wniosek: test musi liczyć kroki, a nie tylko dojść do końca.
- **Kolor dobry na czarnym bywa nieczytelny na białym.** Kontrast trzeba policzyć, a nie ocenić na oko.
- **Podgląd nie przeładowuje strony na polecenie z kodu ani pod tym samym adresem.** Pamięć przeglądarki testować na lokalnym serwerze, bo podgląd pliku gubi ją między kartami.

## 2026-12-28: kontrola strażnika i retro wersji 1.1

Pierwsza kontrola strażnika: bez sekretów, 29 z 29 testów, rankingi zgodne z osobnym przeliczeniem.

- **Strażnik znalazł to, czego główna rozmowa już nie widziała.** Nieaktualne i sprzeczne statusy w PRD, brak ochrony przed `git add .`, filtr „Tylko polskie" niezgodny z własnym opisem i pusty plik korekt, który przeszedłby jako sukces.
- **Dokumentacja uzupełniana w każdym commicie też się starzeje.** Nowe wiersze były, ale nikt nie czytał starych. Wniosek: przy zamknięciu wersji przeczytać PRD od początku do końca.
- **Przewodnik powstał za wcześnie.** Brief kazał zrobić go na końcu, a powstał przed rankingiem albumów, motywem i językiem. Dotknęło go sześć commitów. Wniosek: gdy autor prosi o coś wbrew ustalonej kolejności, Claude ma o tym przypomnieć.
- **Zmiany obejmujące całą stronę wyszły na końcu.** Język i jasny motyw dotknęły prawie każdego napisu i koloru. Wniosek: pytać o nie na początku sprintu, razem z urządzeniami.
- **Claude pytał o edycję za 2026 w prawie każdej odpowiedzi.** Zabrakło jednej decyzji na starcie: co znaczy, że wersja jest zamknięta. Wniosek: zapisać to przed budową.
- **Błędy ruchu i dotyku znajdował autor, błędy danych Claude.** Okienko na telefonie, uciekająca lista i podpowiedzi wyszukiwarki wyszły w rękach autora. Zgubiony krok przewodnika i nadpisywanie korekt wyszły w testach. Obie kontrole są potrzebne.
- **Test strony za każdym razem powstawał od nowa.** Skrypty do klikania ginęły razem z rozmową. Wniosek: jeden stały test w repo, najlepiej w 1.2.
- **Rysunek na zrzucie jest szybszy niż opis** przy odstępach i położeniu. Dopiski umieszczać na pustym tle.
- **Co powtórzyć:** krótkie rundy z jedną stroną do obejrzenia, Excel tylko z wątpliwościami, próba na kopii bazy, liczenie zamiast oceny na oko.
## 2026-12-28: budowa wersji 1.2

- **Próba na zeszłorocznych danych znalazła błąd, którego nie było widać w formacie.** Na końcu wątku forum jest tabela skoków, w której pierwsza liczba to skok, a nie miejsce. Dała 16 błędnych „pewnych" wierszy.
- **Data publikacji była w danych, które już mieliśmy.** JSON radia mówi, że wyniki 6. Topu wyjdą 3.01 o 22:00. Pytanie go co 10 minut nic by nie dało.
- **„Topu nie było" okazało się nieścisłe.** 1.01.2021 był „Top Zerowy" bez głosowania. Pamięć autora warto sprawdzać tak samo jak źródła.
- **Prośba testera bywa w połowie zrobiona.** Strzałki już były, brakowało koloru.
- **Strażnik obszedł kontrolę drogą, którą opisało README.** Ręczna poprawka w `zatwierdzone.csv` nie była sprawdzana. Wniosek: kontrola ma obejmować cały wynik, a nie tylko nowe wiersze.
- **Na forum piszą też inni.** Czyjaś lista ulubionych wyglądała jak pewne miejsca. Teraz pewne są tylko wiersze w formacie wątku.
- **Zgoda na plan nie znaczy „zbuduj wszystko naraz".** Po akceptacji Claude zrobił cztery kroki jednym ciągiem i autor stracił wątek. „Zastanówmy się nad publikacją" potraktował jak decyzję. Wniosek: podsumowanie własnymi słowami autora przed budową, jeden etap, coś do obejrzenia, stop.
## 2026-12-29: wydanie 1.2

- **Jedna gałąź na dwie wersje to za mało.** Poprawki testerów i tryb na żywo powstały razem, więc przed wydaniem trzeba je było rozdzielać. Wniosek: rzecz, która może poczekać, od początku dostaje własną gałąź.
- **Pisownię najlepiej widzi autor, a pilnuje test.** Autor wskazał kilka miejsc z „top" małą literą, przeszukanie znalazło ponad 40.
- **Próba z celowymi błędami zadziałała.** Dziesięć wierszy i dwa błędy wystarczyły, żeby sprawdzić Excela, skrypt i kolejność kroków.
## 2026-12-29: próba odsłuchu

- **Mała ikona zawiesiła stronę.** Kod szukał wykresu jako „pierwszego obrazka na karcie" i trafił na nowy ▶. Wniosek: elementu szukamy po jego własnym oznaczeniu, a nie po kolejności.
- **Próba na prawdziwym odtwarzaczu znalazła to, czego nie było w dokumentacji:** potrzebne są dwa kliknięcia, a fragment trwa 90 sekund, nie 30.
- **Próbka bez podpowiedzi wygląda jak zepsuta.** Autor otworzył utwór spoza 18 i nie zobaczył przycisku. Wniosek: próbka od razu pokazuje to, co ma być ocenione.
- **Skrót w próbce ukrył inną funkcję.** Próbka Apple sama otwierała utwór i przez to zamykała okno powitalne, a autor uznał to za brak. Wniosek: próbka ma zachowywać się jak gotowa strona, a obie wersje budujemy z jednego szablonu.
- **Automat dopasował „Purple Rain" do wersji z samym pianinem, a „Killing in the Name" do cover bandu.** Oba wyglądały poprawnie, bo zgadzał się tytuł. Złapało je dopiero porównanie płyt i lat z naszą bazą. Wniosek: dobry wynik „648 z 649" mówi, ile znaleziono, a nie ile się zgadza.
- **Stare dane miały ukryte założenie.** 135 adresów z wcześniejszego pobierania pochodziło ze sklepu w USA. Zatrzymała je kontrola adresu przy budowie strony.
## 2026-12-29: wydanie 1.3

- **Skutek uboczny opisany wprost dało się od razu poprawić.** Wyszukiwarka przenosiła z rankingu do Edycji. Claude napisał o tym w podsumowaniu, a autor od razu wskazał, jak ma być. Wniosek: opisywać, co zmiana robi przy okazji, a nie tylko, że działa.
- **Zmiana w jednym miejscu ruszyła inne.** Link w Dekadach używał tego samego przycisku co podpowiedzi i też zaczął przenosić do Edycji. Testy tego nie złapały, bo nikt tego linku nie sprawdzał. Teraz ma własny test.
- **Lista z kolumną na uwagi to dobry sposób kontroli.** Autor przesłuchał nagrania i dopisał uwagi w pliku. Do zmiany było jedno z 649.
- **Statusy w dokumentach znowu się zestarzały.** Plik o publikacji mówił o pracach nad 1.2, a plik o odsłuchu podawał polecenie, którego już nie ma. Znalazło je dopiero czytanie całości przy zamknięciu wersji.
- **Co powtórzyć:** dwie próbki do wyboru zamiast opisu, konkretne przykłady od autora („Warszawa" na 136., „Hey Joe" na 31. miejscu) użyte wprost jako testy.
- **Strażnik kliknął „wstecz" w przeglądarce, a testy klikały tylko nasze przyciski.** Na telefonie to odruch, a lista gubiła wtedy miejsce. Kontrola przed wysyłką przepuszczała też stronę z błędem w kodzie. Oba przypadki mają teraz testy.
## 2026-12-29: publikacja strony

- **Świeża strona przez pierwszą minutę potrafi nie działać.** Po pierwszej wysyłce część wejść dostawała błąd 522, potem 60 z 60 było poprawnych. Wniosek: link wysyłać innym dopiero po kilku minutach i po sprawdzeniu serii wejść, a nie jednego.
- **Test szukał przycisku „Odtwarzaj", a Apple pokazał „Play".** Wyglądało to na zepsuty odtwarzacz. Wniosek: cudze okienka mogą mówić innym językiem niż nasza strona.
- **Narzędzie zmieniło domyślną drogę.** Wrangler zakłada teraz nowe strony w Workers, choć polecenie dotyczyło Pages. Pomogło przeczytanie całego komunikatu.
- **Tuż po wysyłce jedno wejście z czterech nie pokazało nowego tekstu.** Kilkanaście sekund później 17 z 17 było poprawnych. Najpewniej trafiło na starą kopię, ale tego nie udowodniliśmy. Wniosek: po publikacji odczekać minutę i sprawdzić serię wejść.

## 2027-01-02: 6. Top z Facebooka

- **Radio samo dało sumę kontrolną.** Po pierwszym dniu podało: 54 utwory w górę, 41 w dół, 2 bez zmian (314. i 256.). Nasza lista 316-220 dała to samo, jeśli nowości i powroty liczyć jako awans. Wniosek: szukać takich statystyk i porównywać z nimi każdą partię.
- **Na tym samym profilu są wyniki innych Topów.** Starsze posty z „miejsce 5" dotyczyły Metal Topu. Wniosek: brać tylko posty zaczynające się od „6. TOP RADIA 357".
- **132 ze 134 utworów dopasowały się same**, dwa pozostałe to prawdziwe nowości. Posty radia mają te same nazwy co wyniki w bazie.
