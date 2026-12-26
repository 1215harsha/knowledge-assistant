"""Shared configured retriever for notebooks and local experiments."""
from config import settings


def get_retriever():
    from langchain_community.embeddings import HuggingFaceEmbeddings
    from langchain_community.vectorstores import FAISS
    embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
    db = FAISS.load_local(
        str(settings.index_path), embeddings, allow_dangerous_deserialization=True
    )
    return db.as_retriever(search_kwargs={"k": settings.retrieval_k})
