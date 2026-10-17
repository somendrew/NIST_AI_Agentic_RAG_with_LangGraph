from langchain_google_genai import GoogleGenerativeAIEmbeddings
import config

def get_embeddings():
    return GoogleGenerativeAIEmbeddings(
        model=config.EMBEDDING_MODEL,
        google_api_key=config.gemini_api_key,
    )