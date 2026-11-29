# INTERACTIVE DFA SIMULATOR

### A Project Report submitted for the course *Theory of Computation*

**Bachelor of Technology — Computer Science and Engineering (3rd Year)**

| | |
|---|---|
| Submitted by | 1. ____________ (Roll No. ________) <br> 2. ____________ (Roll No. ________) <br> 3. ____________ (Roll No. ________) |
| Under the guidance of | ____________ |
| Department | Computer Science and Engineering |
| Institution | ____________ |
| Academic year | 2026–27 |

> Fill in the blanks above before printing. Insert the college logo at the top of the cover page.

---

## Abstract

Deterministic Finite Automata (DFAs) are the foundation of formal language theory and are used in compilers, pattern matching and protocol design, yet students usually meet them only as static diagrams on paper. This project presents the **Interactive DFA Simulator**, a web application that lets a learner select or construct a DFA, enter an input string, and watch the machine process the string one symbol at a time. The application displays the formal 5-tuple M = (Q, Σ, δ, q0, F), the transition table, an automatically generated state-transition diagram with the current state and active transition highlighted, a complete execution trace and the final acceptance decision. The backend, written in Python with Flask, is the single authority on simulation results and strictly validates every DFA for completeness and determinism. Four predefined DFAs are proven correct by automated exhaustive testing over all binary strings up to length 10. The project demonstrates that a DFA can be implemented as a constant-time table lookup per symbol, giving O(n) simulation time for an input of length n.

**Keywords:** finite automata, DFA, regular languages, transition function, simulation, Flask, Graphviz.

---

## 1. Introduction

Automata theory studies abstract machines and the problems they can solve. The simplest such machine is the finite automaton: it has a fixed, finite amount of memory represented by its states, reads its input once from left to right, and finally answers *yes* (accept) or *no* (reject).

A DFA is called *deterministic* because, for every state and every input symbol, there is exactly one next state. This makes its behaviour completely predictable and easy to simulate on a computer. The set of all strings accepted by a DFA is called its language, and the languages recognised by DFAs are exactly the *regular languages*.

Textbooks present DFAs as diagrams and tables, but the dynamic part — how the machine moves while reading a string — is left to the reader's imagination. An interactive simulator turns this mental process into something visible and testable.

## 2. Problem Statement

Students find it difficult to:
1. connect the formal definition M = (Q, Σ, δ, q0, F) with the diagram and the table;
2. trace a string through a DFA without mistakes, especially for longer strings;
3. check whether a DFA they designed is complete and correct;
4. understand edge cases such as the empty string ε and symbols outside the alphabet.

The aim is to build a reliable, easy-to-use tool that simulates any valid DFA step by step, visualises the computation, and validates user-designed DFAs against the formal definition.

## 3. Objectives

1. Implement a correct DFA simulation engine based on the formal definition.
2. Provide at least four predefined, mathematically verified DFAs.
3. Show each transition step by step with Next/Previous/Play/Pause/Reset controls.
4. Generate the state-transition diagram automatically from the transition table.
5. Allow users to build, validate and simulate their own DFAs.
6. Display the formal 5-tuple and transition table for any DFA.
7. Handle the empty string, invalid symbols and incomplete DFAs correctly.
8. Verify correctness with automated tests.
9. Provide a short theory section for self-learning.

## 4. Scope of the Project

**In scope:** deterministic finite automata with a finite alphabet of single-character symbols; up to 50 states and 20 symbols; input strings up to 1000 symbols; local execution on a laptop through a web browser.

**Out of scope:** NFAs and ε-NFAs, DFA minimisation, regular-expression conversion, pushdown automata and Turing machines, user accounts, databases and online hosting. These are listed under Future Enhancements.

## 5. Theory of DFA

### 5.1 Components
- **State:** a summary of what the machine has seen so far.
- **Alphabet Σ:** the symbols that may appear in the input.
- **Transition function δ:** the rule saying where to go from each state on each symbol.
- **Start state q0:** where every computation begins.
- **Accepting states F:** if the machine ends here, the string is accepted.

### 5.2 How a DFA processes a string
For an input w = a1 a2 … an:
1. Set current state = q0.
2. For i = 1 to n: current state = δ(current state, ai).
3. If current state ∈ F → ACCEPT, else → REJECT.

For the empty string ε (n = 0), step 2 is skipped, so ε is accepted if and only if q0 ∈ F.

### 5.3 Extended transition function
δ̂ : Q × Σ* → Q is defined by
- δ̂(q, ε) = q
- δ̂(q, wa) = δ(δ̂(q, w), a)

