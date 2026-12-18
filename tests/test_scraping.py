from types import SimpleNamespace

from bs4 import BeautifulSoup

import scraping.src.app.fetch_articles as fetch_module
from scraping.src.app.save_article import content_hash, html_to_markdown, save_article
from scraping.src.components.handle_headings import handle_headings, heading_anchor
from scraping.src.components.handle_tags import full_url, handle_tags

def soup_of(html):
    return BeautifulSoup(html, "html.parser")

def test_full_url_makes_relative_links_absolute():
    assert full_url("/hc/en-us/articles/1") == "https://support.optisigns.com/hc/en-us/articles/1"
    assert full_url("//cdn.example.com/a.png") == "https://cdn.example.com/a.png"
    assert full_url("https://example.com/x") == "https://example.com/x"
    assert full_url("#section") == "#section"

def test_handle_tags_removes_junk_spans_and_styles():
    soup = soup_of('<script>x()</script><style>p{}</style><p style="color:red">A <span>B</span></p>')
    handle_tags(soup)
    assert str(soup) == "<p>A B</p>"

def test_handle_tags_turns_videos_into_links():
    soup = soup_of(
        '<iframe src="//www.youtube-nocookie.com/embed/abc?si=1"></iframe>'
        '<iframe src="https://www.canva.com/design/X/view?embed"></iframe>'
        '<iframe src="https://fast.wistia.com/embed/iframe/w1"></iframe>'
        '<video title="Intro"><source src="/hc/article_attachments/9"></video>'
    )
    handle_tags(soup)
    links = [(a.string, a["href"]) for a in soup("a")]
    assert links == [
        ("YouTube video", "https://www.youtube.com/watch?v=abc"),
        ("Canva video", "https://www.canva.com/design/X/view"),
        ("Wistia video", "https://fast.wistia.com/embed/iframe/w1"),
        ("Intro", "https://support.optisigns.com/hc/article_attachments/9"),
    ]

def test_handle_tags_drops_non_video_iframe_after_a_video():
    soup = soup_of('<iframe src="https://www.youtube.com/embed/abc"></iframe><iframe src="https://maps.google.com/x"></iframe>')
    handle_tags(soup)
    assert len(soup("a")) == 1
    assert not soup("iframe")

def test_heading_anchor_matches_markdown_viewers():
    assert heading_anchor("What You'll Need") == "what-youll-need"
    assert heading_anchor("  Step 1:  Setup  ") == "step-1-setup"

def test_handle_headings_points_toc_links_at_headings():
    soup = soup_of(
        '<a href="#Need">Need</a><a href="#Second">Again</a>'
        '<a name="Need"></a><h2>What You\'ll Need</h2>'
        '<h2>Steps</h2><a name="Second"></a><h2>Steps</h2>'
    )
    handle_headings("Title", soup)
    assert [a["href"] for a in soup("a", href=True)] == ["#what-youll-need", "#steps-1"]

def test_handle_headings_unwraps_links_with_nowhere_to_go():
    soup = soup_of('<a href="#Missing">Gone</a><a href="#Para">Para</a><a name="Para"></a><p>Just text</p>')
    handle_headings("", soup)
    assert not soup("a", href=True)
    assert "Gone" in soup.get_text()

def test_handle_headings_counts_the_title_heading():
    soup = soup_of('<a href="#S">Go</a><a name="S"></a><h2>Hello</h2>')
    handle_headings("Hello", soup)
    assert soup.a["href"] == "#hello-1"

def test_html_to_markdown_cleans_blank_lines():
    md = html_to_markdown("<h2>A</h2><p></p><p></p><p>B</p>")
    assert md == "## A\n\nB\n"

def test_save_article_writes_header_and_file(tmp_path, article):
    path, md = save_article(article, out_dir=tmp_path)
    assert path.endswith("7-hello-world-first-steps.md")
    assert md.startswith(
        "# Hello World: First Steps!\n"
        "Article URL: https://support.optisigns.com/hc/en-us/articles/7-Hello-World\n"
        "Last updated: 2026-12-01T10:00:00Z\n\n"
    )
    raw = open(path, "rb").read()
    assert b"\r\n" not in raw
    assert raw.decode("utf-8") == md

def test_content_hash_changes_only_when_content_changes():
    assert content_hash("abc") == content_hash("abc")
    assert content_hash("abc") != content_hash("abd")

def test_fetch_articles_follows_next_page(monkeypatch):
    pages = {
        fetch_module.URL: {"articles": [{"id": 1}], "next_page": "page2"},
        "page2": {"articles": [{"id": 2}], "next_page": None},
    }
    response = lambda url: SimpleNamespace(json=lambda: pages[url], raise_for_status=lambda: None)
    monkeypatch.setattr(fetch_module.requests, "get", lambda url, timeout: response(url))
    assert [a["id"] for a in fetch_module.fetch_articles()] == [1, 2]
