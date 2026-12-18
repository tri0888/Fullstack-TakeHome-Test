import os
import time

CHUNK_TOKENS = 300
CHUNK_OVERLAP = 40

def estimate_chunks(text):
    words = len(text.split())
    step = CHUNK_TOKENS - CHUNK_OVERLAP
    return max(1, -(-(words - CHUNK_OVERLAP) // step))

def handle_document(client, store, path, article_id, content_hash):
    op = client.file_search_stores.upload_to_file_search_store(
        file=path,
        file_search_store_name=store.name,
        config={
            "display_name": os.path.basename(path),
            "mime_type": "text/markdown",
            "custom_metadata": [
                {"key": "article_id", "string_value": str(article_id)},
                {"key": "content_hash", "string_value": content_hash},
            ],
            "chunking_config": {
                "white_space_config": {
                    "max_tokens_per_chunk": CHUNK_TOKENS,
                    "max_overlap_tokens": CHUNK_OVERLAP,
                }
            },
        },
    )
    while not op.done:
        time.sleep(2)
        op = client.operations.get(op)
    if op.error:
        raise RuntimeError(f"Upload failed for {path}: {op.error}")
    return op.response.document_name
