from pdf_extractor import load_pdf_documents
import config
from vector_store import store_documents

from langchain_text_splitters import RecursiveCharacterTextSplitter


# Table docs are already split row-wise (with header repeated) by table_to_markdown_chunks,
# so running them through a character-based splitter would cut rows mid-way and corrupt the Markdown table.
def split_documents(documents: list) -> list:
    """Split text-type Documents further; leave table-type Documents untouched."""
    text_docs = [d for d in documents if d.metadata["type"] == "text"]
    table_docs = [d for d in documents if d.metadata["type"] == "table"]

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.TEXT_CHUNK_SIZE,
        chunk_overlap=config.TEXT_CHUNK_OVERLAP,
    )
    split_text_docs = splitter.split_documents(text_docs)

    return split_text_docs + table_docs


#section detection
import re

SECTION_PATTERN = re.compile(
    r"^\s*((?:GOVERN|MAP|MEASURE|MANAGE)?\s?\d+\.\d+|Appendix\s[A-Z])\b"
)


def detect_section(text: str) -> str | None:
    """Best-effort section label: only matches if the pattern appears at the very
    start of the chunk (a real heading), not referenced mid-sentence further in."""
    match = SECTION_PATTERN.match(text.strip()[:60])
    return match.group(1).strip() if match else None



def add_section_metadata(documents: list) -> list:
    for doc in documents:
        doc.metadata["section"] = detect_section(doc.page_content)
    return documents

def ingest() -> int:
    all_docs = []
    for doc in config.NIST_DOCS:
        print(f"Loading: {doc['name']}")
        all_docs.extend(load_pdf_documents(doc["name"], doc["url"]))

    chunks = split_documents(all_docs)
    chunks = add_section_metadata(chunks)

    text_count = sum(1 for d in chunks if d.metadata["type"] == "text")
    table_count = sum(1 for d in chunks if d.metadata["type"] == "table")
    print(f"Prepared {len(chunks)} chunks ({text_count} text, {table_count} table)")

    count = store_documents(chunks)
    print(f"Stored {count} chunks in ./{config.DB_DIR}")
    return count
