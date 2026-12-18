def handle_store(client, display_name, create=True):
    for store in client.file_search_stores.list():
        if store.display_name == display_name:
            return store
    if not create:
        return None
    return client.file_search_stores.create(config={"display_name": display_name})
