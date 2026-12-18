import requests

from scraping.src.app.save_article import content_hash, save_article

def main():
    url = "https://support.optisigns.com/api/v2/help_center/en-us/articles.json?per_page=100"
    articles = []
    while url:
        data = requests.get(url).json()
        articles += data["articles"]
        url = data["next_page"]

    for article in articles:
        path, md = save_article(article)
        print(f"{content_hash(md)[:12]}  {path}")

    print(f"Saved {len(articles)} articles to articles/")

if __name__ == "__main__":
    main()
