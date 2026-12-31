# Słownik

| Pojęcie | Znaczenie w projekcie |
|---|---|
| **Top Radia 357** | Coroczne głosowanie słuchaczy, lista 357 miejsc. Edycje 1-5 to lata 2021-2025 |
| **Top Trójki** | Trójkowy Top Wszech Czasów, 27 edycji: 1983 i 1994-2019. Używamy miejsc 1-100; w 1983 lista miała 85 miejsc |
| **Edycja, notowanie** | Jeden top z jednego roku. W bazie: `dim_notowania` |
| **Rok edycji** | Rok, za który jest top, a nie rok emisji |
| **Miejsce, pozycja** | Numer na liście; 1 jest najlepsze. W bazie: `pozycja` |
| **Punkty** | Nasza punktacja liczona z miejsca, nie liczba głosów |
| **Ranking** | Utwory według sumy punktów ze wszystkich edycji danej zakładki |
| **Najwyżej oceniane** | Ranking łączny w skali 100: `101 - miejsce`, poniżej setki 0 |
| **Stale obecne** | Ranking łączny w skali 357: `358 - miejsce` |
| **Łącznie** | Zakładka z wynikami obu radiów |
| **Utwór wspólny** | Utwór obecny w topach obu radiów; jest ich 182 |
| **Remis** | Kilka utworów na tym samym miejscu; w Trójce w 1983 i 2001-2006 |
| **Dekada** | Wyliczana z roku wydania danego wykonania |
| **LPMN** | Archiwum audycji Marka Niedźwieckiego (lpmn.pl), główne źródło Trójki |
| **JSON** | Format danych, w którym strona radia pobiera wyniki |
| **PBIP** | Projekt Power BI zapisany jako pliki tekstowe, wygodny w Gicie |
| **Artefakt** | Strona w Claude, którą można udostępnić linkiem |
| **Nowość** | Utwór pierwszy raz w topie danego radia |
| **Powrót** | Utwór, którego nie było w poprzednim topie, ale był wcześniej |
| **Skok** | Zmiana miejsca względem poprzedniego topu: awans albo spadek |
| **Wiek utworu** | Ile lat od premiery, liczone na 2027; na karcie „Aktualnie" |
| **Branch** | Osobna linia zmian w Gicie; wersja 1.1 powstała na `wersja-1.1` |
| **Przewodnik** | Spacer po stronie krok po kroku, uruchamiany przyciskiem „Pokaż mi, jak to działa" |
| **Korekty** | Pliki `db/korekty/*.csv` ze sprawdzonymi krajami i albumami; poprawki wpisuje się tam, a nie w bazie |
| **Oś edycji** | Wszystkie topy obu radiów po kolei, 1983-2025; 2021 sąsiaduje z 2019 |
| **Międzynarodowe** | Duety wykonawców z różnych krajów; w rankingu krajów stoją na końcu bez miejsca |
| **Motyw** | Jasne albo ciemne tło strony, wybierane przyciskiem w nagłówku |
| **Ever-present, Top rated** | Angielskie nazwy rankingów „Stale obecne" i „Najwyżej oceniane" |
| **Polscy wykonawcy** | Filtr rankingu według kraju wykonawcy, niezależnie od języka piosenki |
| **Tag** | Nazwany, stały punkt w historii Gita, np. `v1.1.0`; do niego zawsze można wrócić |
| **Strażnik** | Subagent do niezależnej kontroli: sprawdza i raportuje, niczego nie zmienia |
| **Architekt** | Skill do rozmowy projektowej, zanim powstanie kod |
| **Wydanie** | Zamknięcie wersji: kontrola, dokumenty, tag, push, link dla odbiorców i retro; prowadzi je skill `wydanie` |
| **Na żywo** | Tryb strony w trakcie emisji 6. Topu: niepełna edycja 2026 z miejsc zatwierdzonych przez autora |
| **Do akceptacji** | Lista miejsc znalezionych przez skrypt (`data/top6/do_akceptacji.csv`); bez zgody autora nie trafia na stronę |
| **Top Zerowy** | Audycja Radia 357 z 1.01.2021: prywatne listy prowadzących, bez głosowania; nie jest edycją |
| **Hosting statyczny** | Serwer, który tylko podaje gotowe pliki, bez bazy i logowania; wystarcza dla naszej strony |
| **Osadzenie (embed)** | Okienko z cudzą stroną wewnątrz naszej, np. odtwarzacz Apple Music; dźwięk podaje jej właściciel |
| **Draft** | Stały publiczny link dla testerów, artefakt `TopTopów_draft_v…` z numerem wersji; pokazuje ją przed publikacją na stronie, a ▶ prowadzi do YouTube |
| **Zapowiedź** | Świecący napis „6. Top już 1 stycznia 2027" w miejscu, w którym potem pojawi się „Na żywo" |
| **localStorage** | Mały schowek w przeglądarce, osobny dla każdego adresu; strona trzyma w nim motyw, język i to, że ktoś już tu był |
| **Regresja** | Nowa zmiana psuje coś, co wcześniej działało, np. link w Dekadach po zmianie wyszukiwarki |
| **Pokrycie i trafność** | Ile utworów znaleziono, a ile z nich to właściwe nagrania; to dwie różne liczby |
| **Pamięć podręczna (cache)** | Kopie strony trzymane bliżej czytelnika, żeby szybciej się otwierała; Cloudflare Pages wymienia je przy każdej publikacji |
| **Błąd 522** | Cloudflare nie dostał na czas odpowiedzi od serwera strony; u nas pojawiał się przez pierwszą minutę po założeniu projektu |
| **Licznik odwiedzin (beacon)** | Mały skrypt, który przy otwarciu strony wysyła do Cloudflare krótką informację o wejściu; dokłada go Cloudflare przy publikacji, w naszym kodzie go nie ma |
