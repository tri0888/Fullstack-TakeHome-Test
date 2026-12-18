import itertools
from types import SimpleNamespace

import pytest

import my_bot.src.components.handle_document as handle_document_module

class FakeDocuments:
    def __init__(self, calls):
        self.docs = {}
        self.calls = calls

    def list(self, parent):
        return list(self.docs.values())

    def delete(self, name, config):
        self.calls.append(("delete", name))
        del self.docs[name]

class FakeStores:
    def __init__(self, calls):
        self.stores = []
        self.calls = calls
        self.documents = FakeDocuments(calls)
        self.ids = itertools.count()

    def list(self):
        return list(self.stores)

    def create(self, config):
        self.calls.append(("create_store", config["display_name"]))
        store = SimpleNamespace(name=f"fileSearchStores/{len(self.stores)}", display_name=config["display_name"])
        self.stores.append(store)
        return store

    def upload_to_file_search_store(self, file, file_search_store_name, config):
        name = f"documents/{next(self.ids)}"
        self.calls.append(("upload", config["display_name"]))
        meta = [SimpleNamespace(key=m["key"], string_value=m["string_value"]) for m in config["custom_metadata"]]
        self.documents.docs[name] = SimpleNamespace(name=name, display_name=config["display_name"], custom_metadata=meta)
        return SimpleNamespace(done=False, error=None, response=SimpleNamespace(document_name=name))

class FakeOperations:
    def __init__(self):
        self.error = None

    def get(self, op):
        return SimpleNamespace(done=True, error=self.error, response=op.response)

class FakeClient:
    def __init__(self):
        self.calls = []
        self.file_search_stores = FakeStores(self.calls)
        self.operations = FakeOperations()

@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(handle_document_module.time, "sleep", lambda seconds: None)
    return FakeClient()

@pytest.fixture
def article():
    return {
        "id": 7,
        "title": "Hello World: First Steps!",
        "html_url": "https://support.optisigns.com/hc/en-us/articles/7-Hello-World",
        "updated_at": "2026-12-01T10:00:00Z",
        "body": "<h2>Intro</h2><p>Some <span>text</span> here.</p>",
    }
