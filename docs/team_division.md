# Division of Work — Team of Three

The work is split into three balanced modules. Everyone must still understand the whole project: the viva can ask anyone about any part.

## Student 1 — DFA Engine and Automata Theory

**Owns:** `dfa_engine.py`, `predefined_dfas.py`, `tests/test_dfa_engine.py`, `tests/test_predefined_dfas.py`, `tests/test_validation.py`, report §5, §6, §11, §12.

Tasks:
1. Define the DFA dictionary format (agree it with S2 and S3 on day 1 — it is the contract).
2. Implement `validate_dfa()` with clear, complete error messages.
3. Implement `validate_input_string()`, `simulate_dfa()`, `run_dfa()`.
4. Implement `get_transition_table()`, `get_formal_definition()`, `to_dot()`, `complete_with_sink()`.
5. Design DFAs A–D, write state meanings, explanations and example strings.
6. Write unit tests, including the exhaustive language check.
7. Prepare the theory part of the presentation and complexity answers.

## Student 2 — Frontend and Visualisation

**Owns:** `templates/base.html`, `index.html`, `simulator.html`, `_sim_panel.html`, `theory.html`, `static/css/style.css`, `static/js/simulator.js`, `static/js/diagram.js`, `static/vendor/`, `docs/manual_testing_checklist.md`.

Tasks:
1. Layout, navigation, colours and responsive design.
2. Home dashboard and theory page content.
3. Transition table and formal-definition panels.
4. `diagram.js`: DOT generation from the table, highlighting (current state, active edge, visited path, verdict colours).
5. Step controls (Start/Next/Prev/Play/Pause/Reset, speed, keyboard shortcuts), tape, trace list, result banner.
6. Invalid-input display.
7. Run the manual testing checklist on Safari and Chrome, desktop and phone width.

## Student 3 — Integration, Custom Builder, Documentation

**Owns:** `app.py`, `templates/builder.html`, `static/js/builder.js`, `tests/test_api.py`, `README.md`, `requirements.txt`, `docs/project_report.md`, `docs/presentation_outline.md`, `docs/viva_questions.md`.

Tasks:
1. Flask page routes and the JSON API; status codes and error handlers; request size limit.
2. Connect simulator page to the API (with S2).
3. Builder: table editor, accept/start selection, validation calls, dead-state option, JSON save/load.
4. API tests and end-to-end testing.
5. Setup instructions, troubleshooting, report, slides, viva notes; coordinate final integration.

## Integration dependencies

```
S1: DFA JSON format ──▶ S3: API request/response format ──▶ S2: UI reads the response
S1: simulate_dfa() result fields (steps, path, final_state, accepted, result) ──▶ S2 simulator.js
S1: validate_dfa() error list ──▶ S3 /api/validate ──▶ S3 builder.js error box
S2: _sim_panel.html + simulator.js createPanel() ──▶ S3 builder page reuses it
```
Rule: any change to a JSON field name must be agreed by all three and tests updated the same day.

## Milestone plan (about 3 weeks)

| Week | Student 1 | Student 2 | Student 3 | Team checkpoint |
|---|---|---|---|---|
| 1 (days 1–2) | DFA format; DFA A by hand | Page layout & CSS | Flask skeleton, routes | Format frozen; pages load |
| 1 (days 3–7) | validate + simulate + tests | Table, formal panel, diagram | `/api/dfas`, `/api/simulate` | Run 1011 on DFA A end to end |
| 2 | DFAs B–D, exhaustive tests, sink helper | Step controls, highlighting, tape, trace | Builder page, `/api/validate`, `/api/complete-with-sink`, API tests | All features working |
| 3 (days 1–3) | Fix bugs; theory slides | Manual checklist, mobile, polish | README, report draft, screenshots | Full test pass on demo laptop |
| 3 (days 4–7) | Viva practice | Viva practice | Slides, final report | Two full rehearsals of the 8-minute demo |

## Final integration checklist
- [ ] `python -m pytest` — all tests pass
- [ ] Fresh clone/unzip → venv → install → run works on the **demo laptop**
- [ ] Simulator shows the same result as the report test table for T1–T13
- [ ] Builder error messages appear for missing transition, bad destination, bad start state
- [ ] Builder-created DFA simulates with diagram and highlights
- [ ] Manual checklist completed and ticked by S2
- [ ] Report screenshots match the final version of the app
- [ ] Each member can explain one module of each other member in 2 minutes
