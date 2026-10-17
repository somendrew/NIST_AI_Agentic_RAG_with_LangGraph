import os
from dotenv import load_dotenv

load_dotenv()

#loading api key from .env file
gemini_api_key = os.getenv("GEMINI_API_KEY")

if not gemini_api_key:
    raise EnvironmentError(
        "GEMINI_API_KEY is not set. Add it to your .env file"
    )

#check api key is loading or now
# if __name__ == "__main__":
#     print("GEMINI_API_KEY loaded:", bool(gemini_api_key))
#     print("First 6 chars:", gemini_api_key[:6] + "..." if gemini_api_key else None)


#Document URLs
NIST_DOCS = [
    {
        "name": "NIST AI RMF 1.0",
        "url": "https://nvlpubs.nist.gov/nistpubs/ai/nist.ai.100-1.pdf",
    },
    {
        "name": "NIST AI RMF - Generative AI Profile",
        "url": "https://nvlpubs.nist.gov/nistpubs/ai/NIST.AI.600-1.pdf",
    },
]


#vector store path
DB_DIR = "chroma_db"
COLLECTION_NAME = "nist_ai_rag"


#text chunking (doc1:Normal Texts):
TEXT_CHUNK_SIZE = 800
TEXT_CHUNK_OVERLAP = 100 #10-15% overlap,


#text chunking (doc2: Mostly tables)
TABLE_CHUNK_MAX_CHARS = 1500

#retriever settings
RETRIEVER_K = 6

LLM_MODEL = "gemini-2.5-flash"          
EMBEDDING_MODEL = "models/gemini-embedding-001"  # for ingestion + retrieval

#for bad queries,
MAX_REWRITES = 2

