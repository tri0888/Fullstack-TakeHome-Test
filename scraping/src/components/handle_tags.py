BASE_URL = "https://support.optisigns.com"

def full_url(url):
    if url.startswith("//"):
        return "https:" + url
    if url.startswith("/"):
        return BASE_URL + url
    return url

def handle_tags(soup):
    for tag in soup(href=True):
        tag["href"] = full_url(tag["href"])
    for tag in soup(src=True):
        tag["src"] = full_url(tag["src"])

    for tag in soup(["iframe", "video"]):
            src = tag.get("src")
            if not src and tag.find("source"):
                src = tag.find("source").get("src")
            if not src:
                continue

            label, url = None, None
            if tag.name == "video":
                label, url = "Video", src
            elif "youtube" in src and "/embed/" in src:
                video_id = src.split("/embed/")[1].split("?")[0]
                label, url = "YouTube video", "https://www.youtube.com/watch?v=" + video_id
            elif "canva.com" in src:
                label, url = "Canva video", src.replace("?embed", "")
            elif "wistia" in src:
                label, url = "Wistia video", src
    
            if not url:
                continue
    
            p = soup.new_tag("p")
            p.append("Video: ")
            a = soup.new_tag("a", href=url)
            a.string = tag.get("title") or label
            p.append(a)
            tag.replace_with(p)

    for tag in soup(["script", "style", "iframe"]):
        tag.decompose()
    for span in soup("span"):
        span.unwrap()
    for tag in soup(style=True):
        del tag["style"]