"""Simple PDF ingestion to Chroma with Google Gemini embeddings.

This script aims to be resilient across LangChain package splits by preferring
newer packages when installed and falling back to community/legacy imports.
It also validates environment variables and inputs with clear error messages.
"""

import os
import sys
from typing import Optional

# Document loader (community package)
try:
    from langchain_community.document_loaders import PyPDFLoader  # type: ignore
except Exception as e:  # pragma: no cover - import guard
    raise ImportError(
        "Missing dependency for PDF loading. Install with: pip install langchain-community pypdf"
    ) from e

# Text splitters: prefer new package, fallback to legacy path
try:
    from langchain_text_splitters import (  # type: ignore
        RecursiveCharacterTextSplitter,
    )
except Exception:
    # Legacy import (pre-split)
    from langchain.text_splitter import RecursiveCharacterTextSplitter  # type: ignore

# Google Gemini embeddings
try:
    from langchain_google_genai import GoogleGenerativeAIEmbeddings  # type: ignore
except Exception as e:  # pragma: no cover - import guard
    raise ImportError(
        "Missing dependency for Google Generative AI embeddings. Install with: pip install langchain-google-genai google-generativeai"
    ) from e

# Vector store (Chroma): prefer new package, fallback to community version
try:
    from langchain_chroma import Chroma  # type: ignore
except Exception:
    from langchain_community.vectorstores import Chroma  # type: ignore


def _get_google_api_key() -> str:
    """Obtain Google API key from env, supporting both GOOGLE_API_KEY and GEMINI_API_KEY.

    Returns:
        str: API key string.
    Raises:
        RuntimeError: If neither env var is set.
    """

    key = os.getenv("GEMINI_API_KEY")
    if not key:
        raise RuntimeError(
            "Google API key not found. Set environment variable 'GEMINI_API_KEY'."
        )
    return key


def ingest(pdf_path: str = "diseases.pdf", persist_dir: str = "./chroma_db", *,
           chunk_size: int = 1000, chunk_overlap: int = 200,
           model: str = "models/text-embedding-004") -> None:
    """Ingest a PDF into a local Chroma vector store.

    Args:
        pdf_path: Path to the PDF file to ingest.
        persist_dir: Directory where Chroma DB should persist.
        chunk_size: Max characters per chunk for splitting.
        chunk_overlap: Overlap between chunks.
        model: Google Generative AI embedding model name.
    """

    # 0) Validate inputs
    if not os.path.isfile(pdf_path):
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    os.makedirs(persist_dir, exist_ok=True)

    # 1) Load PDF
    loader = PyPDFLoader(pdf_path)
    docs = loader.load()
    if not docs:
        raise ValueError("No documents were loaded from the provided PDF.")

    # 2) Split into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    chunks = splitter.split_documents(docs)
    if not chunks:
        raise ValueError("Text splitting produced no chunks; check the PDF content.")

    # 3) Gemini embeddings (reads key from env if not provided explicitly)
    api_key = _get_google_api_key()
    embeddings = GoogleGenerativeAIEmbeddings(
        model=model,
        google_api_key=api_key,
    )

    # 4) Save to Chroma (Chroma auto-persists now)
    _ = Chroma.from_documents(
        documents=chunks,
        embedding=embeddings,
        persist_directory=persist_dir,
    )

    print(f"Ingested {len(chunks)} chunks into {persist_dir}")


if __name__ == "__main__":
    try:
        ingest()
    except Exception as exc:  # Provide a concise, helpful error
        print(f"[ingest_pdf] Error: {exc}", file=sys.stderr)
        sys.exit(1)
