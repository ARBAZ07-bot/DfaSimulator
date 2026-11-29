"""
app.py
------
Flask web server. It does two jobs:

1. Serves the four HTML pages (home, simulator, builder, theory).
2. Exposes a small JSON API. The browser never decides ACCEPTED or
   REJECTED by itself - it always asks this server, which uses
   dfa_engine.py. The backend is the single source of truth.

API summary (all responses are JSON):
    GET  /api/dfas                -> list of predefined DFAs
    GET  /api/dfas/<id>           -> one predefined DFA + table + formal definition
    POST /api/validate            -> body: {"dfa": {...}}
    POST /api/simulate            -> body: {"dfa_id": "even_ones", "input": "1011"}
                                     or    {"dfa": {...custom...}, "input": "1011"}
    POST /api/complete-with-sink  -> body: {"dfa": {...partial...}}

Run with:  python app.py   then open http://127.0.0.1:5050
"""

import os

from flask import Flask, jsonify, render_template, request

from dfa_engine import (
    DFAValidationError,
    complete_with_sink,
    get_formal_definition,
    get_transition_table,
    simulate_dfa,
    to_dot,
    validate_dfa,
)
from predefined_dfas import get_predefined_dfa, list_predefined_dfas

app = Flask(__name__)
# Reject request bodies bigger than 100 KB (a DFA is tiny; this blocks abuse).
app.config["MAX_CONTENT_LENGTH"] = 100 * 1024


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def error_response(errors, status=400):
    if isinstance(errors, str):
        errors = [errors]
    return jsonify({"ok": False, "errors": errors}), status


def read_json_body():
    """Return the parsed JSON object, or None if the body isn't a JSON object."""
    data = request.get_json(silent=True)
    return data if isinstance(data, dict) else None


def describe_dfa(dfa):
    """Everything the UI needs to show one DFA."""
    clean = validate_dfa(dfa)
    payload = dict(dfa)              # keep extra info such as examples/explanation
    payload.update(clean)
    payload["table"] = get_transition_table(clean)
    payload["formal"] = get_formal_definition(clean)
    payload["dot"] = to_dot(clean)
    return payload


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------

@app.route("/")
def home():
    return render_template("index.html", dfas=list_predefined_dfas(), active="home")


@app.route("/simulator")
def simulator():
    return render_template("simulator.html", dfas=list_predefined_dfas(), active="simulator")


@app.route("/builder")
def builder():
    return render_template("builder.html", active="builder")


@app.route("/theory")
def theory():
    return render_template("theory.html", active="theory")


# ---------------------------------------------------------------------------
# JSON API
# ---------------------------------------------------------------------------

@app.get("/api/dfas")
def api_list_dfas():
    return jsonify({"ok": True, "dfas": list_predefined_dfas()})


@app.get("/api/dfas/<dfa_id>")
def api_get_dfa(dfa_id):
    dfa = get_predefined_dfa(dfa_id)
    if dfa is None:
        return error_response(f"No predefined DFA called '{dfa_id}'.", 404)
    return jsonify({"ok": True, "dfa": describe_dfa(dfa)})


@app.post("/api/validate")
def api_validate():
    body = read_json_body()
    if body is None or "dfa" not in body:
        return error_response('Send a JSON object like {"dfa": {...}}.')
    try:
        return jsonify({"ok": True, "dfa": describe_dfa(body["dfa"])})
    except DFAValidationError as exc:
        return error_response(exc.errors, 422)


@app.post("/api/complete-with-sink")
def api_complete_with_sink():
    body = read_json_body()
    if body is None or not isinstance(body.get("dfa"), dict):
        return error_response('Send a JSON object like {"dfa": {...}}.')
    completed, sink = complete_with_sink(body["dfa"])
    try:
        return jsonify({"ok": True, "sink_state": sink, "dfa": describe_dfa(completed)})
    except DFAValidationError as exc:
        return error_response(exc.errors, 422)


@app.post("/api/simulate")
def api_simulate():
    body = read_json_body()
    if body is None:
        return error_response("Request body must be a JSON object.")

    input_string = body.get("input", "")
    if not isinstance(input_string, str):
        return error_response("'input' must be a string.")

    if "dfa_id" in body:
        dfa = get_predefined_dfa(body["dfa_id"])
        if dfa is None:
            return error_response(f"No predefined DFA called '{body['dfa_id']}'.", 404)
    elif "dfa" in body:
        dfa = body["dfa"]
    else:
        return error_response("Provide either 'dfa_id' or 'dfa'.")

    try:
        result = simulate_dfa(dfa, input_string)
    except DFAValidationError as exc:
        return error_response(exc.errors, 422)
    return jsonify({"ok": True, "result": result})


# ---------------------------------------------------------------------------
# Error handlers: always answer API calls with JSON, never an HTML crash page
# ---------------------------------------------------------------------------

@app.errorhandler(404)
def not_found(_error):
    if request.path.startswith("/api/"):
        return error_response("Not found.", 404)
    return render_template("index.html", dfas=list_predefined_dfas(), active="home"), 404


@app.errorhandler(405)
def method_not_allowed(_error):
    return error_response("HTTP method not allowed for this URL.", 405)


@app.errorhandler(413)
def too_large(_error):
    return error_response("Request is too large.", 413)


@app.errorhandler(500)
def server_error(_error):
    return error_response("Unexpected server error.", 500)


if __name__ == "__main__":
    # Debug mode is OFF by default. Turn it on only while developing:
    #   FLASK_DEBUG=1 python app.py
    debug = os.environ.get("FLASK_DEBUG") == "1"
    # Port 5050, not Flask's usual 5000: on macOS 12+ the AirPlay Receiver
    # already uses port 5000, which causes "Address already in use" / 403.
    port = int(os.environ.get("PORT", "5050"))
    app.run(host="127.0.0.1", port=port, debug=debug)
