from types import SimpleNamespace

from fastapi import FastAPI
from fastapi.testclient import TestClient

from app.api.deps import RateLimiter
from app.api.routes import router
from app.config import get_settings


class FakeGraph:
    def stream(self, state, config, stream_mode):
        yield ("updates", {"retrieve": {"sources": [{"label": "Source 1", "source": "aws.pdf", "page": 2}]}})
        yield ("messages", (SimpleNamespace(text="Hello "), {"langgraph_node": "generate"}))
        yield ("messages", (SimpleNamespace(text="world"), {"langgraph_node": "generate"}))


def test_chat_stream_emits_sse_events():
    app = FastAPI()
    app.include_router(router)
    app.state.graph = FakeGraph()
    app.state.rate_limiter = RateLimiter(100)

    client = TestClient(app)
    res = client.post(
        "/chat/stream",
        headers={"X-API-Key": get_settings().app_api_key},
        json={"session_id": "s1", "question": "hi"},
    )

    assert res.status_code == 200
    assert res.headers["content-type"].startswith("text/event-stream")
    assert 'event: sources\ndata: [{"label": "Source 1", "source": "aws.pdf", "page": 2}]\n\n' in res.text
    assert 'event: token\ndata: {"text": "Hello "}\n\n' in res.text
    assert 'event: token\ndata: {"text": "world"}\n\n' in res.text
    assert "event: done\ndata: {}\n\n" in res.text
