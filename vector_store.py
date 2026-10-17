import shutil
from pathlib import Path
from langchain_chroma import Chroma

import config
from embeddings import get_embeddings

import time

def store_documents(chunks: list, batch_size: int = 20, delay_seconds: int = 25) -> int:
    """Embed and store chunks in batches to stay under the free-tier rate limit."""
    if Path(config.DB_DIR).exists():
        shutil.rmtree(config.DB_DIR)

    store = Chroma(
        persist_directory=config.DB_DIR,
        embedding_function=get_embeddings(),
        collection_name=config.COLLECTION_NAME,
    )

    for i in range(0, len(chunks), batch_size):
        batch = chunks[i : i + batch_size]
        attempt = 0
        while True:
            try:
                store.add_documents(batch)
                break
            except Exception as e:
                attempt += 1
                if attempt > 3:
                    raise
                print(f"  Rate limited, retrying batch {i // batch_size + 1} in {delay_seconds}s... ({e.__class__.__name__})")
                time.sleep(delay_seconds)

        print(f"  Embedded batch {i // batch_size + 1}/{-(-len(chunks) // batch_size)}")
        time.sleep(2)   # small pause between successful batches too

    return len(chunks)

def get_retriever(k: int):
    if not Path(config.DB_DIR).exists():
        raise SystemExit(f"No vector store found at ./{config.DB_DIR}. Run ingestion first.")
    store = Chroma(
        persist_directory=config.DB_DIR,
        embedding_function=get_embeddings(),
        collection_name=config.COLLECTION_NAME,
    )
    return store.as_retriever(search_kwargs={"k": k or config.RETRIEVER_K})