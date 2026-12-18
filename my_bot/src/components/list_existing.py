def list_existing(client, store):
    existing = {}
    for doc in client.file_search_stores.documents.list(parent=store.name):
        meta = {m.key: m.string_value for m in doc.custom_metadata or []}
        if "article_id" in meta:
            existing[meta["article_id"]] = {"name": doc.name, "hash": meta.get("content_hash")}
    return existing
