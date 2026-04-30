import requests
from bs4 import BeautifulSoup

def get_news():
    url = "https://aljazeera.com"
    headers = {"User-Agent": "Mozilla/5.0"}
    
    response = requests.get(url, headers=headers)
    soup = BeautifulSoup(response.text, "html.parser")
    
    headlines = soup.find_all("h2")
    
    print("=== Al Jazeera Latest News ===")
    count = 0
    for h in headlines:
        text = h.text.strip()
        if len(text) > 20:
            count += 1
            print(count, "-", text)
        if count == 10:
            break

get_news()