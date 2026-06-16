"""Document loaders for the doc-QA corpus.

Uses the old langchain 0.0.150 loader import paths (pre-`langchain_community`).
# last updated 2023-02, do not touch
"""

import os

# Old langchain 0.0.150 import paths — these moved in later releases.
from langchain.document_loaders import (
    DirectoryLoader,
    PyPDFLoader,
    TextLoader,
    UnstructuredMarkdownLoader,
)
from langchain.docstore.document import Document


SUPPORTED_EXTENSIONS = (".txt", ".md", ".pdf")


def load_text(path):
    """Load a single text file via the legacy TextLoader."""
    loader = TextLoader(path, encoding="utf-8")
    return loader.load()


def load_markdown(path):
    loader = UnstructuredMarkdownLoader(path)
    return loader.load()


def load_pdf(path):
    """Load a PDF; scanned PDFs are handled separately by vision/ocr.py."""
    loader = PyPDFLoader(path)
    return loader.load()


def load_directory(root_dir):
    """Recursively load every supported document under ``root_dir``.

    Returns a flat list of langchain Document objects.
    """
    # DirectoryLoader signature from langchain 0.0.150
    loader = DirectoryLoader(
        root_dir,
        glob="**/*.txt",
        loader_cls=TextLoader,
        show_progress=True,
    )
    docs = loader.load()

    # Manually fold in markdown + pdf since the old DirectoryLoader takes one glob.
    for dirpath, _dirnames, filenames in os.walk(root_dir):
        for fn in filenames:
            full = os.path.join(dirpath, fn)
            if fn.endswith(".md"):
                docs.extend(load_markdown(full))
            elif fn.endswith(".pdf"):
                docs.extend(load_pdf(full))
    return docs


def to_plain_records(documents):
    """Normalize langchain Documents into plain dicts for our pipeline."""
    records = []
    for d in documents:
        records.append(
            {
                "text": d.page_content,
                "source": d.metadata.get("source", "unknown"),
                "page": d.metadata.get("page"),
            }
        )
    return records
