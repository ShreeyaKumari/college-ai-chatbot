import requests
from bs4 import BeautifulSoup
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

BASE_URL = "https://rvce.edu.in"

PAGES = [
    "",
    "/about-us",
    "/academics",
    "/departments",
    "/library",
    "/admissions"
]

all_text = []

for page in PAGES:
    url = BASE_URL + page
    print("Scraping:", url)

    response = requests.get(url, verify=False, timeout=20)
    soup = BeautifulSoup(response.text, "html.parser")

    for tag in soup(["script", "style", "noscript"]):
        tag.decompose()

    text = soup.get_text(separator="\n")
    lines = [line.strip() for line in text.splitlines() if len(line.strip()) > 20]

    all_text.extend(lines)

clean_text = "\n".join(dict.fromkeys(all_text))  # remove duplicates

with open("college_website_data.txt", "w", encoding="utf-8") as f:
    f.write(clean_text)

print("✅ Website data collected from multiple pages")
