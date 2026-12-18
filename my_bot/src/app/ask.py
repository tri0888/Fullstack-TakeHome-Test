import os

from google.genai import types

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""

def ask(client, store, model, question):
    response = client.models.generate_content(
        model=model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[store.name]))],
        ),
    )

    meta = response.candidates[0].grounding_metadata
    chunks = []
    if meta and meta.grounding_chunks:
        chunks = meta.grounding_chunks

    sources = []
    for chunk in chunks:
        title = chunk.retrieved_context.title if chunk.retrieved_context else None
        if not title or title in [t for t, _ in sources]:
            continue

        url = ""
        path = os.path.join("articles", title)
        if os.path.exists(path):
            for line in open(path, encoding="utf-8"):
                if line.startswith("Article URL:"):
                    url = line.split(":", 1)[1].strip()
                    break
        sources.append((title, url))

    return response.text, sources
