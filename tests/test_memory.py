import numpy as np
import pytest
from datetime import datetime, timedelta, timezone
from app import memory
from app.memory import AgentMemory

class MockEmbeddingModel:
    """Mock embedding model for isolated tests."""

    def encode(self, text):
        embeddings = {
            "sales performance": [1.0, 0.0, 0.0],
            "monthly sales": [0.9, 0.1, 0.0],
            "employee leave policy": [0.0, 1.0, 0.0],
            "company policy": [0.0, 0.9, 0.1],
        }

        return np.array(
            embeddings.get(text, [0.0, 0.0, 1.0]),
            dtype=np.float32,
        )

@pytest.fixture
def mock_embedding_model(monkeypatch):
    """Replace the real embedding model with a mock."""

    model = MockEmbeddingModel()

    monkeypatch.setattr(
        memory,
        "get_embedding_model",
        lambda: model,
    )

    return model

def test_add_message():
    agent_memory = AgentMemory()

    agent_memory.add_message("user", "Hello")
    agent_memory.add_message("assistant", "Welcome")

    messages = agent_memory.get_recent_messages()

    assert len(messages) == 2
    assert messages[0]["role"] == "user"
    assert messages[0]["content"] == "Hello"
    assert messages[1]["role"] == "assistant"

def test_invalid_message_role():
    agent_memory = AgentMemory()

    with pytest.raises(ValueError):
        agent_memory.add_message("admin", "Hello")

def test_empty_message():
    agent_memory = AgentMemory()

    with pytest.raises(ValueError):
        agent_memory.add_message("user", "")

    with pytest.raises(ValueError):
        agent_memory.add_message("user", "   ")

def test_short_term_memory_sliding_window():
    agent_memory = AgentMemory()

    limit = memory.SHORT_TERM_MEMORY_LIMIT

    for index in range(limit + 3):
        agent_memory.add_message(
            "user",
            f"Message {index}",
        )

    messages = agent_memory.get_recent_messages()

    assert len(messages) == limit
    assert messages[-1]["content"] == f"Message {limit + 2}"

def test_store_long_term_fact(mock_embedding_model):
    agent_memory = AgentMemory()

    agent_memory.store_fact("sales performance")

    assert len(agent_memory.long_term) == 1

    fact = agent_memory.long_term[0]

    assert fact["fact"] == "sales performance"
    assert isinstance(fact["embedding"], np.ndarray)
    assert fact["created_at"].tzinfo is not None
    assert fact["expires_at"] > fact["created_at"]

def test_store_empty_fact():
    agent_memory = AgentMemory()

    with pytest.raises(ValueError):
        agent_memory.store_fact("")

    with pytest.raises(ValueError):
        agent_memory.store_fact("   ")

def test_long_term_memory_limit(mock_embedding_model):
    agent_memory = AgentMemory()

    limit = memory.LONG_TERM_MEMORY_LIMIT

    for index in range(limit + 2):
        agent_memory.store_fact("sales performance")

    assert len(agent_memory.long_term) == limit

def test_retrieve_relevant_facts(mock_embedding_model):
    agent_memory = AgentMemory()

    agent_memory.store_fact("sales performance")
    agent_memory.store_fact("employee leave policy")
    agent_memory.store_fact("monthly sales")

    results = agent_memory.retrieve_facts(
        "sales performance",
        top_k=2,
    )

    assert len(results) == 2
    assert results[0] == "sales performance"
    assert results[1] == "monthly sales"

def test_retrieve_expired_facts(mock_embedding_model):
    agent_memory = AgentMemory()

    agent_memory.store_fact("sales performance")

    agent_memory.long_term[0]["expires_at"] = (
        datetime.now(timezone.utc) - timedelta(days=1)
    )

    results = agent_memory.retrieve_facts("sales performance")

    assert results == []
    assert len(agent_memory.long_term) == 0

def test_invalid_retrieve_query():
    agent_memory = AgentMemory()

    with pytest.raises(ValueError):
        agent_memory.retrieve_facts("")

    with pytest.raises(ValueError):
        agent_memory.retrieve_facts("   ")

def test_invalid_top_k():
    agent_memory = AgentMemory()

    with pytest.raises(ValueError):
        agent_memory.retrieve_facts(
            "sales performance",
            top_k=0,
        )

def test_clear_memory(mock_embedding_model):
    agent_memory = AgentMemory()

    agent_memory.add_message("user", "Hello")
    agent_memory.store_fact("sales performance")

    agent_memory.clear()

    assert len(agent_memory.short_term) == 0
    assert len(agent_memory.long_term) == 0