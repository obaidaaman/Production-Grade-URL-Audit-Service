import httpx
import respx

HTML = "<html><head><title>Example Domain</title>" \
       '<meta name="description" content="An example site"></head></html>'


def mock_response(**overrides):
    defaults = dict(
        status_code=200,
        text=HTML,
        headers={"content-type": "text/html; charset=utf-8", "server": "TestServer"},
    )
    defaults.update(overrides)
    return httpx.Response(**defaults)


# ---------- happy path ----------

def test_audit_success(client):
    with respx.mock:
        respx.get("https://example.com").mock(return_value=mock_response())
        r = client.post("/audit", json={"url": "https://example.com"})

    assert r.status_code == 200
    body = r.json()
    assert body["title"] == "Example Domain"
    assert body["meta_description"] == "An example site"
    assert body["status_code"] == 200
    assert body["redirected"] == 0  # AuditResponse.redirected is typed as int, not bool
    assert "response_time_ms" in body


def test_audit_non_html_response_has_no_title(client):
    with respx.mock:
        respx.get("https://api.example.com").mock(
            return_value=httpx.Response(
                200, json={"ok": True},
                headers={"content-type": "application/json", "server": "TestServer"},
            )
        )
        r = client.post("/audit", json={"url": "https://api.example.com"})

    assert r.status_code == 200
    assert r.json()["title"] is None


# ---------- caching ----------

def test_repeated_request_is_served_from_cache(client):
    with respx.mock:
        route = respx.get("https://cached.com").mock(return_value=mock_response())

        first = client.post("/audit", json={"url": "https://cached.com"})
        second = client.post("/audit", json={"url": "https://cached.com"})

    assert first.status_code == second.status_code == 200
    assert route.call_count == 1, "second request should hit the cache, not the network"


# ---------- upstream failure branches ----------

def test_audit_upstream_timeout_returns_504(client):
    with respx.mock:
        respx.get("https://slow.com").mock(side_effect=httpx.TimeoutException("timed out"))
        r = client.post("/audit", json={"url": "https://slow.com"})

    assert r.status_code == 504


def test_audit_upstream_connect_error_returns_502(client):
    with respx.mock:
        respx.get("https://unreachable.com").mock(side_effect=httpx.ConnectError("refused"))
        r = client.post("/audit", json={"url": "https://unreachable.com"})

    assert r.status_code == 502


def test_audit_generic_http_error_returns_502(client):
    with respx.mock:
        respx.get("https://broken.com").mock(side_effect=httpx.RemoteProtocolError("bad response"))
        r = client.post("/audit", json={"url": "https://broken.com"})

    assert r.status_code == 502


def test_audit_unexpected_error_returns_500(client):
    with respx.mock:
        respx.get("https://weird.com").mock(side_effect=ValueError("something odd"))
        r = client.post("/audit", json={"url": "https://weird.com"})

    assert r.status_code == 500


# ---------- input validation ----------

def test_audit_rejects_invalid_url(client):
    r = client.post("/audit", json={"url": "not-a-url"})
    assert r.status_code == 422


def test_audit_rejects_missing_url(client):
    r = client.post("/audit", json={})
    assert r.status_code == 422


# ---------- rate limiting ----------

def test_rate_limit_blocks_after_threshold(client):
    with respx.mock:
        respx.get("https://ratelimited.com").mock(return_value=mock_response())

        statuses = [
            client.post("/audit", json={"url": "https://ratelimited.com"}).status_code
            for _ in range(11)
        ]

    assert statuses[:10] == [200] * 10
    assert statuses[10] == 429


# ---------- health check ----------

def test_health_check(client):
    r = client.get("/")
    assert r.status_code == 200
    assert r.json() == {"status": "healthy"}