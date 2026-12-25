"""Tests for the Gemini answer step. Gemini and the database are mocked,
so no API key, quota or network is needed."""
import pytest
from google.genai import errors

from app import ask 


# Fake document search result
HITS = [
    {
        "source": "neon.md",
        "chunk_index": 0,
        "content": "Neon supports branching.",
        "title": "neon",
        "id": 1,
        "score": 0.9,
    }
]


class FakeResp:
    def __init__(self, text):
        self.text= text
        
class FakeModels:
    def __init__(self, outcomes):
        self.outcomes, self.calls = list(outcomes), []

    def generate_content(self, model, contents, config):
        self.calls.append({"model": model, "contents": contents, "config": config})
        out = self.outcomes.pop(0)
        if isinstance(out, Exception):
            raise out
        return FakeResp(out)
    
class FakeClient:
    def __init__(self, outcomes):
        self.models = FakeModels(outcomes)
        
        
@pytest.fixture(autouse=True)
def fast(monkeypatch):
    monkeypatch.setattr(ask.time, "sleep", lambda s: None)
    monkeypatch.setattr(ask, "hybrid_search", lambda q, k=5: HITS)
    
def test_answer_uses_context_and_model(monkeypatch):
 client = FakeClient(["Neon has branching [1]."])
 monkeypatch.setattr(ask, "_client", lambda: client)
 monkeypatch.setenv("GEMINI_MODEL", "my-model")
 text, hits = ask.answer("Does Neon branch?")
 call = client.models.calls[0]
 assert text == "Neon has branching [1]." and hits == HITS
 assert call["model"] == "my-model"
 assert "[1] (neon.md #0)" in call["contents"] and "Does Neon branch?" in call["contents"]
 assert "strictly from the provided context" in call["config"].system_instruction

def test_retries_on_rate_limit(monkeypatch):
    rate = errors.APIError(429, {"error": {"message": "quota", "status": "RESOURCE_EXHAUSTED"}})
    client = FakeClient([rate, rate, "ok [1]"])
    monkeypatch.setattr(ask, "_client", lambda: client)
    assert ask.answer("q")[0] == "ok [1]"
    assert len(client.models.calls) == 3            
    
def test_unknown_model_gives_helpful_error(monkeypatch):
    nf = errors.APIError(404, {"error": {"message": "not found", "status": "NOT_FOUND"}})
    monkeypatch.setattr(ask, "_client", lambda: FakeClient([nf]))
    with pytest.raises(RuntimeError, match="GEMINI_MODEL"):
        ask.answer("q")
    
def test_missing_key(monkeypatch):
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    with pytest.raises(RuntimeError, match="GEMINI_API_KEY"):
        ask._client()
    
def test_no_hits_skips_api_call(monkeypatch):
    monkeypatch.setattr(ask, "hybrid_search", lambda q, k=5: [])
    def boom():
        raise AssertionError("API must not be called")
    monkeypatch.setattr(ask, "_client", boom)
    text, hits = ask.answer("anything")
    assert hits == [] and "could not find" in text


def test_empty_answer_fallback(monkeypatch):
    monkeypatch.setattr(ask, "_client", lambda: FakeClient([None]))
    assert "empty answer" in ask.answer("q")[0]

