import requests
from bs4 import BeautifulSoup

def get_url(notowanie_id: int) -> str:
    x = notowanie_id - 26
    return f"https://wyniki.radio357.pl/top/{x}"

def parse_positions(html: str) -> list[dict]:
    """Parse HTML → lista positions"""
    soup = BeautifulSoup(html, 'html.parser')
    positions = []
    
    for pos_div in soup.find_all('div', class_='position'):
        position = int(pos_div.text.strip())
        
        # Znajdź description (next sibling lub przez parent)
        desc_div = pos_div.find_next_sibling('div', class_='description')
        if not desc_div:
            parent = pos_div.parent
            desc_div = parent.find('div', class_='description')
        
        if not desc_div:
            continue
        
        # Artist + Title
        artist_span = desc_div.find('span', class_='artist')
        spans = desc_div.find_all('span')
        
        artist = artist_span.text.strip() if artist_span else 'UNKNOWN'
        
        # Title = drugi span (po artist)
        title = 'UNKNOWN'
        if artist_span and len(spans) > 1:
            title_idx = spans.index(artist_span) + 1
            if title_idx < len(spans):
                title = spans[title_idx].text.strip()
        
        positions.append({
            'position': position,
            'artist': artist,
            'title': title
        })
    
    return positions

def test_all_notowania():
    """Test top 20 z każdego z 5 notowań (27-31)"""
    for notowanie_id in range(27, 32):
        url = get_url(notowanie_id)
        print(f"\n🔍 Testing notowanie_id {notowanie_id} → {url}")
        
        resp = requests.get(url)
        html = resp.text
        positions = parse_positions(html)
        
        print(f"✅ Parsed {len(positions)} positions")
        print(f"Top 5:")
        for i, pos in enumerate(positions[:5]):
            print(f"  {pos['position']}. {pos['artist']} - {pos['title']}")
        
        assert len(positions) == 357, f"Expected 357, got {len(positions)}"
    
    print(f"\n🎉 All 5 notowań scraped successfully!")

if __name__ == "__main__":
    test_all_notowania()
