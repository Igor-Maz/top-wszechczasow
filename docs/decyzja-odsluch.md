# Odsłuch piosenek: badanie i decyzja

**Decyzja autora z 29.12.2026 (D68):** odtwarzacz Apple na własnej stronie, link do YouTube w artefakcie. Lista `src/odsluch/apple.csv`: 648 z 649 utworów, wszystkie z polskiego sklepu Apple, przesłuchane przez autora. YouTube zostaje tylko przy „Co się stało z Magdą K." (brak w Apple). „Biała flaga" to wersja koncertowa, bo studyjnej w Apple nie ma. Z 35 odsłuchanych na próbę zagrało 35. Kolumna `uwaga` wskazuje nagrania koncertowe, inne wersje i składanki.

Reszta pliku to badanie, które do niej doprowadziło; próbki są w `archiwum/odsluch/`.

Stan na 29.12.2026. Pomysł na próbę, w osobnej gałęzi `proba-odsluch`. Link do YouTube jest już w 1.2 i 1.3, w gałęzi zostaje sam odtwarzacz Apple. Od 29.12 są dwie próbki do obejrzenia, niżej.

## W skrócie
- Krótki fragment przy piosence da się zrobić legalnie i za darmo: **oficjalnym odtwarzaczem Apple Music**. Gra bez logowania.
- **Nie zadziała w artefakcie Claude**, bo artefakt blokuje obce odtwarzacze i dźwięk z sieci. Potrzebna jest własna strona ([decyzja-publikacja.md](decyzja-publikacja.md), plik w tej samej gałęzi).
- W artefakcie możliwy jest tylko przycisk z linkiem, który otwiera nową kartę.

## Próbki
| | Gdzie | Co robi ▶ |
|---|---|---|
| YouTube | **Przyjęte 29.12** (D66): draft 1.2 i szkic 1.3 | Nowa karta z wyszukiwaniem, przy każdym utworze |
| Apple | `build/odsluch-apple.html`, tylko na komputerze autora | Rozwija odtwarzacz pod tytułem, przy 18 utworach z listy na dole ekranu; reszta otwiera YouTube |

Próbkę Apple buduje `python -m src.odsluch.proba`. Zwykła strona ma tylko ▶ do YouTube.

## Skąd ma to Radio 357
Z własnego serwera. W publicznych wynikach każdy z 1785 wpisów ma adres pliku mp3 w ich magazynie na Amazonie. Technicznie dałoby się podpiąć, ale to ich pliki i ich rachunek za ruch, a zgody na użycie u nas nie mamy. Można o nią zapytać, najlepiej przy okazji pokazywania strony radiu.

## Możliwości
| | Gra na naszej stronie | W artefakcie | Uwagi |
|---|---|---|---|
| **Odtwarzacz Apple Music** (polecam) | Tak, fragment bez logowania | Nie | W próbce Apple miało 18 z 18 utworów, także polskie |
| Własny przycisk z fragmentem z Apple | Technicznie tak | Nie | Zasady: tylko promocja sklepu, obok odznaki iTunes, nie dla samej rozrywki. Ryzykowne |
| Odtwarzacz Spotify | Tak, fragment do 30 s bez logowania | Nie | Pojedynczą piosenkę da się zlinkować, ale numery utworów trzeba pobrać przez konto deweloperskie |
| Deezer | Tylko ich odtwarzacz | Nie | Zasady zabraniają zapisywania ich danych u siebie |
| Odtwarzacz YouTube | Tak, całe utwory | Nie | 649 filmów do wybrania i sprawdzenia, reklamy |
| Pliki Radia 357 | Tylko za zgodą radia | Nie | Jak wyżej |
| **Link do wyszukiwania w YouTube** | Nowa karta | **Tak** | Działa od razu dla każdej piosenki; trzeba jeszcze kliknąć wynik |

## Propozycja: dwa kroki
1. **Teraz, w szkicu na próbę:** przycisk ▶ na karcie utworu, który otwiera YouTube w nowej karcie. Strona z Topem zostaje otwarta.
2. **Gdy powstanie własna strona:** ten sam ▶ rozwija pod tytułem odtwarzacz Apple. Ładuje się dopiero po kliknięciu, więc nie spowalnia strony i Apple nic nie wie, dopóki ktoś nie naciśnie.

Przycisk tylko na karcie, nie przy każdej z 357 pozycji: na telefonie wiersz listy jest już pełny.

## Co sprawdzone, a co nie
- **Sprawdzone 29.12:** odtwarzacz Apple z „Uptown Girl" na lokalnej stronie, szerokość 360 px, bez logowania: gra. Potem w próbce wszystkie 18 utworów, każdy z fragmentem 90 s. Edge nie pokazał żadnych cookies po tej próbie, ale to jedna przeglądarka i jeden dzień. W Brave zagrały 3 z 3 sprawdzonych. Próbka 18 losowych utworów, 11 z Radia 357 i 7 tylko z Trójki.
- **Dwa kliknięcia:** nasz ▶ tylko otwiera odtwarzacz, a muzykę włącza dopiero „Odtwarzaj” w środku.
- **Dopasowanie wymaga kontroli:** 2 z 18 trafień to wersje koncertowe. U2 „Sunday Bloody Sunday" zamieniona na studyjną, TSA „51" zostaje, bo w bazie też jest z płyty „Live". Przy pełnym dopasowaniu trzeba takie wyłapać i dać autorowi listę do kontroli. Apple pozwala na ok. 20 zapytań na minutę, więc całość to ok. 35 minut pracy skryptu.
- **Niesprawdzone:** prawdziwy telefon, iPhone, warunki samego odtwarzacza Apple i Spotify oraz cookies w innych przeglądarkach.
- **Karta w tle:** strona nie może otworzyć karty w tle, o tym decyduje przeglądarka. Nowa karta otworzy się na wierzchu, a Top zostanie obok.

## Źródła
[Apple: zasady fragmentów](https://performance-partners.apple.com/search-api), [Apple: udostępnianie i osadzanie](https://support.apple.com/guide/music-web/apdm0783785d/web), [Spotify: koniec fragmentów w API](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api), [Spotify: odtwarzacz](https://developer.spotify.com/documentation/embeds), [Deezer: warunki](https://developers.deezer.com/termsofuse)
