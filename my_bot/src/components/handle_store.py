def handle_store(client, display_name):
    for store in client.file_search_stores.list():
        if store.display_name == display_name:
            return store
    return client.file_search_stores.create(config={"display_name": display_name})
