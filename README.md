# Interactive DFA Simulator

**Learn, Build, and Simulate Deterministic Finite Automata.**
A Theory of Computation project (3rd Year B.Tech CSE, team of 3) built with Python + Flask, HTML/CSS/JavaScript and Graphviz.

A DFA is the 5-tuple **M = (Q, Σ, δ, q0, F)**. This web app lets you pick one of four textbook DFAs (or build your own), type a string, and watch the machine read it one symbol at a time — with a live transition diagram, transition table, formal definition, full execution trace and a final **ACCEPTED / REJECTED** verdict computed by the Python backend.

---

## 1. Features

| # | Feature | Where |
|---|---------|-------|
| 1 | Home dashboard with formal definition and quick links | `/` |
| 2 | Four predefined DFAs (even 1s, ends with 01, even 0s & odd 1s, contains 101) with state meanings, examples and explanations | `/simulator` |
| 3 | Input string simulator: current state, symbol, next state, step number, full trace, verdict | `/simulator` |
| 4 | Step controls: Start, Next, Previous, Play, Pause, Reset, speed, keyboard shortcuts (← → Space R) | simulator & builder |
| 5 | Transition diagram generated from the real table (start arrow, double circles, self-loops, highlighted path) | simulator & builder |
| 6 | Custom DFA builder with strict validation, optional dead-state completion, JSON save/load | `/builder` |
| 7 | Formal definition panel: Q, Σ, δ, q0, F + how each maps to the code | simulator & builder |
| 8 | Theory section: 12 short topics incl. DFA vs NFA and limitations | `/theory` |
| 9 | 86 automated tests (engine, exhaustive DFA proofs, validation, API) | `tests/` |
| 10 | Responsive, keyboard-friendly UI; works fully offline | everywhere |

## 2. Project structure

```
dfa-simulator/
├── app.py                  Flask server: pages + JSON API (no DFA logic here)
├── dfa_engine.py           The DFA mathematics: validate, simulate, table, formal def, DOT
├── predefined_dfas.py      The four textbook DFAs + explanations and examples
├── requirements.txt        Pinned dependencies
├── README.md               This file
├── .gitignore
├── templates/
│   ├── base.html           Shared layout (header, nav, footer)
│   ├── _sim_panel.html     Shared simulation panel (used by simulator + builder)
│   ├── index.html          Home dashboard
│   ├── simulator.html      Predefined DFA simulator
│   ├── builder.html        Custom DFA builder
│   └── theory.html         Learning section
├── static/
│   ├── css/style.css
│   ├── js/diagram.js       Builds Graphviz DOT from the table and draws it
│   ├── js/simulator.js     Simulation panel: API calls, stepping, highlighting
│   ├── js/builder.js       Builder form, validation calls, JSON import/export
│   └── vendor/viz-global.js  Graphviz compiled to WebAssembly (@viz-js/viz 3.31.0, MIT)
├── tests/
│   ├── conftest.py
│   ├── test_dfa_engine.py
│   ├── test_predefined_dfas.py
│   ├── test_validation.py
│   └── test_api.py
└── docs/
    ├── project_report.md
    ├── viva_questions.md
    ├── presentation_outline.md
    ├── team_division.md
    └── manual_testing_checklist.md
```

**Changes from the suggested structure (and why):**
- `templates/base.html` and `_sim_panel.html` were added so the header and the simulation panel are written once and reused (no duplicate code).
- `static/vendor/viz-global.js` is the Graphviz library saved inside the project, so the diagram works **without internet** during the demo. No CDN, no API key.
- `tests/test_api.py` was added to test the Flask routes end to end.
- `static/images/` was left out because the app uses no image files (the diagrams are generated).

## 3. Setup and run on macOS (Intel and Apple Silicon M1/M2/M3/M4)

Open **Terminal** (Cmd + Space → type "Terminal").

