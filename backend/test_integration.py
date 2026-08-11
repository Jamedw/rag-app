"""Integration tests for the RAG API. Requires GOOGLE_API_KEY in backend/.env for full tests."""

import json
import os
import sys
import urllib.error
import urllib.request

BASE = "http://127.0.0.1:8000"


def request(method: str, path: str, body: dict | None = None) -> tuple[int, dict]:
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(
        f"{BASE}{path}",
        data=data,
        method=method,
        headers={"Content-Type": "application/json"} if data else {},
    )
    try:
        with urllib.request.urlopen(req) as resp:
            return resp.status, json.loads(resp.read().decode())
    except urllib.error.HTTPError as exc:
        payload = exc.read().decode()
        try:
            detail = json.loads(payload)
        except json.JSONDecodeError:
            detail = {"detail": payload}
        return exc.code, detail


def main() -> int:
    status, body = request("GET", "/api/health")
    assert status == 200 and body.get("status") == "ok", f"health failed: {status} {body}"
    print("PASS health")

    api_key = os.getenv("GOOGLE_API_KEY", "")
    if not api_key:
        status, body = request("POST", "/api/ingest", {"urls": ["https://example.com"]})
        assert status == 503, f"expected 503 without API key, got {status}"
        print("PASS ingest returns 503 without API key")
        print("SKIP full E2E (set GOOGLE_API_KEY in backend/.env to run ingest + chat tests)")
        return 0

    test_url = "https://example.com"
    status, body = request("POST", "/api/ingest", {"urls": [test_url]})
    assert status == 200, f"ingest failed: {status} {body}"
    assert body.get("chunk_count", 0) > 0, "expected chunks"
    print(f"PASS ingest ({body['chunk_count']} chunks)")

    status, body = request("GET", "/api/sources")
    assert status == 200 and len(body.get("sources", [])) > 0
    print("PASS list sources")

    status, body = request("POST", "/api/chat", {"question": "What is this page about?"})
    assert status == 200 and body.get("answer"), f"chat failed: {status} {body}"
    assert body.get("sources"), "expected source citations"
    print(f"PASS chat (sources: {body['sources']})")

    return 0


if __name__ == "__main__":
    sys.exit(main())
