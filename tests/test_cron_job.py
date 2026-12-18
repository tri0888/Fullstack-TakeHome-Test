import copy

import pytest

import cron_job.src.app.run as run_module
import main
from cron_job.src.components.plan_delta import plan_delta
from my_bot import config

def test_plan_delta_splits_into_groups():
    scraped = {"1": {"hash": "a"}, "2": {"hash": "b"}, "3": {"hash": "c"}}
    existing = {"1": {"name": "d/1", "hash": "a"}, "2": {"name": "d/2", "hash": "old"}, "9": {"name": "d/9", "hash": "z"}}
    assert plan_delta(scraped, existing) == {"added": ["3"], "updated": ["2"], "skipped": ["1"], "removed": ["9"]}

def test_plan_delta_with_nothing():
    assert plan_delta({}, {}) == {"added": [], "updated": [], "skipped": [], "removed": []}

@pytest.fixture
def job(monkeypatch, tmp_path, client):
    monkeypatch.chdir(tmp_path)
    monkeypatch.setattr(run_module.genai, "Client", lambda api_key: client)
    monkeypatch.setattr(config, "MAX_ARTICLES", 0)

    def start(articles, max_articles=0):
        monkeypatch.setattr(run_module, "fetch_articles", lambda: articles)
        monkeypatch.setattr(config, "MAX_ARTICLES", max_articles)
        client.calls.clear()
        return run_module.run()

    return start

def make_articles(article, count):
    articles = []
    for i in range(1, count + 1):
        a = copy.deepcopy(article)
        a["id"], a["title"] = i, f"Article {i}"
        articles.append(a)
    return articles

def test_run_adds_then_skips(job, client, article, capsys):
    articles = make_articles(article, 3)

    assert job(articles) == 0
    assert [c[0] for c in client.calls] == ["create_store", "upload", "upload", "upload"]

    assert job(articles) == 0
    assert client.calls == []
    assert "added=0 updated=0 skipped=3 removed=0" in capsys.readouterr().out

def test_run_uploads_new_version_before_deleting_old(job, client, article, capsys):
    articles = make_articles(article, 2)
    job(articles)
    old_name = next(iter(client.file_search_stores.documents.docs))

    articles[0]["body"] += "<p>changed</p>"
    job(articles)

    assert client.calls == [("upload", "1-article-1.md"), ("delete", old_name)]
    assert len(client.file_search_stores.documents.docs) == 2
    assert "added=0 updated=1 skipped=1" in capsys.readouterr().out

def test_run_logs_removed_but_not_when_limited(job, article, capsys):
    articles = make_articles(article, 3)
    job(articles)

    job(articles[:2])
    assert "removed=1" in capsys.readouterr().out

    job(articles, max_articles=1)
    assert "removed=n/a" in capsys.readouterr().out

def test_main_exits_with_zero(job, article, monkeypatch):
    monkeypatch.setattr(run_module, "fetch_articles", lambda: make_articles(article, 1))
    with pytest.raises(SystemExit) as exit_info:
        main.main()
    assert exit_info.value.code == 0
