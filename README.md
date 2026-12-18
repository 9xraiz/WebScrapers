# WebScrapers

I scraped many websites via reverse engineering and HTML parsing in this repository. The libraries I used for these projects:

1. `curl_cffi` / `requests`
2. `asyncio`
3. `selectolax`
4. `BeautifulSoup`
5. `Playwright`
6. `Pandas`
7. `regex`
8. `time` and `random`

## Projects

| Site | Folder | Approach | Output |
| :--- | :--- | :--- | :--- |
| **Zepto** | `zepto/ChocolateScraper` | API / Reverse Engineering | `Chocolates.xlsx` |
| **IKEA India** | `Ikea/DesksScraper` | Playwright + `selectolax` (Dynamic Pagination) | `Desks.xlsx` (372 items) |

