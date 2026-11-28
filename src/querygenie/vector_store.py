from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

class SchemaVectorStore:
    """Embed schema documents and persist/retrieve vectors with ChromaDB."""
    def __init__(self, persist_directory: str, model_name: str):
        Path(persist_directory).mkdir(parents=True, exist_ok=True)
        self.client = chromadb.PersistentClient(path=persist_directory)
        self.collection = self.client.get_or_create_collection(
            name="database_schema", metadata={"hnsw:space": "cosine"})
        self.model = SentenceTransformer(model_name)

    def index_schema(self, documents: list[dict]):
        if not documents:
            return
        old_ids = self.collection.get()["ids"]
        if old_ids:
            self.collection.delete(ids=old_ids)
        texts = [d["text"] for d in documents]
        vectors = self.model.encode(texts, normalize_embeddings=True).tolist()
        self.collection.add(
            ids=[d["id"] for d in documents],
            documents=texts,
            embeddings=vectors,
            metadatas=[{"table": d["id"]} for d in documents])

    def retrieve(self, question: str, top_k: int = 4):
        count = self.collection.count()
        if count == 0:
            return []
        vector = self.model.encode([question], normalize_embeddings=True).tolist()
        result = self.collection.query(
            query_embeddings=vector, n_results=min(top_k, count),
            include=["documents", "distances"])
        return result["documents"][0] if result["documents"] else []
