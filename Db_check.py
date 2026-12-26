"""Print local document/index counts without generating answers."""
from collections import Counter
from config import settings


def check_db():
    from langchain_community.vectorstores import FAISS
    from langchain_community.embeddings import HuggingFaceEmbeddings
    embeddings = HuggingFaceEmbeddings(model_name=settings.embedding_model)
    db = FAISS.load_local(str(settings.index_path), embeddings, allow_dangerous_deserialization=True)
    counts = Counter(doc.metadata.get("source", "unknown") for doc in db.docstore._dict.values())
    print(f"Indexed vectors: {db.index.ntotal}")
    print(f"Source documents on disk: {len(list(settings.documents_path.rglob('*.txt')))}")
    for source, count in sorted(counts.items()):
        print(f"{source}: {count} chunk(s)")


if __name__ == "__main__":
    check_db()
