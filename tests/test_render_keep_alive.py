from pathlib import Path
from fastapi.testclient import TestClient
from app.main import app


client = TestClient(app)


def test_health_endpoints_return_no_store_headers_and_timestamp():
    for endpoint in ("/api/health", "/health"):
        res = client.get(endpoint)
        assert res.status_code == 200
        assert "no-store" in res.headers.get("cache-control", "").lower()
        assert res.headers.get("cloudflare-cdn-cache-control") == "no-store"
        body = res.json()
        assert body.get("status") == "ok"
        assert body.get("service") == "hakikibilet"
        assert body.get("status_code") == 200
        assert isinstance(body.get("ts"), int)

    head_res = client.head("/api/health")
    assert head_res.status_code == 200
    assert "no-store" in head_res.headers.get("cache-control", "").lower()
    assert head_res.headers.get("cloudflare-cdn-cache-control") == "no-store"


def test_github_actions_keep_alive_workflow_configured():
    wf_path = Path(__file__).resolve().parent.parent / ".github" / "workflows" / "render_keep_alive.yml"
    assert wf_path.exists(), "render_keep_alive.yml workflow file is missing"
    content = wf_path.read_text(encoding="utf-8")
    assert "*/5 * * * *" in content
    assert "workflow_dispatch" in content
    assert "https://hakikibilet.onrender.com/api/health" in content
    assert "https://hakikibilet.com/api/health" in content


def test_scheduler_keep_alive_callable():
    from app.services.scheduler_service import scheduled_render_keep_alive_ping
    assert callable(scheduled_render_keep_alive_ping)
