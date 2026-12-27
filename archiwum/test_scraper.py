import requests
from bs4 import BeautifulSoup
import re

# KONFIGURACJA - zmienisz później na pętle po wszystkich notowaniach
URL = "https://wyniki.radio357.pl/top/5"  # Notowanie 2025
MAX_POSITIONS = 10  # Tylko top 10 do testu

print(f"🔍 Scraping {URL}...")

# 1. POBRANIE STRONY (requests)
response = requests.get(URL)
response.raise_for_status()  # Rzuci error jeśli 404/500
html_content = response.text
print("✅ HTML pobrany (długość:", len(html_content), "znaków)")

# 2. PARSOWANIE HTML (BeautifulSoup)
soup = BeautifulSoup(html_content, 'html.parser')

# 3. ZNALEZIENIE KONTENERÓW UTWORÓW 
# KAŻDY utwór ma div.position → anchor point
position_divs = soup.find_all('div', class_='position')[:MAX_POSITIONS]
print(f"✅ Znaleziono {len(position_divs)} wpisów (chcieliśmy {MAX_POSITIONS})")

# 4. EKSTRAKCJA DANYCH Z KAŻDEGO WPISU
results = []
for i, pos_div in enumerate(position_divs, 1):
    # POSITION - tekst z div.position
    position = pos_div.get_text(strip=True)
    
    # PARENT = cały kontener utworu
    entry = pos_div.parent
    
    # ARTIST + TITLE - span.artist + następny span (bez class)
    artist_elem = entry.find('span', class_='artist')
    title_elem = artist_elem.find_next_sibling('span')
    artist = artist_elem.get_text(strip=True)
    title = title_elem.get_text(strip=True)
    
    # CHANGE - div.change (+/- lub BZ)
    change_elem = entry.find('div', class_='change')
    change = change_elem.get_text(strip=True)
    
    # INFO - div.info (ile razy, ostatnia pozycja)
    info_elem = entry.find('div', class_='info')
    info = info_elem.get_text(strip=True)
    
    # CZYSZCZENIE INFO (usuń nbsp; i formatuj)
    info_clean = re.sub(r'\s+', ' ', info.replace('nbsp;', ' ')).strip()
    
    result = {
        'position': position,
        'artist': artist,
        'title': title,
        'change': change,
        'info': info_clean
    }
    results.append(result)
    
    print(f"  {i}. {position} | {artist} - {title} | {change} | {info_clean}")

print("\n🎉 SUCCESS! Struktura danych wygląda dobrze.")
print("Następny krok: skalowanie do wszystkich 5 notowań + zapis do DB.")
