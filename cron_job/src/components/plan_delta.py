def plan_delta(scraped, existing):
    delta = {"added": [], "updated": [], "skipped": [], "removed": []}
    for article_id, item in scraped.items():
        old = existing.get(article_id)
        if not old:
            delta["added"].append(article_id)
        elif old["hash"] != item["hash"]:
            delta["updated"].append(article_id)
        else:
            delta["skipped"].append(article_id)

    delta["removed"] = [article_id for article_id in existing if article_id not in scraped]
    return delta
