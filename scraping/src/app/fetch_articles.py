import requests

URL = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json?per_page=100"

def fetch_articles():
    url = URL
    articles = []
    while url:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        data = response.json()
        articles += data["articles"]
        url = data["next_page"]
    return articles