**Step 1 — Check Python.** You need Python 3.9 or newer.
```bash
python3 --version
```
If you see `command not found`, install Python from https://www.python.org/downloads/macos/ (the "universal2" installer works on Apple Silicon and Intel), or run `xcode-select --install`.

**Step 2 — Go to the project folder.** Unzip the project, then:
```bash
cd ~/Downloads/dfa-simulator      # change the path to wherever you unzipped it
```
(Creating it yourself instead? `mkdir dfa-simulator && cd dfa-simulator`, then copy the files in.)

**Step 3 — Create a virtual environment** (a private box for this project's packages):
```bash
python3 -m venv .venv
```

**Step 4 — Activate it.** Your prompt will start with `(.venv)`:
```bash
source .venv/bin/activate
```
Do this every time you open a new Terminal window for the project.

**Step 5 — Install the dependencies** (Flask and pytest):
```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

**Step 6 — Run the app:**
```bash
python app.py
```
You should see `Running on http://127.0.0.1:5050`. Leave this window open.

**Step 7 — Open it.** In Safari or Chrome go to **http://127.0.0.1:5050**

Stop the server with **Ctrl + C**. Leave the virtual environment with `deactivate`.

> **Why port 5050 and not 5000?** On macOS 12 and later, *AirPlay Receiver* already uses port 5000. To use another port: `PORT=8000 python app.py`.

> **Debug mode** is off by default. While developing you can enable auto-reload with `FLASK_DEBUG=1 python app.py`. Never use debug mode on a public server — it allows running code from the browser.

### Windows / Linux
Same steps; on Windows use `py -m venv .venv` and `.venv\Scripts\activate`.

## 4. Running the automated tests

With the virtual environment active, from the project folder:
```bash
python -m pytest            # short summary
python -m pytest -v         # one line per test
python -m pytest tests/test_predefined_dfas.py -v   # just one file
```
Expected: **86 passed**. `test_predefined_dfas.py` checks each predefined DFA against a plain Python definition of its language on all 2047 binary strings of length 0–10, so the machines are proven correct, not just spot-checked.

The manual browser checklist is in `docs/manual_testing_checklist.md`.

## 5. How the parts connect

```
Browser (HTML/CSS/JS)                         Flask (app.py)                 dfa_engine.py
──────────────────────                        ──────────────                 ─────────────
simulator.js ── POST /api/simulate ─────────▶ api_simulate() ─────────────▶ simulate_dfa()
             ◀── JSON trace + verdict ──────                                  validate_dfa()
                                                                              validate_input_string()
builder.js   ── POST /api/validate ─────────▶ api_validate() ─────────────▶ validate_dfa(), get_transition_table(),
             ── POST /api/complete-with-sink                                  get_formal_definition(), complete_with_sink()
simulator.js ── GET  /api/dfas/<id> ────────▶ api_get_dfa() ── predefined_dfas.get_predefined_dfa()
diagram.js   draws the returned table with Graphviz (in the browser)
```

The **server decides** acceptance. The browser only animates the trace it received.

### API reference

| Method | URL | Body | Success | Errors |
|---|---|---|---|---|
| GET | `/api/dfas` | – | list of DFAs | – |
| GET | `/api/dfas/<id>` | – | DFA + `table`, `formal`, `dot` | 404 |
| POST | `/api/simulate` | `{"dfa_id": "even_ones", "input": "1011"}` or `{"dfa": {...}, "input": "..."}` | `{"ok": true, "result": {...}}` | 400 malformed, 404 unknown id, 422 invalid DFA/input |
| POST | `/api/validate` | `{"dfa": {...}}` | described DFA | 400, 422 with list of errors |
| POST | `/api/complete-with-sink` | `{"dfa": {...partial...}}` | completed DFA + `sink_state` | 400, 422 |

Example result of `/api/simulate`:
```json
{"ok": true, "result": {
  "input": "1011", "is_empty": false, "start_state": "q0",
  "steps": [{"step": 1, "current_state": "q0", "symbol": "1", "next_state": "q1", "processed": "1", "remaining": "011"}, "..."],
  "path": ["q0", "q1", "q1", "q0", "q1"],
  "final_state": "q1", "accepted": false, "result": "REJECTED"}}
```

DFA JSON format (also used by the builder's Save/Load box):
```json
{
  "name": "Even number of 1s",
  "states": ["q0", "q1"],
  "alphabet": ["0", "1"],
  "transitions": {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q1", "1": "q0"}},
  "start_state": "q0",
  "accept_states": ["q0"]
}
```

## 6. Design decisions (documented choices)

- **Each alphabet symbol is one character.** Then "0110" has only one meaning. Multi-character symbols are rejected with a clear message.
- **State names** use letters, digits and `_` (e.g. `q0`, `even`, `q_dead`), max 20 characters.
- **Limits:** 50 states, 20 symbols, 1000-character input, 100 KB request body. They keep the server safe and are far above classroom needs.
- **Missing transitions are errors** by default (a DFA's δ must be total). The builder offers an opt-in checkbox that sends every missing transition to a new non-accepting **dead state** `q_dead` that loops to itself — this does not change the language.
- **Invalid input is neither accepted nor rejected** — it is reported as invalid and not simulated.
- **"Determinism"** is guaranteed by the data structure: `transitions[state][symbol]` can hold only one value.

## 7. Troubleshooting

| Problem | Fix |
|---|---|
| `python3: command not found` | Install Python 3 from python.org or `xcode-select --install`. |
| `ModuleNotFoundError: No module named 'flask'` | The venv is not active or deps not installed: `source .venv/bin/activate` then `python -m pip install -r requirements.txt`. |
| `Address already in use` / port busy | Another program uses the port. Run `PORT=8000 python app.py` and open http://127.0.0.1:8000, or stop the old server (Ctrl + C in its window). |
| Browser shows "403 Forbidden" at :5000 | That's AirPlay Receiver, not this app. Use port 5050 (default) — or turn off System Settings → General → AirDrop & Handoff → AirPlay Receiver. |
| `error: externally-managed-environment` | You are installing outside the venv. Activate `.venv` first. |
| `zsh: permission denied` when activating | Use `source .venv/bin/activate` (with `source`), not `./.venv/bin/activate`. |
| Diagram says "Could not draw the diagram" | Hard-refresh (Cmd + Shift + R). Make sure `static/vendor/viz-global.js` exists. Use a current Safari/Chrome/Firefox (WebAssembly needed). |
| Page changes don't appear | Hard-refresh the browser (Cmd + Shift + R) to clear cached CSS/JS. |
| "Cannot reach the server" in the app | The Terminal running `python app.py` was closed or stopped — start it again. |
| `pytest: command not found` | Use `python -m pytest` with the venv active. |
| Venv broken after a Python upgrade | `rm -rf .venv` and repeat steps 3–5. |

## 8. Final submission checklist

- [ ] `python -m pytest` shows all tests passing on the demo laptop
- [ ] `python app.py` runs and all four pages open
- [ ] Each predefined DFA: diagram, table, formal definition and examples appear
- [ ] Trace for `1011` on DFA A matches the report (q0→q1→q1→q0→q1, REJECTED)
- [ ] ε (empty input) gives the correct result on DFA A (accepted) and DFA D (rejected)
- [ ] Invalid input (e.g. `10a1`) shows a red error, not a verdict
- [ ] Builder: missing transition shows errors; dead-state option works; custom DFA simulates
- [ ] Screenshots captured and pasted into the report (see report §16)
- [ ] Team names, roll numbers, guide name filled in on the report cover page and slides
- [ ] Every member has rehearsed the demo and read `docs/viva_questions.md`
- [ ] Project zipped **without** `.venv/` and `__pycache__/`

## 9. Credits

Graphviz in the browser: [@viz-js/viz](https://github.com/mdaines/viz-js) (MIT licence), bundled in `static/vendor/`.
