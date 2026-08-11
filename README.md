# Ekantipur Scraper

A small Playwright-based scraper that extracts the latest entertainment items and the "cartoon of the day" from ekantipur.com and saves the result to `output.json`.

Requirements
- Python 3.11+
- Playwright

Install

```powershell
python -m pip install playwright
python -m playwright install
```

Usage

```powershell
python scraper.py
```

Output
- `output.json` — contains two keys: `entertainment_news` (list of article objects with `title`, `image_url`, `category`, `author`) and `cartoon_of_the_day` (object with `title`, `image_url`, `author`).

Notes
- The scraper runs headless by default and limits the entertainment list to a few items.

Tech Stack
- Python 3.11
- Playwright (Chromium)
- Standard library: `urllib.parse`, `json`

What we learned
- Using Playwright for site rendering and selectors makes scraping dynamic pages reliable.
- Handling lazy-loaded images (`data-src`) and converting relative URLs to absolute improves results.
- Simple parsing heuristics (description splitting) are sufficient for semi-structured fields.
- Always wait for page elements and limit results to avoid overloading the site.

