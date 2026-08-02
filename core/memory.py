import re
import uuid
import chromadb
from datetime import datetime
from chromadb.utils import embedding_functions
from config import MEMORY_DIR, MEMORY_COLLECTION, MAX_MEMORY_RESULTS

MAX_MEMORY_ITEMS = 500   # cap total stored facts — keeps disk + query time bounded

# ── Redaction patterns — strip sensitive data before anything touches disk ──
_REDACT_PATTERNS = [
    (re.compile(r'[\w\.-]+@[\w\.-]+\.\w+'), '[email]'),
    (re.compile(r'\b(?:\+?\d{1,3}[-.\s]?)?\d{10}\b'), '[phone]'),
    (re.compile(r'\b[A-Za-z0-9_-]{24,}\b'),
     '[token]'),   # API keys / long tokens
]


def redact(text: str) -> str:
    for pattern, replacement in _REDACT_PATTERNS:
        text = pattern.sub(replacement, text)
    return text


class MemoryStore:
    def __init__(self):
        MEMORY_DIR.mkdir(exist_ok=True)

        self.client = chromadb.PersistentClient(path=str(MEMORY_DIR))

        # small ONNX encoder — NOT an LLM, just turns text into vectors
        self.embedder = embedding_functions.DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name=MEMORY_COLLECTION,
            embedding_function=self.embedder
        )

    def remember(self, fact: str, category: str = "general") -> str:
        """Store a fact permanently. Redacts sensitive data first."""
        clean_fact = redact(fact.strip())
        if not clean_fact:
            return "Nothing to remember."

        fact_id = str(uuid.uuid4())
        self.collection.add(
            documents=[clean_fact],
            metadatas=[{
                "category": category,
                "timestamp": datetime.now().isoformat()
            }],
            ids=[fact_id]
        )

        self._prune_if_needed()
        return f"Remembered: {clean_fact}"

    def recall(self, query: str, k: int = MAX_MEMORY_RESULTS) -> list[str]:
        """Semantic search over stored memories. Returns relevant facts."""
        count = self.collection.count()
        if count == 0:
            return []

        results = self.collection.query(
            query_texts=[query],
            n_results=min(k, count)
        )

        docs = results.get("documents", [[]])[0]
        return docs

    def _prune_if_needed(self):
        """Keep memory bounded — drop oldest entries past the cap."""
        count = self.collection.count()
        if count <= MAX_MEMORY_ITEMS:
            return

        all_items = self.collection.get(include=["metadatas"])
        items = list(zip(all_items["ids"], all_items["metadatas"]))
        items.sort(key=lambda x: x[1].get("timestamp", ""))

        excess = count - MAX_MEMORY_ITEMS
        ids_to_remove = [item[0] for item in items[:excess]]
        self.collection.delete(ids=ids_to_remove)


# Single shared instance — created once, reused everywhere
memory_store = MemoryStore()
