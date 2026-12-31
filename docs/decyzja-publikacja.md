# Własna strona internetowa

**Strona działa od 29.12.2026: https://toptopow.pages.dev** (D77, D79). Hosting: Cloudflare Pages, plan darmowy. Leży na niej `build/index.html` z ostatniej wydanej wersji. Porównanie poniżej zostaje jako uzasadnienie wyboru. Ceny i limity z 28-29.12.2026.

## W skrócie
- Własna strona daje ładny adres, statystyki odwiedzin, odtwarzacz Apple i link, który można wysłać do Radia 357.
- Artefakt zostaje dla testerów, a w razie kłopotów wystarczy na 6. Top.
- Polecam **Cloudflare Pages**, 0 zł. Hostinger nic tu nie dodaje.

## Opcje
| | Co zyskujesz | Co tracisz | Koszt |
|---|---|---|---|
| **0. Tylko artefakt Claude** | Działa dziś, zero pracy; Claude aktualizuje go w rozmowie | Bez odtwarzacza Apple; długi, przypadkowy adres; nie widzę stąd liczby wejść | 0 zł |
| **1. Cloudflare Pages** (polecam) | Ruch bez limitu, statystyki, wysyłka jednym poleceniem | Nowe konto; nazwy `*.pages.dev` nie da się potem zmienić | 0 zł |
| **2. GitHub Pages** | Konto i repo już są; 100 GB miesięcznie, czyli ok. 588 tys. wejść | Nie znalazłem wbudowanych statystyk | 0 zł |
| **3. Netlify** | Prosty start, przeciągasz plik | 300 kredytów miesięcznie, publikacja kosztuje 15. Po ok. 20 publikacjach strona się wyłącza | 0 zł |
| **4. Hostinger** | Miejsce na większe projekty: WordPress, baza, sklep | Płacisz za coś, czego jeden plik nie używa | 11,99 zł/mies., ale 575,52 zł z góry za 48 mies.; potem 41,99 zł/mies. |

**Skąd różnica w cenie?** Nasza strona to jeden gotowy plik. Darmowe usługi tylko go podają dalej. Hostinger wynajmuje serwer, na którym mogą działać programy i bazy danych. Przydałby się, gdyby strona miała konta użytkowników lub sklep.

## Dwa scenariusze
| | Kilka osób | Radio 357 udostępnia link |
|---|---|---|
| Artefakt | Wystarczy | Powinien działać, ale limitów nie sprawdziłem, a adres wygląda obco |
| Cloudflare | Wystarczy | Najbezpieczniej: ruch bez limitu |

Żaden hosting nie sprawi, że ludzie sami trafią na stronę. Przyjdą z linku, który ktoś udostępni.

## Statystyki i prywatność
Cloudflare pisze, że jego statystyki nie używają cookies ani localStorage. Jeden niezależny tekst (ctrl.blog, starszy) twierdził inaczej. **Sprawdzone na żywej stronie 30.12:** po wejściu, zmianie języka i otwarciu piosenki nie ma cookies, a w `localStorage` są tylko nasze wpisy.

- Licznik wysyła adres strony bez końcówki `#utwor-…`, więc nie zdradza, jaką piosenkę ktoś oglądał.
- Otwarcie piosenki wysyła dodatkowe zgłoszenia. Liczbę gości pokazują więc „Visits", a nie „Page views".
- Blokery reklam mogą zatrzymać licznik, więc liczby będą raczej zaniżone.
- Plik w sieci jest o ok. 200 bajtów większy niż `build/index.html`, bo Cloudflare dopisuje do niego licznik.

Sama strona zapisuje w przeglądarce tylko motyw, język, pierwszą wizytę i ukryte zaproszenie do przewodnika. Zapis jest osobny dla każdego adresu, więc testerzy zobaczą na nowej stronie powitanie jeszcze raz. O tym, o odtwarzaczu Apple i o piśmie z Google Fonts mówi sekcja „Prywatność" w „O stronie".

## Kontakt i e-mail
**Decyzje:** A i C są już na stronie. Przycisk „Pokaż dane" odkrywa nazwisko, adres (28.12) i link do LinkedIn (29.12). Reszta zostaje do wyboru.

Wcześniejszy kod strony z otwartym adresem nadal jest w publicznym repo na GitHubie. Nazwisko może zostać, skoro strona ma być Twoją wizytówką. Ryzyko dotyczy adresu: głównie spam i podszywanie się, a nie włamanie na skrzynkę.

