from google import genai

from cron_job.src.components.plan_delta import plan_delta
from my_bot import config
from my_bot.src.components.list_existing import list_existing
from my_bot.src.components.handle_document import estimate_chunks, handle_document
from my_bot.src.components.handle_store import handle_store
from scraping.src.app.fetch_articles import fetch_articles
from scraping.src.app.save_article import content_hash, save_article

def run():
    articles = fetch_articles()
    if config.MAX_ARTICLES:
        articles = articles[:config.MAX_ARTICLES]

    scraped = {}
    for article in articles:
        path, md = save_article(article)
        scraped[str(article["id"])] = {"path": path, "hash": content_hash(md), "chunks": estimate_chunks(md)}

    client = genai.Client(api_key=config.API_KEY)
    store = handle_store(client, config.STORE_NAME)
    existing = list_existing(client, store)
    delta = plan_delta(scraped, existing)

    chunks = 0
    for article_id in delta["added"] + delta["updated"]:
        item = scraped[article_id]
        handle_document(client, store, item["path"], article_id, item["hash"])
        if article_id in existing:
            client.file_search_stores.documents.delete(name=existing[article_id]["name"], config={"force": True})
            print(f"updated {item['path']}")
        else:
            print(f"added {item['path']}")
        chunks += item["chunks"]

    if config.MAX_ARTICLES:
        removed = "n/a"
    else:
        removed = len(delta["removed"])
        for article_id in delta["removed"]:
            print(f"removed on web: {article_id}")

    print(
        f"added={len(delta['added'])} updated={len(delta['updated'])} "
        f"skipped={len(delta['skipped'])} removed={removed} chunks≈{chunks}"
    )
    return 0
