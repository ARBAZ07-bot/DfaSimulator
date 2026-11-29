# Manual Front-End Testing Checklist

Run with `python app.py`, open http://127.0.0.1:5050. Tick each item; note browser and date.

Browser: __________  Date: __________  Tester: __________

## Navigation & layout
- [ ] Home, Simulator, Builder, Theory links work; current page is highlighted in the nav
- [ ] Home buttons: Start Simulation, Explore Predefined DFAs (scrolls), Build Your Own DFA, Learn DFA Theory
- [ ] Clicking a DFA card on Home opens the simulator with that DFA selected
- [ ] Narrow the window to phone width (~390 px): no sideways scrolling, panels stack
- [ ] Tab key moves through all controls with a visible focus outline

## Predefined DFAs
- [ ] Each of DFA A–D shows: name, language, explanation, state meanings, examples, table, formal definition, diagram
- [ ] Diagram: arrow into start state, double circles on accepting states, self-loops drawn, labels like "0, 1" merged
- [ ] Clicking an example chip runs that string

## Simulation (DFA A, input 1011)
- [ ] Start → step 0 / 4, start state amber, "Processing… 4 symbols left"
- [ ] Next → step 1: q0 --1--> q1, red edge q0→q1, tape cell 1 red, table cell δ(q0,1) red, trace line 1 highlighted
- [ ] Next ×3 → step 4 / 4, final state q1 red, **REJECTED**, "Final state q1 ∉ F"
- [ ] Previous goes back one step and updates everything
- [ ] Reset returns to step 0
- [ ] Play animates to the end; Pause stops it; speed menu changes speed
- [ ] Next is disabled at the last step; Prev disabled at step 0
- [ ] Keyboard (click page background first): → next, ← previous, Space play/pause, R reset
- [ ] Editing the input string clears the old run

## Edge cases
- [ ] Empty input on DFA A → ACCEPTED with ε note; on DFA D → REJECTED
- [ ] `10a1` → red error "Invalid input: 'a' at position 3", bad symbol marked red on tape, no verdict
- [ ] Input with a space → reported as invalid
- [ ] Long input (paste 200 symbols) → runs; Play reaches the end
- [ ] Repeated symbols `0000` on DFA A → stays in q0 via self-loop → ACCEPTED

## Builder
- [ ] Empty states/alphabet → error asks for them
- [ ] States `a, b`, alphabet `x, y` → table created with 4 selects, missing cells outlined red
- [ ] Validate with only δ(a,x) filled → lists 3 missing transitions
- [ ] Duplicate state `a, a` → "Duplicate state names" error
- [ ] Alphabet `ab` → "must be a single non-space character" error
- [ ] Dead-state checkbox → valid DFA, `q_dead` added to the form and diagram
- [ ] Load example → builds even-1s DFA; Validate → simulator panel appears and works
- [ ] Show current as JSON → JSON appears; Clear; Load from JSON → form restored
- [ ] Invalid JSON text → clear error message

## Server down
- [ ] Stop the server (Ctrl + C), press Start → "Cannot reach the server" message (no blank page)
