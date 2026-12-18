import os

ENV_PATH = os.path.join(os.path.dirname(__file__), ".env")

if os.path.exists(ENV_PATH):
    for line in open(ENV_PATH, encoding="utf-8"):
        key, _, value = line.strip().partition("=")
        if key and not key.startswith("#"):
            os.environ.setdefault(key, value)

API_KEY = os.environ.get("GEMINI_API_KEY") or os.environ.get("API_KEY")
MAX_ARTICLES = int(os.environ.get("MAX_ARTICLES") or 0)
STORE_NAME = os.environ.get("STORE_DISPLAY_NAME") or "kb-articles"
MODEL = os.environ.get("GEMINI_MODEL") or "gemini-3.5-flash"
