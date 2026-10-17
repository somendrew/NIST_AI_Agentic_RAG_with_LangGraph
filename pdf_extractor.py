import io

import pdfplumber
import requests
from langchain_core.documents import Document


import config


# downloading a PDF into memory
def download_pdf(url: str) -> io.BytesIO:
    """Download a PDF and return it as an in-memory byte stream."""
    response = requests.get(url, timeout=30)
    response.raise_for_status()
    return io.BytesIO(response.content)


# Test for downloading PDFs
# if __name__ == "__main__":
#     for doc in config.NIST_DOCS:
#         print(f"Downloading: {doc['name']}")
#         pdf_bytes = download_pdf(doc["url"])
#         size_kb = len(pdf_bytes.getvalue()) / 1024
#         print(f"  -> {size_kb:.1f} KB downloaded")


'''Converting table to markdown chunks
-> extract table,
-> Clean rows,
->
'''

def clean_table_rows(rows: list[list]) -> list[list[str]]:
    """Normalize raw pdfplumber table rows: fill None, strip newlines, escape pipes."""
    cleaned = []
    for row in rows or []:
        cells = [(cell or "").replace("\n", " ").replace("|", "/").strip() for cell in row]
        if any(cells):          # skip fully blank rows
            cleaned.append(cells)
    return cleaned


def table_to_markdown_chunks(rows: list[list], max_chars: int = None) -> list[str]:
    max_chars = max_chars or config.TABLE_CHUNK_MAX_CHARS
    clean = clean_table_rows(rows)

    if len(clean) < 2:
        return []

    # strip a leading title row (single filled cell) — becomes the caption
    caption = None
    while clean and sum(1 for c in clean[0] if c) <= 1:
        filled = next((c for c in clean[0] if c), None)
        if filled:
            caption = filled
        clean = clean[1:]

    if len(clean) < 2:
        return []

    ncols = max(len(row) for row in clean)
    clean = [row + [""] * (ncols - len(row)) for row in clean]

    # drop columns empty across every row (icon/spacer columns)
    keep_cols = [i for i in range(ncols) if any(row[i] for row in clean)]
    clean = [[row[i] for i in keep_cols] for row in clean]
    ncols = len(keep_cols)

    header, body_rows = clean[0], clean[1:]

    def format_row(row: list[str]) -> str:
        return "| " + " | ".join(row) + " |"

    header_block = format_row(header) + "\n" + "| " + " | ".join(["---"] * ncols) + " |"
    if caption:
        header_block = f"**{caption}**\n\n" + header_block

    chunks, current_rows, current_size = [], [], len(header_block)
    for row in body_rows:
        filled_cells = [c for c in row if c]
        # mid-table single-cell row = a sub-heading, not real data — render as bold text, not a table row
        if len(filled_cells) == 1:
            row_line = f"\n**{filled_cells[0]}**\n"
        else:
            row_line = format_row(row)

        if current_rows and current_size + len(row_line) > max_chars:
            chunks.append(header_block + "\n" + "\n".join(current_rows))
            current_rows, current_size = [], len(header_block)
        current_rows.append(row_line)
        current_size += len(row_line) + 1

    if current_rows:
        chunks.append(header_block + "\n" + "\n".join(current_rows))

    return chunks

'''Page level orchestration:
for one page->find tables->extract them via table_to_markdown_chunks->extract remaining text
'''

def extract_tables_from_page(page, doc_name: str, page_no: int) -> list[Document]:
    """Extract every table on a page as one or more Markdown-chunk Documents."""
    table_docs = []
    tables = page.find_tables()

    for table_idx, table in enumerate(tables, start=1):
        markdown_chunks = table_to_markdown_chunks(table.extract())
        for chunk_idx, md in enumerate(markdown_chunks, start=1):
            table_docs.append(Document(
                page_content=f"Table from {doc_name}, page {page_no}:\n{md}",
                metadata={
                    "source": doc_name,
                    "page": page_no,
                    "type": "table",
                    "table_index": table_idx,
                    "chunk_index": chunk_idx,
                },
            ))
    return table_docs


#Extracting text while excluding table regions
def extract_text_outside_tables(page, doc_name: str, page_no: int) -> list[Document]:
    """Extract page text, excluding any regions already captured as tables."""
    tables = page.find_tables()
    bboxes = [t.bbox for t in tables]

    def is_outside_tables(obj) -> bool:
        return not any(
            obj.get("x0", 0) >= bbox[0] - 1 and obj.get("x1", 0) <= bbox[2] + 1
            and obj.get("top", 0) >= bbox[1] - 1 and obj.get("bottom", 0) <= bbox[3] + 1
            for bbox in bboxes
        )

    target_page = page.filter(is_outside_tables) if bboxes else page
    text = (target_page.extract_text() or "").strip()

    if not text:
        return []

    return [Document(
        page_content=text,
        metadata={"source": doc_name, "page": page_no, "type": "text"},
    )]


#combine both for one page
def process_page(page, doc_name: str, page_no: int) -> list[Document]:
    """Return all Documents (table chunks + text) extracted from a single page."""
    return extract_tables_from_page(page, doc_name, page_no) + extract_text_outside_tables(page, doc_name, page_no)


'''PDF LOADER
-> opens pdf -> loops process_page
'''

def load_pdf_documents(name: str, url: str) -> list[Document]:
    """Download a PDF and extract text + table Documents from every page."""
    pdf_bytes = download_pdf(url)
    documents = []

    with pdfplumber.open(pdf_bytes) as pdf:
        for page_no, page in enumerate(pdf.pages, start=1):
            documents.extend(process_page(page, name, page_no))

    return documents



#TEST BLOCK
# if __name__ == "__main__":
#     all_docs = []
#     for doc in config.NIST_DOCS:
#         print(f"Processing: {doc['name']}")
#         docs = load_pdf_documents(doc["name"], doc["url"])
#         text_count = sum(1 for d in docs if d.metadata["type"] == "text")
#         table_count = sum(1 for d in docs if d.metadata["type"] == "table")
#         print(f"  -> {text_count} text page(s), {table_count} table chunk(s)")
#         all_docs.extend(docs)

#     print(f"\nTotal Documents: {len(all_docs)}")

#     # peek at one table chunk to sanity-check formatting
#     sample_table = next((d for d in all_docs if d.metadata["type"] == "table"), None)
#     if sample_table:
#         print("\n--- Sample table chunk ---")
#         print(sample_table.page_content)
#         print("metadata:", sample_table.metadata)