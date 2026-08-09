from playwright.sync_api import sync_playwright, Page
from urllib.parse import urljoin 
import json 

BASE_URL = "https://ekantipur.com"

def make_absolute(url, base):
    if not url:
        return None
    return urljoin(base, url)

def extract_image_url(card, page_url):
    img = card.locator(".category-image img")
    if not img.count():
        return None
    
    url = img.get_attribute("data-src") or img.get_attribute("src") #try data-src first or fallback to src only
    return make_absolute(url, page_url)

def extract_author(card):
    el = card.locator(".author-name")
    if not el.count():
        return None

    text = el.text_content().strip()
    return text if text else None

def parse_cartoon_description(text):
    if not text:
        return None, None

    text = text.strip()

    if text.endswith(" -"):
        title = text[:-2].strip()
        return title or None, None

    if " - " in text:
        title, author = text.split(" - ", 1)

        return (
            title.strip() or None,
            author.strip() or None
        )

    return text, None


def scrape_entertainment(page):
    page.goto(f"{BASE_URL}/entertainment")
    page.wait_for_load_state("domcontentloaded")

    page.locator("div.category").first.wait_for(
        state="visible",
        timeout=15_000
    )

    # i only found page-level category and not the article level
    category_el = page.locator(".category-name a")
    category = (
        category_el.text_content().strip() if category_el.count() else None
    )

    cards = page.locator("div.category")
    print(f"[debug] Found {cards.count()} article cards")

    # if cards:
    #     print(f"[debug] First card HTML:\n{cards[0].inner_html()[:500]}\n") #prints raw html of first card (can use this to debug if selectors aren't working)

    page_url = page.url
    results = []

    for i in range(min(cards.count(), 5)):
        card = cards.nth(i)
        title_el = card.locator("h2 a")
        title = title_el.text_content().strip() if title_el.count() else None

        image_url = extract_image_url(card, page_url)
        # category = extract_category(card)
        author = extract_author(card)

        results.append({
            "title": title,
            "image_url": image_url,
            "category": category,
            "author": author,
        })

    return results


def scrape_cartoon(page):
    page.goto(f"{BASE_URL}/cartoon")
    # page.wait_for_selector(
    #     ".cartoon-wrapper",
    #     timeout=15_000
    # )

    page_url = page.url

    cards = page.locator(".cartoon-wrapper")
    cards.first.wait_for(
        state="visible",
        timeout=15_000
    )

    print(f"[debug] Found {cards.count()} cartoon cards!")

    if cards.count() == 0:
        return {
            "title": None,
            "image_url": None,
            "author": None
        }

    card = cards.first # select the latest one

        # Description contains title and optional author.
    description_el = card.locator(
        ".cartoon-description > p"
    )

    description = (
        description_el.text_content().strip()
        if description_el.count() else None
    )

    title, author = parse_cartoon_description(description)

    image_el = card.locator(".cartoon-image img")
    image_url = None
    if image_el.count():
        raw_url = image_el.get_attribute("src")
        image_url = make_absolute(raw_url, page_url)

    return {
        "title": title,
        "image_url": image_url,
        "author": author
    }


def main():
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=False)
        context = browser.new_context(
            viewport={"width": 1280, "height": 900},
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/120.0.0.0 Safari/537.36"
            ),
        )

        page = context.new_page()

        try:
            entertainment = scrape_entertainment(page)
            cartoon = scrape_cartoon(page)

            output = {
                "entertainment_news": entertainment,
                "cartoon_of_the_day": cartoon,
            }

            with open("output.json", "w", encoding="utf-8") as f:
                json.dump(output, f, ensure_ascii=False, indent=2)

            print("output.json is written!!!!")

        finally:
            browser.close()

if __name__ == "__main__":
    main()
