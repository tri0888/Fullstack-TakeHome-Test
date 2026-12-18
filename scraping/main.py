from scraping.src.app.fetch_articles import fetch_articles
from scraping.src.app.save_article import content_hash, save_article

def main():
    articles = fetch_articles()

    for article in articles:
        path, md = save_article(article)
        print(f"{content_hash(md)[:12]}  {path}")

    print(f"Saved {len(articles)} articles to articles/")

if __name__ == "__main__":
    main()
