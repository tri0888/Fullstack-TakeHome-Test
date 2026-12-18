import sys

from google import genai

from my_bot import config
from my_bot.src.app.ask import ask
from my_bot.src.components.handle_store import handle_store

def main():
    question = " ".join(sys.argv[1:]) or "How do I add a YouTube video?"

    client = genai.Client(api_key=config.API_KEY)
    store = handle_store(client, config.STORE_NAME, create=False)
    if not store or not store.active_documents_count:
        print(f"Store '{config.STORE_NAME}' has no documents. Run: python main.py")
        return

    answer, sources = ask(client, store, config.MODEL, question)
    print(f"Q: {question}\n")
    print(answer)
    print("\nSources:")
    for title, url in sources:
        print(f"- {title}  {url}")
    if not sources:
        print("- (no grounding sources returned)")

if __name__ == "__main__":
    main()
