import os
from pathlib import Path

# Set before importing WebBaseLoader to avoid missing USER_AGENT warnings
os.environ.setdefault("USER_AGENT", "StudyBuddy14Days/0.1 (educational project)")

from langchain_community.document_loaders import PyPDFLoader, TextLoader, WebBaseLoader
from langchain_core.documents import Document

DEFAULT_USER_AGENT = "StudyBuddy14Days/0.1 (educational project)"


def load_pdf(file_path: str | Path) -> list[Document]:
    """Load a PDF file into one Document per non-empty page."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"PDF file not found: {path}")

    docs = PyPDFLoader(str(path), mode="page").load()
    return [doc for doc in docs if doc.page_content.strip()]


def load_text(file_path: str | Path) -> list[Document]:
    """Load a plain text file using UTF-8 with autodetect fallback."""
    path = Path(file_path)
    if not path.exists():
        raise FileNotFoundError(f"Text file not found: {path}")

    loader = TextLoader(str(path), encoding="utf-8", autodetect_encoding=True)
    docs = loader.load()
    return [doc for doc in docs if doc.page_content.strip()]


def load_web(url: str) -> list[Document]:
    """Load a public static HTML web page into Document object(s)."""
    loader = WebBaseLoader(
        web_paths=(url,),
        header_template={"User-Agent": DEFAULT_USER_AGENT},
        raise_for_status=True,
    )
    docs = loader.load()
    return [doc for doc in docs if doc.page_content.strip()]


def load_all(folder: str | Path = "data") -> list[Document]:
    """Load every PDF and TXT file found in folder (sorted by path)."""
    folder_path = Path(folder)
    if not folder_path.exists():
        raise FileNotFoundError(f"Folder not found: {folder_path}")

    documents: list[Document] = []
    files = sorted(
        p for p in folder_path.iterdir()
        if p.is_file() and p.suffix.lower() in {".pdf", ".txt"}
    )

    for file_path in files:
        if file_path.suffix.lower() == ".pdf":
            documents.extend(load_pdf(file_path))
        elif file_path.suffix.lower() == ".txt":
            documents.extend(load_text(file_path))

    return documents