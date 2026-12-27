import requests
from bs4 import BeautifulSoup

URL = "https://www.bbc.com/news"
headers = {"User-Agent": "Mozilla/5.0"}

page = requests.get(URL, headers=headers, timeout=10)
page.raise_for_status()  # check status code before parsing

soup = BeautifulSoup(page.text, "html.parser")
items = soup.find_all("h2")  # replace with the exact tag/selector you found

headlines = []
for item in items:
    text = item.get_text(strip=True)
    if text and text not in headlines:
        headlines.append(text)
    if len(headlines) == 5:
        break

for i, headline in enumerate(headlines, 1):
    print(f"{i}. {headline}")

if len(headlines) < 5:
    print(f"(Only found {len(headlines)} headlines)")