from dataclasses import dataclass
from pathlib import Path
import json
import pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

@dataclass
class SearchResult:
    source: str
    page: int | None
    text: str
    score: float

class LocalVectorStore:
    def __init__(self, storage_dir: Path):
        self.storage_dir = storage_dir
        self.docs_path = storage_dir / "documents.json"
        self.vectorizer_path = storage_dir / "tfidf.pkl"
        self.matrix_path = storage_dir / "matrix.pkl"
        self.documents: list[dict] = []
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=5000)
        self.matrix = None
        self._load()

    def _load(self) -> None:
        if self.docs_path.exists() and self.vectorizer_path.exists() and self.matrix_path.exists():
            self.documents = json.loads(self.docs_path.read_text(encoding="utf-8"))
            self.vectorizer = pickle.loads(self.vectorizer_path.read_bytes())
            self.matrix = pickle.loads(self.matrix_path.read_bytes())

    def _persist(self) -> None:
        self.docs_path.write_text(json.dumps(self.documents, indent=2), encoding="utf-8")
        self.vectorizer_path.write_bytes(pickle.dumps(self.vectorizer))
        self.matrix_path.write_bytes(pickle.dumps(self.matrix))

    @staticmethod
    def _chunk_text(text: str, size: int = 900, overlap: int = 120) -> list[str]:
        words = text.split()
        chunks = []
        step = max(size - overlap, 1)
        for start in range(0, len(words), step):
            chunk = " ".join(words[start:start + size])
            if chunk:
                chunks.append(chunk)
        return chunks

    def add_document(self, source: str, pages: list[dict]) -> int:
        for page in pages:
            for chunk in self._chunk_text(page["text"]):
                self.documents.append({"source": source, "page": page["page"], "text": chunk})
        texts = [doc["text"] for doc in self.documents]
        self.matrix = self.vectorizer.fit_transform(texts)
        self._persist()
        return sum(len(page["text"]) for page in pages)

    def search(self, query: str, top_k: int = 4) -> list[SearchResult]:
        if not self.documents or self.matrix is None:
            return []
        query_vector = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vector, self.matrix).flatten()
        ranked_indexes = scores.argsort()[::-1][:top_k]
        return [
            SearchResult(
                source=self.documents[i]["source"],
                page=self.documents[i]["page"],
                text=self.documents[i]["text"][:700],
                score=float(scores[i]),
            )
            for i in ranked_indexes
            if scores[i] > 0
        ]
