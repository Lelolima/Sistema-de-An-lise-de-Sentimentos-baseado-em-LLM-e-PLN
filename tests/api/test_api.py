"""
Testes da API.
"""

import pytest
from fastapi.testclient import TestClient
from src.sentiment_analysis.api.main import api

client = TestClient(api)


class TestAPI:
    """Testes para a API FastAPI"""

    def test_root(self):
        """Testa endpoint raiz"""
        response = client.get("/")
        assert response.status_code == 200
        assert "name" in response.json()

    def test_health(self):
        """Testa health check"""
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "healthy"

    def test_analyze_text(self):
        """Testa análise de texto"""
        response = client.post(
            "/api/v1/analyze/",
            json={"text": "Adorei o produto!", "model": "vader"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "sentiment" in data
        assert "confidence" in data

    def test_analyze_empty_text(self):
        """Testa análise de texto vazio"""
        response = client.post(
            "/api/v1/analyze/",
            json={"text": "", "model": "vader"},
        )
        assert response.status_code == 422  # Validation error

    def test_list_models(self):
        """Testa lista de modelos"""
        response = client.get("/api/v1/analyze/models")
        assert response.status_code == 200
        assert "models" in response.json()

    def test_batch_analyze(self):
        """Testa análise em lote"""
        response = client.post(
            "/api/v1/batch/",
            json={"texts": ["Bom!", "Ruim!"], "model": "vader"},
        )
        assert response.status_code == 200
        data = response.json()
        assert "total" in data
        assert "results" in data

class TestAPIRegressions:
    """Regressões encontradas na auditoria de 2026-11-22."""

    def setup_method(self):
        client.post("/api/v1/history/clear")

    def test_unknown_model_returns_400(self):
        r = client.post("/api/v1/analyze/", json={"text": "good", "model": "nao-existe"})
        assert r.status_code == 400

    def test_blank_text_in_batch_returns_400(self):
        r = client.post("/api/v1/batch/", json={"texts": ["good", "  "]})
        assert r.status_code == 400

    def test_history_records_and_clear_counts(self):
        client.post("/api/v1/analyze/", json={"text": "I love it"})
        client.post("/api/v1/batch/", json={"texts": ["great", "awful"]})
        h = client.get("/api/v1/history/").json()
        assert h["total"] == 3
        stats = client.get("/api/v1/history/stats").json()
        assert stats["positive"] == 2 and stats["negative"] == 1
        r = client.post("/api/v1/history/clear").json()
        assert r["entries_removed"] == 3

    def test_history_negative_limit_rejected(self):
        assert client.get("/api/v1/history/?limit=-1").status_code == 422

    def test_health_has_real_timestamp(self):
        from datetime import datetime

        ts = client.get("/health").json()["timestamp"]
        datetime.fromisoformat(ts)


def test_demo_local_has_working_same_origin_path():
    demo = client.get("/demo")
    assert demo.status_code == 200
    assert "fetch('/api/v1/analyze/'" in demo.text
    assert "textContent" in demo.text
    result = client.post("/api/v1/analyze/", json={"text": "I love this service!"})
    assert result.json()["sentiment"] == "positive"
    assert result.headers["Cache-Control"] == "no-store"


def test_history_does_not_store_or_echo_input():
    sample = "private-example-fictitious-sentence"
    result = client.post("/api/v1/analyze/", json={"text": sample})
    assert result.status_code == 200
    assert sample not in result.text
    history = client.get("/api/v1/history/").json()
    assert "text" not in history["entries"][-1]
    assert client.get("/api/v1/history/?limit=0").json()["entries"] == []


def test_rejects_foreign_origin_and_hugging_face_download():
    denied = client.post("/api/v1/history/clear", headers={"Origin": "https://example.invalid"})
    assert denied.status_code == 403
    assert client.get("/health", headers={"Host": "example.invalid"}).status_code == 400
    assert client.post("/api/v1/analyze/", json={"text": "Hi!", "model": "bert"}).status_code == 400


def test_invalid_input_is_not_reflected_and_batch_is_bounded():
    sample = "synthetic" * 200
    bad = client.post("/api/v1/batch/", json={"texts": [sample]})
    assert bad.status_code == 422
    assert "synthetic" not in bad.text
    assert client.post("/api/v1/batch/", json={"texts": ["okay"] * 101}).status_code == 422


def test_missing_host_is_rejected_cleanly_before_origin_comparison():
    # TestClient acrescenta Host por padrão; envia entrada ASGI sintética sem o campo.
    from asyncio import run
    from json import loads

    messages = []

    async def receive():
        return {"type": "http.request", "body": b"", "more_body": False}

    async def send(message):
        messages.append(message)

    scope = {
        "type": "http", "asgi": {"version": "3.0"}, "http_version": "1.1",
        "method": "GET", "scheme": "http", "path": "/api/v1/history/",
        "root_path": "", "query_string": b"", "headers": [],
        "client": ("127.0.0.1", 12345), "server": ("127.0.0.1", 8000),
    }
    run(api(scope, receive, send))
    assert messages[0]["status"] == 400
    assert dict(messages[0]["headers"])[b"cache-control"] == b"no-store"
    assert loads(messages[1]["body"]) == {"detail": "Host obrigatório"}
