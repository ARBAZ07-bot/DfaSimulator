# Presentation and Demonstration Plan (5–10 minutes)

## Before you start (5 minutes before your slot)
- Laptop charged, Wi-Fi not needed.
- Terminal: `cd dfa-simulator && source .venv/bin/activate && python app.py`
- Browser tab 1: http://127.0.0.1:5050 (Home). Tab 2: `/builder`. Zoom browser to 125% so the examiner can read.
- Second Terminal ready with `python -m pytest -v` typed (don't press Enter yet).
- Close notifications (Focus mode).

## Live demonstration script

| Time | Who | Do | Say (key points) |
|---|---|---|---|
| 0:00–0:45 | S3 | Title slide | Project name, team, goal: "make the invisible process of a DFA visible." |
| 0:45–1:45 | S1 | Home page → formal definition card | M = (Q, Σ, δ, q0, F); deterministic = exactly one next state; accept iff final state ∈ F. |
| 1:45–2:30 | S1 | Simulator → DFA A | Point at the diagram (start arrow, double circle, self-loops), the table and the formal panel; "q0 = even 1s, q1 = odd". |
| 2:30–4:00 | S2 | Type `1011` → Start → Next ×4 | Each step: current state, symbol, next state; red edge, amber state, tape. Final q1 ∉ F → **REJECTED**. Click Prev once to show going back; Reset. |
| 4:00–4:30 | S2 | Click chip `ε`, then DFA D with `0101` and Play | Empty string accepted because q0 ∈ F; Play animates; DFA D accepts once 101 seen (trap state). |
| 4:30–5:00 | S2 | Type `10a1` → Start | Invalid symbol is reported with its position, not accepted or rejected. |
| 5:00–6:30 | S3 | Builder → states `a, b`, alphabet `x, y` → table → fill only δ(a,x)=b → Validate | Server lists every missing transition. Tick dead-state option → valid; run `xy` → REJECTED in `q_dead`. |
| 6:30–7:15 | S1 | Terminal: run `python -m pytest -v` | 86 tests pass; predefined DFAs checked on all 2047 binary strings up to length 10. |
| 7:15–8:00 | All | Contribution slide | Each person: one sentence on what they built. |
| 8:00–8:30 | S3 | Conclusion slide | Learning outcomes, limitations, future scope. Invite questions. |

**Backup plan:** if anything fails live, have screenshots of every step in the last slides (from report §14).

## Suggested slide structure (10–12 slides)

1. **Title and team members** — Interactive DFA Simulator; names, roll numbers, guide, course.
2. **Problem statement** — DFAs taught as static pictures; hard to trace strings and check designs.
3. **DFA theory** — 5-tuple, δ : Q × Σ → Q, acceptance rule, ε rule. One small diagram (DFA A).
4. **Objectives** — simulate, visualise, build, validate, teach.
5. **System architecture** — three-layer block diagram (browser ↔ Flask ↔ dfa_engine), "backend is the source of truth".
6. **Technology stack** — Python, Flask, HTML/CSS/JS, Graphviz (viz.js), pytest, JSON. Why each.
7. **Main features** — predefined DFAs, step-by-step simulator, auto-generated diagrams, custom builder with validation, formal panel, theory section (screenshot collage).
8. **Algorithm & complexity** — simulation pseudocode; O(n) time; O(1) vs O(n) space with/without trace.
9. **Demonstration** — (switch to live app)
10. **Testing** — 86 automated tests, exhaustive check, sample test table, pytest screenshot.
11. **Team contribution** — three columns: Engine & theory / Frontend & visualisation / Integration, builder & docs.
12. **Limitations and future scope** — DFA only, single-char symbols; next: NFA→DFA, minimisation, regex.
13. **Conclusion** — what we learned: formal definitions map directly to code; validation matters; testing proves correctness. "Thank you — questions?"

## Learning outcomes to mention
- Translating a formal mathematical definition into a data structure and algorithm.
- Importance of total, deterministic transition functions and of edge cases (ε, invalid symbols).
- Separation of logic, server and interface; designing a JSON API.
- Proving correctness with exhaustive automated testing.
