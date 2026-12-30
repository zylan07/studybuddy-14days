from functools import lru_cache
from pathlib import Path

from langchain_chroma import Chroma
from langchain_core.documents import Document
from langchain_core.vectorstores import VectorStoreRetriever
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter

from studybuddy.loaders import load_all

DEFAULT_CHUNK_SIZE = 1000
DEFAULT_CHUNK_OVERLAP = 200
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
CHROMA_DIR = "chroma_db"
COLLECTION_NAME = "studybuddy"


def split_docs(
    docs: list[Document],
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> list[Document]:
    """Split Documents into overlapping chunks while preserving metadata."""
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )
    return splitter.split_documents(docs)


@lru_cache(maxsize=1)
def get_embeddings(model_name: str = EMBEDDING_MODEL) -> HuggingFaceEmbeddings:
    """Return a cached local Hugging Face embedding model running on CPU."""
    return HuggingFaceEmbeddings(
        model_name=model_name,
        model_kwargs={"device": "cpu"},
    )


def build_index(
    data_dir: str | Path = "data",
    persist_directory: str | Path = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
    chunk_size: int = DEFAULT_CHUNK_SIZE,
    chunk_overlap: int = DEFAULT_CHUNK_OVERLAP,
) -> Chroma:
    """Open the persistent Chroma store and index data_dir only if the store is empty."""
    persist_path = str(persist_directory)
    store = Chroma(
        collection_name=collection_name,
        embedding_function=get_embeddings(),
        persist_directory=persist_path,
        collection_configuration={"hnsw": {"space": "cosine"}},
    )

    if not store.get(limit=1)["ids"]:
        docs = load_all(data_dir)
        if not docs:
            raise ValueError(f"No readable PDF or TXT files found in '{data_dir}'.")
        chunks = split_docs(
            docs,
            chunk_size=chunk_size,
            chunk_overlap=chunk_overlap,
        )
        store.add_documents(chunks)
        print(
            f"[kb] Indexed {len(chunks)} chunk(s) from '{data_dir}' "
            f"into '{persist_path}'."
        )
    else:
        count = len(store.get()["ids"])
        print(
            f"[kb] Loaded existing Chroma index at '{persist_path}' "
            f"({count} chunk(s) stored; skipping re-index)."
        )

    return store


def get_retriever(
    k: int = 4,
    search_type: str = "similarity",
    fetch_k: int = 12,
    lambda_mult: float = 0.5,
    data_dir: str | Path = "data",
    persist_directory: str | Path = CHROMA_DIR,
    collection_name: str = COLLECTION_NAME,
) -> VectorStoreRetriever:
    """Return a LangChain retriever backed by the persisted Chroma index."""
    store = build_index(
        data_dir=data_dir,
        persist_directory=persist_directory,
        collection_name=collection_name,
    )

    search_kwargs: dict = {"k": k}
    if search_type == "mmr":
        search_kwargs["fetch_k"] = fetch_k
        search_kwargs["lambda_mult"] = lambda_mult

    return store.as_retriever(
        search_type=search_type,
        search_kwargs=search_kwargs,
    )