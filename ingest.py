"""Rebuild a trusted local FAISS index from UTF-8 text documents."""
from pathlib import Path
from config import settings


def ingest_docs():
    from langchain_community.document_loaders import DirectoryLoader, TextLoader
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    if settings.chunk_overlap >= settings.chunk_size:
        raise ValueError("CHUNK_OVERLAP must be smaller than CHUNK_SIZE")
    documents = DirectoryLoader(
        str(settings.documents_path), glob="**/*.txt", loader_cls=TextLoader,
        loader_kwargs={"encoding": "utf-8"},
    ).load()
    documents = [doc for doc in documents if doc.page_content.strip()]
    if not documents:
        raise ValueError(f"No non-empty .txt documents in {settings.documents_path}")
    for doc in documents:
        doc.metadata["source"] = str(
            Path(doc.metadata["source"]).relative_to(settings.documents_path)
        ).replace("\\", "/")
    chunks = RecursiveCharacterTextSplitter(
        chunk_size=settings.chunk_size, chunk_overlap=settings.chunk_overlap
    ).split_documents(documents)
    embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
    db = FAISS.from_documents(chunks, embeddings)
    db.save_local(str(settings.index_path))
    print(f"Indexed {len(documents)} documents / {len(chunks)} chunks into {settings.index_path}")


if __name__ == "__main__":
    ingest_docs()