and the language of M is L(M) = { w ∈ Σ* | δ̂(q0, w) ∈ F }.

### 5.4 DFA vs NFA
An NFA may have zero, one or several next states for a (state, symbol) pair and may use ε-moves. Every NFA can be converted to an equivalent DFA by the subset construction, so both recognise exactly the regular languages; the DFA may need up to 2ⁿ states.

## 6. Formal Mathematical Definition

A DFA is a 5-tuple **M = (Q, Σ, δ, q0, F)** where

- Q is a finite, non-empty set of states;
- Σ is a finite, non-empty input alphabet;
- δ : Q × Σ → Q is a **total** function (defined for every pair);
- q0 ∈ Q is the start state;
- F ⊆ Q is the set of accepting states (F may be empty).

**Correspondence with the implementation (`dfa_engine.py`):**

| Mathematics | Python | Check done by `validate_dfa()` |
|---|---|---|
| Q | `dfa["states"]` (list of unique names) | non-empty, unique, valid names |
| Σ | `dfa["alphabet"]` | non-empty, unique, one character each |
| δ(q, a) | `dfa["transitions"][q][a]` | defined for every q ∈ Q, a ∈ Σ; destination ∈ Q |
| q0 | `dfa["start_state"]` | must be in Q |
| F | `dfa["accept_states"]` | every element must be in Q |

## 7. Technology Stack

| Layer | Technology | Purpose |
|---|---|---|
| Language | Python 3 | DFA engine and server |
| Web framework | Flask 3.0.3 | Serves pages and JSON API |
| Front end | HTML5, CSS3, JavaScript (no framework) | User interface, step controls |
| Visualisation | Graphviz via @viz-js/viz 3.31.0 (WebAssembly, bundled locally) | Draws state diagrams from DOT text |
| Data exchange | JSON | DFA definitions and simulation results |
| Testing | pytest 8.3.3 | Automated unit and API tests |

No database, no paid service, no API key, and no internet connection are needed at run time.

## 8. System Architecture

The system follows a three-layer design:

```
┌──────────────────────────────────────────────────────────────┐
│ PRESENTATION LAYER (browser)                                 │
│ index / simulator / builder / theory pages                   │
│ simulator.js · builder.js · diagram.js (Graphviz)            │
└───────────────▲───────────────────────────┬──────────────────┘
                │ JSON responses            │ HTTP + JSON requests
┌───────────────┴───────────────────────────▼──────────────────┐
│ APPLICATION LAYER — app.py (Flask)                           │
│ routes, request checking, HTTP status codes, error handlers  │
└───────────────▲───────────────────────────┬──────────────────┘
                │ Python dicts              │ function calls
┌───────────────┴───────────────────────────▼──────────────────┐
│ LOGIC LAYER — dfa_engine.py + predefined_dfas.py             │
│ validate_dfa · validate_input_string · simulate_dfa          │
│ get_transition_table · get_formal_definition · to_dot        │
│ complete_with_sink · get_predefined_dfa                      │
└──────────────────────────────────────────────────────────────┘
```

> **Diagram to include:** redraw this as a block diagram (e.g. in draw.io) and place it here as *Figure 1: System architecture*.

Key principle: the logic layer has no knowledge of Flask or HTML, so it can be tested on its own, and the backend — not the browser — decides acceptance.

## 9. Module Descriptions

**9.1 `dfa_engine.py` (Student 1).** Pure Python functions:
- `validate_dfa(dfa)` — checks all five components and returns a cleaned copy, or raises `DFAValidationError` listing *every* problem.
- `validate_input_string(s, Σ)` — ensures every symbol of s is in Σ and reports the position of each invalid symbol.
- `simulate_dfa(dfa, s)` — runs the DFA and returns the trace, path, final state and verdict.
- `run_dfa(dfa, s)` — fast verdict without storing a trace (O(1) extra memory).
- `get_transition_table`, `get_formal_definition`, `to_dot` — presentation helpers.
- `complete_with_sink` — optional dead-state completion of a partial DFA.

**9.2 `predefined_dfas.py` (Student 1).** Four DFAs with state meanings, explanations and example strings, plus `get_predefined_dfa(id)`.

**9.3 `app.py` (Student 3).** Page routes (`/`, `/simulator`, `/builder`, `/theory`) and API routes (`/api/dfas`, `/api/dfas/<id>`, `/api/simulate`, `/api/validate`, `/api/complete-with-sink`). Returns JSON errors with status 400/404/405/413/422 instead of crashing.

