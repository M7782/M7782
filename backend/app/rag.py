import os
import uuid
import pickle
from typing import List
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss

class RAGManager:
    def __init__(self, data_dir: str = "./data", index_path: str = "./data/faiss.index"):
        os.makedirs(data_dir, exist_ok=True)
        self.data_dir = data_dir
        self.index_path = index_path
        self.meta_path = os.path.join(data_dir, "meta.pkl")
        self.model = SentenceTransformer("all-MiniLM-L6-v2")  # multilingual, efficient
        self.dimension = self.model.get_sentence_embedding_dimension()
        self.index = None
        self.id_map = {}  # mapping idx -> metadata
        self._load_index()

    def _load_index(self):
        if os.path.exists(self.index_path) and os.path.exists(self.meta_path):
            try:
                self.index = faiss.read_index(self.index_path)
                with open(self.meta_path, "rb") as f:
                    self.id_map = pickle.load(f)
                return
            except Exception:
                pass
        # create new index (Inner product on normalized vectors)
        self.index = faiss.IndexFlatIP(self.dimension)
        self.id_map = {}
        self._save()

    def _save(self):
        faiss.write_index(self.index, self.index_path)
        with open(self.meta_path, "wb") as f:
            pickle.dump(self.id_map, f)

    def add_document(self, title: str, text: str):
        doc_id = str(uuid.uuid4())
        # split into chunks (naive)
        chunks = [text[i:i+1000] for i in range(0, len(text), 1000)]
        embeddings = self.model.encode(chunks, convert_to_numpy=True, normalize_embeddings=True)
        current_count = self.index.ntotal
        self.index.add(embeddings)
        # store metadata for each vector
        for i, chunk in enumerate(chunks):
            idx = int(current_count + i)
            self.id_map[idx] = {"id": f"{doc_id}_{i}", "text": chunk, "title": title}
        self._save()
        return doc_id

    def search(self, query: str, top_k: int = 3):
        if self.index.ntotal == 0:
            return []
        q_emb = self.model.encode([query], convert_to_numpy=True, normalize_embeddings=True)
        D, I = self.index.search(q_emb, top_k)
        results = []
        for score, idx in zip(D[0], I[0]):
            if idx == -1:
                continue
            meta = self.id_map.get(int(idx))
            if meta:
                results.append({"id": meta["id"], "score": float(score), "text": meta["text"], "title": meta.get("title")})
        return results
