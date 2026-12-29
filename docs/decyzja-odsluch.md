# Do decyzji: odsłuch piosenek

Stan na 29.12.2026. Pomysł na próbę, w osobnej gałęzi `proba-odsluch`. Draft 1.2 i szkic 1.3 zostają bez zmian. Kodu jeszcze nie ma.

## W skrócie
- Krótki fragment przy piosence da się zrobić legalnie i za darmo: **oficjalnym odtwarzaczem Apple Music**. Gra bez logowania.
- **Nie zadziała w artefakcie Claude**, bo artefakt blokuje obce odtwarzacze i dźwięk z sieci. Potrzebna jest własna strona ([decyzja-publikacja.md](decyzja-publikacja.md), plik w tej samej gałęzi).
- W artefakcie możliwy jest tylko przycisk z linkiem, który otwiera nową kartę.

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
- **Sprawdzone 29.12:** odtwarzacz Apple z „Uptown Girl" na lokalnej stronie, szerokość 360 px, bez logowania: gra. Próbka 18 losowych utworów, 11 z Radia 357 i 7 tylko z Trójki.
- **Do poprawienia:** 2 z 18 trafień to wersje koncertowe (TSA „51", U2 „Sunday Bloody Sunday"). Przy pełnym dopasowaniu trzeba takie wyłapać i dać autorowi listę do kontroli. Apple pozwala na ok. 20 zapytań na minutę, więc całość to ok. 35 minut pracy skryptu.
- **Niesprawdzone:** prawdziwy telefon, iPhone, warunki samego odtwarzacza Apple i Spotify oraz to, czy odtwarzacz zostawia cookies.
- **Karta w tle:** strona nie może otworzyć karty w tle, o tym decyduje przeglądarka. Nowa karta otworzy się na wierzchu, a Top zostanie obok.

## Źródła
[Apple: zasady fragmentów](https://performance-partners.apple.com/search-api), [Apple: udostępnianie i osadzanie](https://support.apple.com/guide/music-web/apdm0783785d/web), [Spotify: koniec fragmentów w API](https://developer.spotify.com/blog/2024-11-27-changes-to-the-web-api), [Spotify: odtwarzacz](https://developer.spotify.com/documentation/embeds), [Deezer: warunki](https://developers.deezer.com/termsofuse)
