import hashlib
import os
import re

from bs4 import BeautifulSoup
from markdownify import markdownify

from scraping.src.components.handle_tags import handle_tags
from scraping.src.components.handle_headings import handle_headings

def html_to_markdown(body, title=""):
    soup = BeautifulSoup(body or "", "html.parser")
    
    handle_tags(soup)
    handle_headings(title, soup)
    
    md = markdownify(str(soup), heading_style="ATX")
    md = re.sub(r"^[ \t]+$", "", md, flags=re.MULTILINE)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md.strip() + "\n"

def content_hash(md):
    return hashlib.sha256(md.encode("utf-8")).hexdigest()

def save_article(article, out_dir="articles"):
    header = (
        f"# {article['title']}\n"
        f"Article URL: {article['html_url']}\n"
        f"Last updated: {article['updated_at']}\n"
    )
    md = header + "\n" + html_to_markdown(article["body"], article["title"])
    slug = re.sub(r"[^a-z0-9]+", "-", article["title"].lower()).strip("-")[:80].rstrip("-")
    path = os.path.join(out_dir, f"{article['id']}-{slug}.md")

    os.makedirs(out_dir, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(md)
    return path, md