| Sposób | Co daje | Co tracimy | Kiedy |
|---|---|---|---|
| **A. Przycisk „Pokaż dane"** (zrobione) | Adresu nie ma w kodzie w całości, składa się po kliknięciu. Proste boty go nie znajdą | Uparty bot nadal może kliknąć; jedno kliknięcie więcej dla człowieka | Od razu, działa w artefakcie |
| **B. Osobny adres tylko do strony** | Gdy przyjdzie spam, wyłączasz go, a główna skrzynka jest czysta | Druga skrzynka lub przekierowanie do pilnowania | Od razu, zakładasz Ty |
| **C. Link do LinkedIn** (zrobione, pod tym samym przyciskiem) | Naturalna droga dla rekruterów, bez e-maila | Trzeba mieć tam konto | Od razu |
| **D. Formularz** | Adresu nie widać wcale | Wiadomości idą przez obcą firmę; formularz też dostaje spam; trzeba dopisać informację o danych nadawcy | Dopiero na własnej stronie: artefakt blokuje wysyłkę |

**Formularz nie wymaga własnej bazy danych.** Gotowa usługa przyjmuje wiadomość i przesyła ją na maila. Web3Forms podaje w cenniku 250 wiadomości miesięcznie za darmo i ochronę przed spamem. Nie sprawdziłem, gdzie trzyma dane i jak wygląda RODO.

**Polecam:** formularz dopiero razem z własną stroną, jeśli A i C nie wystarczą. Zmiana na stronie nie usunie adresu z historii repo, więc jeśli spam zacznie przeszkadzać, pomoże dopiero B.

## Nazwa
**Decyzja z 28.12:** strona nazywa się „Top Topów Wszech Czasów". Adres `toptopow` autor wybrał 29.12. Nazwa nadal zawiera „Top Wszech Czasów", więc jest wyraźniej Twoja, ale pytanie o prawa nie znika.

Rozważane nazwy:

| Pomysł | Za | Przeciw |
|---|---|---|
| `topwszechczasow` | Od razu wiadomo, o co chodzi | To nazwa audycji, więc wygląda na oficjalną |
| `3top57` | Krótka, sprytna, łączy Trójkę i 357 | „357" i „3" sugerują związek z radiem; trudno podyktować |
| `toptopow` | Własna, jest już w tekście „O stronie" (top topów) | Bez wyjaśnienia nie mówi o radiu |
| `historiatopu` | Mówi, co jest w środku | Mniej charakteru |
| `ktorebylo` | Pytanie, które zadaje słuchacz: „które było rok temu?" | Trzeba dopowiedzieć, czego dotyczy |

**Polecam `toptopow`** jako adres, a „Top Wszech Czasów" zostawić w opisie strony.

**Czy wolno używać „Top Wszech Czasów"?** Nie wiem i nie jestem prawnikiem. Szybkie szukanie nie pokazało informacji o zastrzeżeniu, ale to nie dowód. Co obniża ryzyko:
1. Wyszukać nazwę w bazie znaków towarowych Urzędu Patentowego RP.
2. Nie używać logo stacji. Dopisek „nieoficjalna" już jest.
3. Nie zarabiać na stronie.
4. Przed szerszym udostępnieniem zapytać Radio 357. To i tak dobry pretekst, żeby pokazać im stronę.

## Co trzeba zrobić
| Krok | Kto | Status |
|---|---|---|
| 1. Konto, nazwa, logowanie (`npx.cmd --yes wrangler@4.177.0 login`) | Autor | gotowe 29.12 |
| 2. Projekt i pierwsza wysyłka | Claude | gotowe 29.12 |
| 3. Test na telefonie, także odtwarzacza Apple | Autor | czeka |
| 4. Statystyki i zdanie o prywatności na stronie | Razem | gotowe 30.12 |
| 5. Kopia na GitHub Pages | Claude, po zgodzie | czeka |
| 6. Nowy adres w drafcie | Claude, po zgodzie | czeka |

**Zakładanie projektu:** Wrangler domyślnie kieruje nowe strony do Workers i kończy się błędem. Klasyczne Pages zakłada `wrangler pages project create NAZWA --production-branch main --force`. Przy kolejnych wysyłkach `--force` nie jest potrzebne.

**Limity planu darmowego:** wejścia bez limitu, 500 budowań miesięcznie (nie wiadomo, czy dotyczy wysyłki gotowego pliku), plik do 25 MiB. „2 godz." w cenniku dotyczy pamięci podręcznej własnej domeny, nie `pages.dev`.

## Pytania do Ciebie
1. Czy chcesz pokazać stronę Radiu 357?

## Źródła
- Cloudflare: [limity](https://developers.cloudflare.com/pages/platform/limits/), [ruch](https://developers.cloudflare.com/pages/functions/pricing/), [stały adres](https://developers.cloudflare.com/pages/platform/known-issues/), [statystyki](https://www.cloudflare.com/web-analytics/)
- [GitHub Pages: limity](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
- E-mail i formularze: [test ukrywania adresów](https://spencermortensen.com/articles/email-obfuscation/), [Web3Forms: cennik](https://web3forms.com/pricing)
- [Netlify: cennik](https://www.netlify.com/pricing/)
- [Hostinger: cennik](https://www.hostinger.com/pl/hosting-www), ceny z 28.12.2026
