"""End-to-end tests of the Flask routes using Flask's built-in test client."""
import pytest

from app import app

EVEN_ONES = {
    "states": ["q0", "q1"],
    "alphabet": ["0", "1"],
    "transitions": {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q1", "1": "q0"}},
    "start_state": "q0",
    "accept_states": ["q0"],
}


@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as c:
        yield c


@pytest.mark.parametrize("path", ["/", "/simulator", "/builder", "/theory",
                                  "/static/vendor/viz-global.js", "/static/js/simulator.js"])
def test_pages_load(client, path):
    assert client.get(path).status_code == 200


def test_list_and_get_dfa(client):
    data = client.get("/api/dfas").get_json()
    assert data["ok"] and len(data["dfas"]) == 4
    one = client.get("/api/dfas/ends_with_01").get_json()["dfa"]
    assert one["formal"]["F"] == "{q2}"
    assert len(one["table"]["rows"]) == 3
    assert "digraph" in one["dot"]


def test_unknown_dfa_is_404_json(client):
    r = client.get("/api/dfas/nope")
    assert r.status_code == 404 and r.get_json()["ok"] is False


def test_simulate_predefined(client):
    r = client.post("/api/simulate", json={"dfa_id": "even_ones", "input": "1011"})
    res = r.get_json()["result"]
    assert r.status_code == 200
    assert res["path"] == ["q0", "q1", "q1", "q0", "q1"]
    assert res["result"] == "REJECTED"


def test_simulate_custom(client):
    r = client.post("/api/simulate", json={"dfa": EVEN_ONES, "input": "11"})
    assert r.get_json()["result"]["result"] == "ACCEPTED"


def test_simulate_empty_string(client):
    res = client.post("/api/simulate", json={"dfa_id": "contains_101", "input": ""}).get_json()["result"]
    assert res["is_empty"] and res["result"] == "REJECTED"


def test_simulate_invalid_symbol_is_422(client):
    r = client.post("/api/simulate", json={"dfa_id": "even_ones", "input": "12"})
    assert r.status_code == 422
    assert "Invalid input" in r.get_json()["errors"][0]


def test_simulate_invalid_custom_dfa_is_422(client):
    bad = dict(EVEN_ONES, start_state="zz")
    r = client.post("/api/simulate", json={"dfa": bad, "input": "1"})
    assert r.status_code == 422


@pytest.mark.parametrize("body", [
    "not json", "[1,2,3]", '{"input": "01"}', '{"dfa_id": "even_ones", "input": 5}',
])
def test_malformed_requests_are_400(client, body):
    r = client.post("/api/simulate", data=body, content_type="application/json")
    assert r.status_code == 400
    assert r.get_json()["ok"] is False


def test_validate_endpoint(client):
    ok = client.post("/api/validate", json={"dfa": EVEN_ONES})
    assert ok.status_code == 200 and ok.get_json()["dfa"]["formal"]["Q"] == "{q0, q1}"
    partial = {**EVEN_ONES, "transitions": {"q0": {"0": "q0"}}}
    bad = client.post("/api/validate", json={"dfa": partial})
    assert bad.status_code == 422
    assert "Missing transition δ(q0, 1)." in bad.get_json()["errors"]


def test_complete_with_sink_endpoint(client):
    partial = {**EVEN_ONES, "transitions": {"q0": {"0": "q0"}}}
    data = client.post("/api/complete-with-sink", json={"dfa": partial}).get_json()
    assert data["ok"] and data["sink_state"] == "q_dead"
    assert "q_dead" in data["dfa"]["states"]


def test_wrong_method_is_405_json(client):
    r = client.get("/api/simulate")
    assert r.status_code == 405 and r.get_json()["ok"] is False


def test_too_large_body_is_413(client):
    r = client.post("/api/simulate", data="x" * 200_000, content_type="application/json")
    assert r.status_code == 413
