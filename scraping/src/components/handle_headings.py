import re

HEADINGS = ["h1", "h2", "h3", "h4", "h5", "h6"]

def heading_anchor(text):
    text = " ".join(text.split()).lower()
    return re.sub(r"[^\w\- ]", "", text).replace(" ", "-")

def handle_headings(title, soup):
    count = {heading_anchor(title): 1} if title else {}
    anchors = {}
    for h in soup(HEADINGS):
        a = heading_anchor(h.get_text())
        n = count.get(a, 0)
        anchors[id(h)] = f"{a}-{n}" if n else a
        count[a] = n + 1

    for link in soup("a", href=True):
        name = link["href"][1:].replace("&amp;", "&")
        if not link["href"].startswith("#") or not name:
            continue

        marker = soup.find(attrs={"name": name}) or soup.find(id=name)
        text = marker.find_next(string=lambda s: s.strip()) if marker else None
        heading = text.find_parent(HEADINGS) if text else None

        if heading:
            link["href"] = "#" + anchors[id(heading)]
        elif name not in anchors.values():
            link.unwrap()