**9.4 Front end (Student 2).** `simulator.js` — loads a DFA, sends the input, animates the returned trace, highlights the table row/cell and trace line. `diagram.js` — converts the DFA into Graphviz DOT text and renders it with highlighting. `style.css` — layout and visual language.

**9.5 `builder.js` (Student 3).** Generates the δ table editor from the user's states and alphabet, collects the DFA as JSON, calls the validation API, and supports JSON save/load.

## 10. Data Flow and Execution Workflow

1. User opens `/simulator?dfa=even_ones`.
2. `simulator.js` requests `GET /api/dfas/even_ones`.
3. Flask loads the DFA, validates it and returns the DFA with its table, formal definition and DOT text.
4. The browser draws the table, formal panel and diagram.
5. User types `1011` and presses **Start** → `POST /api/simulate {"dfa_id":"even_ones","input":"1011"}`.
6. Flask calls `simulate_dfa`, which validates the DFA, validates the input, follows δ for each symbol and records each step.
7. The JSON result (steps, path, final state, verdict) returns to the browser.
8. Next/Prev/Play move a position *k* (0…n) through the trace; at k = n the verdict is shown.
9. If the input has an invalid symbol, step 6 raises an error, Flask returns **422** with a message, and the browser shows the error and marks the bad symbols in red.

> **Diagram to include:** *Figure 2: Sequence diagram* — Browser → Flask → dfa_engine and back, for steps 5–7.

## 11. DFA Transition Diagrams and Tables

(→ start state, * accepting state)

### DFA A — Even number of 1s
L = { w ∈ {0,1}* | w has an even number of 1s }

| δ | 0 | 1 |
|---|---|---|
| → * q0 | q0 | q1 |
| q1 | q1 | q0 |

M = ({q0, q1}, {0,1}, δ, q0, {q0}). q0 = even 1s so far, q1 = odd 1s so far.
Accepted: ε, 0, 11, 1001, 0110, 1111. Rejected: 1, 10, 111, 1011, 0001.

### DFA B — Ends with 01
L = { w ∈ {0,1}* | w ends with 01 }

| δ | 0 | 1 |
|---|---|---|
| → q0 | q1 | q0 |
| q1 | q1 | q2 |
| * q2 | q1 | q0 |

q0 = no useful suffix, q1 = ends in 0, q2 = ends in 01. Minimal: the three suffix classes must be distinguished (e.g. ε, "0", "01" are pairwise distinguishable by the suffixes "1" and ε).
Accepted: 01, 001, 101, 1101, 0101. Rejected: ε, 0, 1, 10, 011, 0110.

### DFA C — Even number of 0s and odd number of 1s

| δ | 0 | 1 |
|---|---|---|
| → q0 (even 0, even 1) | q2 | q1 |
| * q1 (even 0, odd 1) | q3 | q0 |
| q2 (odd 0, even 1) | q0 | q3 |
| q3 (odd 0, odd 1) | q1 | q2 |

Product of two parity machines. Accepted: 1, 001, 100, 111, 0011100. Rejected: ε, 0, 11, 01, 0101.

### DFA D — Contains 101

| δ | 0 | 1 |
|---|---|---|
| → q0 (no progress) | q0 | q1 |
| q1 (seen "1") | q2 | q1 |
| q2 (seen "10") | q0 | q3 |
| * q3 (found 101) | q3 | q3 |

Accepted: 101, 0101, 1101, 10100, 111011. Rejected: ε, 1, 10, 100, 1001, 110011.

> **Figures to include:** *Figures 3–6* — screenshots of the generated diagram for DFA A, B, C and D from the Simulator page (see §16).

## 12. Algorithms and Pseudocode

### 12.1 Validate a DFA
```
VALIDATE-DFA(M):
  errors ← []
  if Q empty or has duplicates or bad names: add error
  if Σ empty or has duplicates or symbol length ≠ 1: add error
  if q0 ∉ Q: add error
  for each f in F: if f ∉ Q: add error
  for each (q, a, p) given in δ:
      if q ∉ Q or a ∉ Σ or p ∉ Q: add error
  for each q in Q:
      for each a in Σ:
          if δ(q, a) undefined: add "Missing transition δ(q, a)"
  if errors not empty: raise errors
  return M
```
Time: O(|Q|·|Σ|).

### 12.2 Simulate a DFA with trace
```
SIMULATE-DFA(M, w):
  VALIDATE-DFA(M)
  for i ← 1 to |w|: if w[i] ∉ Σ: raise "invalid symbol at position i"
  current ← q0 ; path ← [q0] ; steps ← []
  for i ← 1 to |w|:
      next ← δ(current, w[i])                      ▷ one table lookup
      append (i, current, w[i], next) to steps
      current ← next ; append current to path
  accepted ← (current ∈ F)
  return steps, path, current, accepted
```

