from types import SimpleNamespace

import pytest

from my_bot.src.app.ask import SYSTEM_PROMPT, ask
from my_bot.src.components.handle_document import CHUNK_TOKENS, estimate_chunks, handle_document
from my_bot.src.components.handle_store import handle_store
from my_bot.src.components.list_existing import list_existing

def test_handle_store_reuses_store_with_same_name(client):
    first = handle_store(client, "articles")
    second = handle_store(client, "articles")
    assert first is second
    assert client.calls == [("create_store", "articles")]

def test_handle_store_can_skip_creating(client):
    assert handle_store(client, "articles", create=False) is None
    assert client.calls == []

def test_handle_document_uploads_with_metadata_and_waits(client, tmp_path):
    path = tmp_path / "7-hello.md"
    path.write_text("hello", encoding="utf-8")
    store = handle_store(client, "articles")

    name = handle_document(client, store, str(path), 7, "abc")

    doc = client.file_search_stores.documents.docs[name]
    assert doc.display_name == "7-hello.md"
    assert {m.key: m.string_value for m in doc.custom_metadata} == {"article_id": "7", "content_hash": "abc"}

def test_handle_document_raises_when_upload_fails(client, tmp_path):
    path = tmp_path / "7-hello.md"
    path.write_text("hello", encoding="utf-8")
    client.operations.error = "boom"
    with pytest.raises(RuntimeError):
        handle_document(client, handle_store(client, "articles"), str(path), 7, "abc")

def test_list_existing_reads_metadata_and_skips_docs_without_it(client):
    docs = client.file_search_stores.documents.docs
    docs["d/1"] = SimpleNamespace(name="d/1", custom_metadata=[
        SimpleNamespace(key="article_id", string_value="7"),
        SimpleNamespace(key="content_hash", string_value="abc"),
    ])
    docs["d/2"] = SimpleNamespace(name="d/2", custom_metadata=None)
    assert list_existing(client, SimpleNamespace(name="s")) == {"7": {"name": "d/1", "hash": "abc"}}

def test_estimate_chunks():
    assert estimate_chunks("") == 1
    assert estimate_chunks("word " * CHUNK_TOKENS) == 1
    assert estimate_chunks("word " * CHUNK_TOKENS * 3) > 1

def test_ask_sends_prompt_and_returns_unique_sources(monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "articles").mkdir()
    (tmp_path / "articles" / "7-hello.md").write_text("# Hello\nArticle URL: https://x/7\n", encoding="utf-8")

    sent = {}
    chunk = lambda title: SimpleNamespace(retrieved_context=SimpleNamespace(title=title))
    response = SimpleNamespace(
        text="answer",
        candidates=[SimpleNamespace(grounding_metadata=SimpleNamespace(
            grounding_chunks=[chunk("7-hello.md"), chunk("7-hello.md"), chunk("8-other.md")]
        ))],
    )
    client = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kwargs: sent.update(kwargs) or response))

    answer, sources = ask(client, SimpleNamespace(name="fileSearchStores/1"), "model-x", "How?")

    assert answer == "answer"
    assert sources == [("7-hello.md", "https://x/7"), ("8-other.md", "")]
    assert sent["model"] == "model-x"
    assert sent["config"].system_instruction == SYSTEM_PROMPT
    assert sent["config"].tools[0].file_search.file_search_store_names == ["fileSearchStores/1"]

def test_ask_handles_missing_grounding_metadata():
    response = SimpleNamespace(text="answer", candidates=[SimpleNamespace(grounding_metadata=None)])
    client = SimpleNamespace(models=SimpleNamespace(generate_content=lambda **kwargs: response))
    assert ask(client, SimpleNamespace(name="s"), "m", "q") == ("answer", [])
