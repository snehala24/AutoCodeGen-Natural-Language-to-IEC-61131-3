import os
from dataclasses import dataclass, field
from dotenv import load_dotenv

# Load variables from .env if present
load_dotenv()


@dataclass
class Config:
    data_dir: str = os.getenv("DATA_DIR", r"C:\Users\SNEHALA A\Documents\practice folders\ABB 1")
    persist_dir: str = os.getenv("PERSIST_DIR", os.path.join(data_dir, ".rag_store"))
    vector_store: str = os.getenv("VECTOR_STORE", "faiss")  # or "chroma"

    # Embeddings
    embedding_model_name: str = os.getenv("EMBEDDING_MODEL", "sentence-transformers/all-MiniLM-L6-v2")

    # LLM (Grok API)
    grok_api_key: str = os.getenv("GROK_API_KEY", "")
    grok_model: str = os.getenv("GROK_MODEL", "grok-2-latest")
    grok_api_base: str = os.getenv("GROK_API_BASE", "https://api.x.ai/v1")

    # LLM (Groq API)
    groq_api_key: str = os.getenv("GROQ_API_KEY", "")
    groq_model: str = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile")
    groq_api_base: str = os.getenv("GROQ_API_BASE", "https://api.groq.com/openai/v1")

    # Retrieval
    chunk_tokens_min: int = int(os.getenv("CHUNK_TOKENS_MIN", "500"))
    chunk_tokens_max: int = int(os.getenv("CHUNK_TOKENS_MAX", "1000"))
    top_k: int = int(os.getenv("TOP_K", "5"))

    # Sources
    youtube_links: list[str] = field(
        default_factory=lambda: [
            "https://youtu.be/HlYT4HHJ30U?si=fuaU-gfpoV-nqYyy",
            "https://youtu.be/TY_UK_G3SMk?si=ZuWng8lRdHUZs-94",
        ]
    )
    optional_web_url: str | None = os.getenv(
        "WEB_URL", "https://www.plcacademy.com/structured-text-tutorial/"
    )


CONFIG = Config()