### 12.3 Complete a partial DFA with a dead state (optional)
```
COMPLETE-WITH-SINK(M):
  for each q in Q, a in Σ with δ(q, a) undefined: δ(q, a) ← d
  if d was used: Q ← Q ∪ {d}; for each a in Σ: δ(d, a) ← d       ▷ d ∉ F
```
The language is unchanged because no string can leave d or be accepted in d.

### 12.4 Complexity
With δ stored as a nested dictionary, each lookup is O(1) on average.
- Simulation: n lookups → **O(n)** time for an input of length n.
- Without a trace (`run_dfa`): **O(1)** extra space (only the current state).
- With a trace (`simulate_dfa`): **O(n)** space for the n step records (each step also stores processed/remaining substrings, which makes the stored trace O(n²) characters in the worst case; this is acceptable because input is capped at 1000 symbols — a production version would store only indices).
- Validation: O(|Q|·|Σ|) time; storing δ needs O(|Q|·|Σ|) space.

## 13. Implementation Details

- **Data representation.** A DFA is a JSON-compatible dictionary, so the same structure is used in Python, in HTTP requests and in the browser.
- **Determinism by construction.** A dictionary key can map to only one value, so `transitions[q][a]` cannot have two destinations.
- **Clear errors.** Validation collects every problem before reporting, e.g. "Missing transition δ(q1, 1)." and "Start state 'q7' is not in the set of states."
- **Safety.** Limits on states (50), symbols (20), input length (1000) and request size (100 KB); malformed JSON returns HTTP 400; invalid DFAs or inputs return 422; unknown DFA 404; wrong method 405. Debug mode is off unless `FLASK_DEBUG=1` is set.
- **Diagram generation.** `diagram.js` builds DOT text from the actual table every time (parallel edges merged into labels like "0, 1"), then Graphviz lays it out. Highlights: current state amber, active edge red, previously used edges indigo, final state green (accepted) or red (rejected).
- **Step model.** Position *k* = number of symbols processed (0…n). At k ≥ 1 the panel shows δ(current, symbol) = next for step k; the tape shows processed, just-read and remaining symbols.
- **Accessibility.** Labels on all inputs, keyboard shortcuts (← → Space R), visible focus outlines, ARIA live regions for the verdict, responsive layout down to phone width.
- **Offline.** The Graphviz library is stored in `static/vendor`, so the demo does not depend on Wi-Fi.

## 14. Screenshots to Capture

*Do not use placeholder images. Run the application and capture each item below (Cmd + Shift + 4 on macOS), then insert it here with its figure number.*

| Fig. | What to capture | How |
|---|---|---|
| 7 | Home dashboard | open http://127.0.0.1:5050 |
| 8 | Simulator with DFA A, input `1011`, at step 2 | choose DFA A, type 1011, Start, Next ×2 |
| 9 | Same run finished, REJECTED banner and full trace | press Play and wait |
| 10 | Empty string accepted on DFA A | clear input, Start, then Next is disabled — verdict shown |
| 11 | Invalid input error | type `10a1`, Start |
| 12 | DFA D accepting `0101` with path highlighted | choose DFA D |
| 13 | Builder validation errors for missing transitions | builder, states `a, b`, alphabet `x, y`, fill one cell, Validate |
| 14 | Builder after dead-state completion and simulation | tick the dead-state box, Validate, run `xy` |
| 15 | Theory page | open /theory |
| 16 | Terminal showing `python -m pytest` result | run in Terminal |

## 15. Test Cases and Expected Results

### 15.1 Automated tests
The suite in `tests/` contains 86 tests in four files:

| File | What it checks |
|---|---|
| `test_dfa_engine.py` | trace for 1011, ε, single symbols, self-loops, repeated symbols, 1000-symbol input, invalid symbols, table/formal/DOT output |
| `test_predefined_dfas.py` | each predefined DFA vs. its language on **all** 2047 binary strings of length ≤ 10; listed examples; state meanings |
| `test_validation.py` | missing transitions, invalid destination, invalid start/accepting state, duplicates, bad symbols, malformed and wrong-type definitions, sink completion |
| `test_api.py` | every page loads, each API route, status codes 400/404/405/413/422 |

Command: `python -m pytest -v`. During development the suite was run and all 86 tests passed (Python 3.13, Flask 3.0.3, pytest 8.3.3). **Re-run it on your own machine and paste that output as Figure 16.**

