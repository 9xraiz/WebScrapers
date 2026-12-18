from curl_cffi import requests 
from playwright.sync_api import sync_playwright
import re 
import pandas as pd 
import time 

start = time.time()

with sync_playwright() as playwright:
    browser = playwright.chromium.launch(channel="chrome",headless=False)
    page = browser.new_page()
    page.goto("https://www.zepto.com/", wait_until="networkidle")
    page.wait_for_timeout(2000)
    browser_cookies = {
        cookie["name"]: cookie["value"]
        for cookie in page.context.cookies()
    }
    browser.close()

session = requests.Session(impersonate="chrome")

headers = {
    'accept': 'application/json, text/plain, */*',
    'accept-language': 'en-US,en;q=0.9',
    'app_sub_platform': 'WEB',
    'app_version': '18.3.10',
    'appversion': '18.3.10',
    'auth_from_cookie': 'true',
    'auth_revamp_flow': 'v2',
    'device_id': '9f355c04-59b2-4bb5-b100-6cc476f0f8c3',
    'deviceid': '9f355c04-59b2-4bb5-b100-6cc476f0f8c3',
    'marketplace_type': 'SUPER_SAVER',
    'origin': 'https://www.zepto.com',
    'platform': 'WEB',
    'priority': 'u=1, i',
    'referer': 'https://www.zepto.com/',
    'request-signature': '20885864645cf767a053aa18759e90da65c283c81366a3c600636e7943bb6438',
    'request_id': '820e6fe3-2f5c-4a6c-aacd-81d4e28e82b8',
    'requestid': '820e6fe3-2f5c-4a6c-aacd-81d4e28e82b8',
    'sec-fetch-dest': 'empty',
    'sec-fetch-mode': 'cors',
    'sec-fetch-site': 'same-site',
    'session_id': 'cee39bfe-2e82-44aa-8d85-dfdba6879157',
    'sessionid': 'cee39bfe-2e82-44aa-8d85-dfdba6879157',
    'source': 'DIRECT',
    'store_etas': '{"55b244f4-1068-4dfc-be57-0aee061bc311":10,"56d50978-df14-48ba-aec8-79644b36fd6a":14}',
    'store_id': '55b244f4-1068-4dfc-be57-0aee061bc311',
    'store_ids': '55b244f4-1068-4dfc-be57-0aee061bc311,56d50978-df14-48ba-aec8-79644b36fd6a',
    'storeid': '55b244f4-1068-4dfc-be57-0aee061bc311',
    'tenant': 'ZEPTO',
    'x-csrf-secret': 'AIdCJb4YaTE',
    'x-timezone': '693935b0ebfdaa02128513884fd0e85860373b16a3161f881fed8069be4f1e1e',
    'x-widget-id': '019f0925-0b55-7826-873c-24f0e9704be0',
    'x-without-bearer': 'true',
    'x-xsrf-token': '3a4i6Dqec3kPRVaHKvl2i:SucxfNI1HVOCHntHe7PZ1AZFI-s.YghDBDT6oINfea2mMOjlBBFonEZHHPrwm+fPoykraUM',
}

cookies = browser_cookies
session.headers.update(headers)
session.cookies.update(cookies)

page_no = 1

main = []
while True:
    params = {
        'query': 'chocolate',
        'mode': 'AUTOSUGGEST',
        'pageNumber': page_no,
    }
    page_no += 1
    
    response = session.get(
        'https://bff-gateway.zepto.com/search-federator-service/api/v1/search',
        params=params
    )
    if response.status_code == 200: 
        data = response.json()
        try:
            for widget in data.get("layout") or []:
                items = widget.get("data", {}).get("resolver", {}).get("data", {}).get("items") or []
                for item in items:
                    product_response = item["productResponse"]
                    product = product_response["product"]
                    variant = product_response["productVariant"]

                    name = product.get("name", "N/A")
                    slug = product.get("slug") or re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")
                    pvid = variant.get("id") or product_response.get("objectId")
                    link = f"https://www.zepto.com/pn/{slug}/pvid/{pvid}" if pvid else "N/A"

                    main_dict = {
                        "Title": name,
                        "Brand": product.get("brand", "N/A"),
                        "Pack": variant.get("formattedPacksize", "N/A"),
                        "MRP": product_response.get("mrp", 0) / 100,
                        "Price": product_response.get("sellingPrice", 0) / 100,
                        "Discount": product_response.get("discountPercent", 0),
                        "Link": link,
                    }
                    main.append(main_dict)
        except Exception as e:
            print("SOMETHING WENT WRONG , ERROR: ",e)
            continue
        if data.get("hasReachedEnd"): break 

    else:
        print("ERROR , STATUS: ",response.status_code)
        break

df = pd.DataFrame(main).drop_duplicates(ignore_index=True)
print(f"scraped {len(df)} products in {time.time() - start:.2f} seconds")
print(df)
df.to_excel("Chocolates.xlsx",index=False)


