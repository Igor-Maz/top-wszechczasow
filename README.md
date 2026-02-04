# Top Wszechczasów Dashboard

Data-driven analysis of Radio 357 Top charts.

## Stack
- Python + BeautifulSoup (scraper)
- PostgreSQL (data warehouse)
- PowerBI (visualizations)

## Setup
1. `python -m venv venv`
2. `.\venv\Scripts\Activate.ps1`
3. `pip install -r requirements.txt`
4. `python tests/test_scraper.py`

## Status
✅ **Scraper validated** — Top 10 positions from 2025 chart extracted successfully
⏳ DB Schema design
⏳ Full scraper (5 charts)
⏳ PostgreSQL integration
⏳ PowerBI dashboard