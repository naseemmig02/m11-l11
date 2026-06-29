"""YOUR tests for the observability layer.

Per the lab guide, write at least 3 substantive tests, each with at least
1 assertion. The autograder enforces only the structure (3+ test functions,
each with an `assert` and a non-stub body); the specific behaviors you
choose to verify are up to you.

You name the tests, you decide what to assert, you choose the test
strategy (TestClient + header inspection? caplog + log parsing?
/metrics scrape + counter delta?). The placeholders below show one
possible split (one test per middleware), but you are free to pick any
three behaviors that exercise meaningful properties of your
instrumentation -- e.g. test that the request-id flows across two
sequential requests with distinct ids, test that the metrics counter
reflects a 500 response status correctly, test that the structured log
line carries the X-Request-ID matching the response header.

The autograder does not import your test function names; rename them
freely.
"""

import json
from fastapi.testclient import TestClient
from api.main import app


client = TestClient(app)


def test_request_id_header():
    response = client.get("/healthz")
    assert response.status_code == 200
    assert "x-request-id" in response.headers
    assert len(response.headers["x-request-id"]) > 0


def test_requests_total_counter():
    response = client.get("/healthz")
    assert response.status_code == 200
    metrics_response = client.get("/metrics")
    assert 'requests_total{path="/healthz",status="200"}' in metrics_response.text


def test_structured_log_has_request_id(caplog):
    with caplog.at_level("INFO"):
        response = client.get("/healthz")
    assert response.status_code == 200
    request_id = response.headers["x-request-id"]
    found = False
    for record in caplog.records:
        try:
            log_entry = json.loads(record.message)
            if log_entry.get("request_id") == request_id:
                found = True
                break
        except json.JSONDecodeError:
            continue
    assert found
