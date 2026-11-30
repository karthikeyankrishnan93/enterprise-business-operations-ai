import logging
from collections import deque
from datetime import datetime, timedelta, timezone
from typing import Any
import numpy as np
from sentence_transformers import SentenceTransformer
from app.config import (
    LONG_TERM_MEMORY_LIMIT,
    SHORT_TERM_MEMORY_LIMIT,
)

logger = logging.getLogger(__name__)

_model: SentenceTransformer | None = None

def get_embedding_model() -> SentenceTransformer:
    """Load the embedding model when first required."""

    global _model

    if _model is None:
        _model = SentenceTransformer("all-MiniLM-L6-v2")

    return _model

class AgentMemory:
    """Manage conversation history and persistent session facts."""

    def __init__(self) -> None:
        self.short_term: deque[dict[str, str]] = deque(
            maxlen=SHORT_TERM_MEMORY_LIMIT
        )
        self.long_term: list[dict[str, Any]] = []

    def add_message(self, role: str, content: str) -> None:
        """Add a message to sliding-window conversation memory."""

        if role not in {"user", "assistant", "tool"}:
            raise ValueError("Invalid memory message role.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Memory content must not be empty.")

        self.short_term.append(
            {
                "role": role,
                "content": content.strip(),
            }
        )

    def get_recent_messages(self) -> list[dict[str, str]]:
        """Return recent conversation messages."""

        return list(self.short_term)

    def store_fact(self, fact: str) -> None:
        """Store a fact with its semantic embedding and expiry."""

        if not isinstance(fact, str) or not fact.strip():
            raise ValueError("Fact must not be empty.")

        try:
            model = get_embedding_model()
            embedding = model.encode(fact.strip())

            self.long_term.append(
                {
                    "fact": fact.strip(),
                    "embedding": np.asarray(embedding, dtype=np.float32),
                    "created_at": datetime.now(timezone.utc),
                    "expires_at": datetime.now(timezone.utc)
                    + timedelta(days=30),
                }
            )

            self.long_term = self.long_term[-LONG_TERM_MEMORY_LIMIT:]

            logger.info("Long-term memory fact stored.")

        except Exception:
            logger.exception("Failed to store long-term memory.")
            raise

    def retrieve_facts(self, query: str, top_k: int = 3) -> list[str]:
        """Retrieve relevant, unexpired facts using cosine similarity."""

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Memory search query must not be empty.")

        if top_k < 1:
            raise ValueError("top_k must be greater than zero.")

        now = datetime.now(timezone.utc)

        self.long_term = [
            item
            for item in self.long_term
            if item["expires_at"] > now
        ]

        if not self.long_term:
            return []

        try:
            model = get_embedding_model()
            query_embedding = np.asarray(
                model.encode(query.strip()),
                dtype=np.float32,
            )

            scores = []

            for item in self.long_term:
                fact_embedding = item["embedding"]

                denominator = (
                    np.linalg.norm(query_embedding)
                    * np.linalg.norm(fact_embedding)
                )

                similarity = (
                    float(np.dot(query_embedding, fact_embedding) / denominator)
                    if denominator > 0
                    else 0.0
                )

                scores.append((similarity, item["fact"]))

            scores.sort(key=lambda item: item[0], reverse=True)

            return [
                fact
                for _, fact in scores[:top_k]
            ]

        except Exception:
            logger.exception("Long-term memory retrieval failed.")
            raise

    def clear(self) -> None:
        """Clear all in-memory conversation and fact data."""

        self.short_term.clear()
        self.long_term.clear()
        logger.info("Agent memory cleared.")