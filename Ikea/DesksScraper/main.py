from selectolax.lexbor import LexborHTMLParser 
from playwright.sync_api import Playwright , sync_playwright 
import pandas as pd 
import time , random

start = time.time()

def scrape(html):   
    main = []
    tree = LexborHTMLParser(html)
    full = tree.css("div.plp-mastercard.plp-fragment-wrapper")
    for desk in full:
        try:
            title_tag = desk.css_first("div.plp-price-module__information")
            title = title_tag.css_first("span.plp-text.plp-typography-label-m").text(strip=True) if title_tag and title_tag.css_first("span.plp-text.plp-typography-label-m") else "N/A"
            brand_tag = title_tag.css_first("a.plp-price-module__product-link")
            link = brand_tag.attributes.get("href") if brand_tag else "N/A"
            brand = brand_tag.text(strip=True) if brand_tag else "N/A"
            price = desk.css_first("span.plp-price__integer").text(strip=True) if desk.css_first("span.plp-price__integer") else "N/A"


            main_dict = {"Brand":brand,"Name":title,"Price":price,"Link":link}
            main.append(main_dict)
        except:
            continue
    return main
     
with sync_playwright() as p:
    bws = p.chromium.launch(channel="chrome",headless=True)
    context = bws.new_context()
    context.route("**/*.{png,jpg,jpeg,webp}", lambda route: route.abort())
    page = context.new_page()
    url = "https://www.ikea.com/in/en/search/?q=desks&page=1"
    page.goto(url)
    page.wait_for_selector("div.plp-mastercard.plp-fragment-wrapper")

    show_more = page.get_by_role("link", name="Results list Show more")
    while show_more.count() > 0:
        count = page.locator("div.plp-mastercard.plp-fragment-wrapper").count()
        show_more.click()
        time.sleep(random.uniform(1.5,2.5))

    df = pd.DataFrame(scrape(page.content())).drop_duplicates()

    context.close(); bws.close()

print(f"scraped {len(df)} products in {time.time() - start:.2f} seconds")
print(df)
df.to_excel("Desks.xlsx",index=False)