### 15.2 Representative test cases

| ID | DFA | Input | Expected final state | Expected result |
|---|---|---|---|---|
| T1 | A | 1011 | q1 (path q0,q1,q1,q0,q1) | REJECTED |
| T2 | A | ε | q0 | ACCEPTED |
| T3 | A | 0 | q0 | ACCEPTED |
| T4 | A | 1 | q1 | REJECTED |
| T5 | A | 0000 | q0 (self-loop ×4) | ACCEPTED |
| T6 | A | (10)×500, 1000 symbols | q0 | ACCEPTED |
| T7 | B | 1101 | q2 | ACCEPTED |
| T8 | B | 011 | q0 | REJECTED |
| T9 | C | 0011100 | q1 | ACCEPTED |
| T10 | C | 0101 | q0 | REJECTED |
| T11 | D | 0101 | q3 | ACCEPTED |
| T12 | D | 110011 | q1 | REJECTED |
| T13 | A | 1021 | – | Invalid input: '2' at position 3 |
| T14 | custom, δ(q1,1) missing | – | – | "Missing transition δ(q1, 1)." |
| T15 | custom, δ(q0,1) = q9 | – | – | invalid destination error |
| T16 | custom, start = q7 | – | – | invalid start state error |
| T17 | `{}` or non-JSON body | – | – | HTTP 400 / validation error |
| T18 | custom partial + dead-state option | b (on "a b*" DFA) | q_dead | REJECTED |

### 15.3 Manual front-end tests
See `docs/manual_testing_checklist.md` (step controls, reset, highlighting, keyboard, mobile layout, error display).

## 16. Results and Discussion

The simulator correctly reproduces the expected trace for all test cases above. The exhaustive tests show that each predefined DFA agrees with the mathematical definition of its language on every one of the 2047 binary strings of length up to 10. Because DFAs have no memory beyond their states, this kind of bounded exhaustive check gives strong evidence of correctness; for these small machines, the state meanings in §11 also give an informal inductive proof.

The visual highlighting makes the connection between the three views of a DFA — tuple, table and diagram — explicit: as the user steps, the active row and cell in the table, the active edge in the diagram and the active symbol on the tape all change together. Validation messages name the exact missing pair δ(q, a), which helps students debug their own designs.

*Add your own observations here after the demo, e.g. feedback from classmates.*

## 17. Limitations

- Only deterministic automata; NFAs and ε-transitions are not supported.
- Alphabet symbols are single characters.
- The trace stores processed/remaining substrings, so trace memory grows quadratically with input length (bounded by the 1000-symbol limit).
- Diagrams with many states (> ~15) become crowded.
- Custom DFAs are not stored on the server; users save them via the JSON box.
- No minimisation or equivalence checking.

## 18. Future Enhancements

- NFA and ε-NFA simulation with the subset construction to DFA.
- DFA minimisation (table-filling / Hopcroft's algorithm) with step display.
- Regular expression ↔ automaton conversion.
- Operations on DFAs: union, intersection, complement (product construction).
- Draggable diagram editor (click to add states and edges).
- Export diagrams as PNG/SVG and traces as PDF.
- Extension to pushdown automata and Turing machines.

## 19. Conclusion

The Interactive DFA Simulator implements the formal definition of a Deterministic Finite Automaton faithfully and makes its behaviour visible. The separation of a pure Python engine, a thin Flask API and a browser interface keeps the code simple, testable and easy to explain. Strict validation enforces the total, deterministic transition function, and the automated tests give confidence that the predefined machines are correct. The project met its objectives and gives a solid base for extending to NFAs, minimisation and more powerful automata.

## 20. References

1. J. E. Hopcroft, R. Motwani, J. D. Ullman, *Introduction to Automata Theory, Languages, and Computation*, 3rd ed., Pearson, 2006.
2. M. Sipser, *Introduction to the Theory of Computation*, 3rd ed., Cengage Learning, 2012.
3. P. Linz, *An Introduction to Formal Languages and Automata*, 6th ed., Jones & Bartlett, 2016.
4. K. L. P. Mishra, N. Chandrasekaran, *Theory of Computer Science: Automata, Languages and Computation*, 3rd ed., PHI, 2006.
5. Flask documentation, https://flask.palletsprojects.com/
6. Graphviz DOT language, https://graphviz.org/doc/info/lang.html
7. viz-js (Graphviz for the browser), https://github.com/mdaines/viz-js
8. pytest documentation, https://docs.pytest.org/
