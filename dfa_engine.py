"""
dfa_engine.py
-------------
The mathematical heart of the project.

A DFA is the 5-tuple  M = (Q, Sigma, delta, q0, F).
In this module a DFA is a plain Python dictionary (easy to send as JSON):

    {
        "name":        "Even number of 1s",          # optional, for display
        "states":      ["q0", "q1"],                  # Q
        "alphabet":    ["0", "1"],                    # Sigma
        "transitions": {"q0": {"0": "q0", "1": "q1"}, # delta
                        "q1": {"0": "q1", "1": "q0"}},
        "start_state": "q0",                          # q0
        "accept_states": ["q0"]                       # F
    }

The transition function delta: Q x Sigma -> Q is a nested dictionary,
so looking up delta(state, symbol) is  transitions[state][symbol]  and
takes constant time on average.

All functions here are pure (no Flask, no HTML) so they can be unit
tested on their own. The Flask app (app.py) only calls these functions.
"""

import re

# Limits keep the server safe from huge or malicious requests.
MAX_STATES = 50
MAX_ALPHABET = 20
MAX_INPUT_LENGTH = 1000
MAX_NAME_LENGTH = 20

# State names: letters, digits and underscore, must start with a letter or digit.
STATE_NAME_PATTERN = re.compile(r"^[A-Za-z0-9][A-Za-z0-9_]*$")


class DFAValidationError(ValueError):
    """Raised when a DFA definition or an input string is not valid.

    `errors` holds a list of human-readable messages so the user can
    see every problem at once instead of fixing them one by one.
    """

    def __init__(self, errors):
        if isinstance(errors, str):
            errors = [errors]
        self.errors = list(errors)
        super().__init__("; ".join(self.errors))


# ---------------------------------------------------------------------------
# 1. Validation of a DFA definition
# ---------------------------------------------------------------------------

def _is_list_of_strings(value):
    return isinstance(value, list) and all(isinstance(item, str) for item in value)


def validate_dfa(dfa):
    """Check that `dfa` is a complete, well-formed DFA.

    Returns a cleaned copy of the DFA (whitespace stripped) if valid.
    Raises DFAValidationError listing every problem found otherwise.
    """
    if not isinstance(dfa, dict):
        raise DFAValidationError("DFA definition must be a JSON object.")

    errors = []
    states = dfa.get("states")
    alphabet = dfa.get("alphabet")
    transitions = dfa.get("transitions")
    start_state = dfa.get("start_state")
    accept_states = dfa.get("accept_states")

    # ---- Q : the set of states ------------------------------------------
    if not _is_list_of_strings(states) or len(states) == 0:
        errors.append("States (Q) must be a non-empty list of names.")
        states = []
    else:
        states = [s.strip() for s in states]
        if len(states) > MAX_STATES:
            errors.append(f"At most {MAX_STATES} states are allowed.")
        for s in states:
            if not s:
                errors.append("State names cannot be empty.")
            elif len(s) > MAX_NAME_LENGTH:
                errors.append(f"State name '{s[:MAX_NAME_LENGTH]}...' is too long.")
            elif not STATE_NAME_PATTERN.match(s):
                errors.append(
                    f"State name '{s}' is invalid. Use letters, digits or '_' only."
                )
        duplicates = sorted({s for s in states if states.count(s) > 1})
        if duplicates:
            errors.append("Duplicate state names: " + ", ".join(duplicates) + ".")

    # ---- Sigma : the input alphabet ---------------------------------------
    if not _is_list_of_strings(alphabet) or len(alphabet) == 0:
        errors.append("Alphabet (Σ) must be a non-empty list of symbols.")
        alphabet = []
    else:
        alphabet = [a.strip() for a in alphabet]
        if len(alphabet) > MAX_ALPHABET:
            errors.append(f"At most {MAX_ALPHABET} alphabet symbols are allowed.")
        for a in alphabet:
            # Each symbol is exactly one visible character. This keeps the
            # meaning of an input string like "0110" unambiguous.
            if len(a) != 1 or a.isspace():
                errors.append(
                    f"Alphabet symbol '{a}' is invalid. Each symbol must be a "
                    "single non-space character."
                )
        duplicates = sorted({a for a in alphabet if alphabet.count(a) > 1})
        if duplicates:
            errors.append("Duplicate alphabet symbols: " + ", ".join(duplicates) + ".")

    state_set = set(states)
    alphabet_set = set(alphabet)

    # ---- q0 : the start state -----------------------------------------------
    if not isinstance(start_state, str) or not start_state.strip():
        errors.append("A start state (q0) must be chosen.")
        start_state = None
    else:
        start_state = start_state.strip()
        if start_state not in state_set:
            errors.append(f"Start state '{start_state}' is not in the set of states.")

    # ---- F : the accepting states (may be empty) ----------------------------
    if accept_states is None:
        accept_states = []
    if not _is_list_of_strings(accept_states):
        errors.append("Accepting states (F) must be a list of state names.")
        accept_states = []
    else:
        accept_states = [s.strip() for s in accept_states]
        for s in accept_states:
            if s not in state_set:
                errors.append(f"Accepting state '{s}' is not in the set of states.")
        # Remove repeats but keep order (F is a set).
        accept_states = list(dict.fromkeys(accept_states))

    # ---- delta : the transition function -----------------------------------
    clean_transitions = {}
    if not isinstance(transitions, dict):
        errors.append("Transitions (δ) must be an object: {state: {symbol: next_state}}.")
    else:
        for from_state, row in transitions.items():
            if not isinstance(from_state, str) or from_state.strip() not in state_set:
                errors.append(f"Transition given for unknown state '{from_state}'.")
                continue
            if not isinstance(row, dict):
                errors.append(f"Transitions for state '{from_state}' must be an object.")
                continue
            clean_row = clean_transitions.setdefault(from_state.strip(), {})
            for symbol, to_state in row.items():
                if not isinstance(symbol, str) or symbol.strip() not in alphabet_set:
                    errors.append(
                        f"Transition δ({from_state}, {symbol}) uses symbol "
                        f"'{symbol}' which is not in the alphabet."
                    )
                    continue
                if not isinstance(to_state, str) or not to_state.strip():
                    # An empty cell in the builder counts as missing.
                    continue
                if to_state.strip() not in state_set:
                    errors.append(
                        f"Transition δ({from_state}, {symbol}) goes to "
                        f"'{to_state}', which is not a defined state."
                    )
                    continue
                clean_row[symbol.strip()] = to_state.strip()

        # Totality: every (state, symbol) pair needs exactly one next state.
        # Note: a JSON object cannot hold the same key twice, so "more than
        # one transition" is impossible in this format - determinism is
        # guaranteed by the data structure itself.
        if state_set and alphabet_set:
            for s in states:
                for a in alphabet:
                    if a not in clean_transitions.get(s, {}):
                        errors.append(f"Missing transition δ({s}, {a}).")

    if errors:
        raise DFAValidationError(errors)

    return {
        "name": str(dfa.get("name") or "Custom DFA")[:80],
        "states": states,
        "alphabet": alphabet,
        "transitions": {s: {a: clean_transitions[s][a] for a in alphabet} for s in states},
        "start_state": start_state,
        "accept_states": accept_states,
    }


# ---------------------------------------------------------------------------
# 2. Validation of an input string
# ---------------------------------------------------------------------------

def validate_input_string(input_string, alphabet):
    """Make sure every character of the input belongs to the alphabet.

    The empty string ε is valid. Raises DFAValidationError otherwise.
    """
    if not isinstance(input_string, str):
        raise DFAValidationError("Input must be a text string.")
    if len(input_string) > MAX_INPUT_LENGTH:
        raise DFAValidationError(
            f"Input is too long ({len(input_string)} symbols). "
            f"The limit is {MAX_INPUT_LENGTH}."
        )
    alphabet_set = set(alphabet)
    bad = []
    for position, symbol in enumerate(input_string, start=1):
        if symbol not in alphabet_set:
            shown = "space" if symbol.isspace() else symbol
            bad.append(f"'{shown}' at position {position}")
    if bad:
        raise DFAValidationError(
            "Invalid input: " + ", ".join(bad[:10])
            + (" ..." if len(bad) > 10 else "")
            + ". Allowed symbols are {" + ", ".join(alphabet) + "}."
        )
    return input_string


# ---------------------------------------------------------------------------
# 3. Simulation
# ---------------------------------------------------------------------------

def run_dfa(dfa, input_string):
    """Fast check without a trace. Uses O(1) extra memory.

    Assumes `dfa` and `input_string` are already validated.
    """
    current = dfa["start_state"]
    for symbol in input_string:
        current = dfa["transitions"][current][symbol]   # one lookup per symbol
    return current in dfa["accept_states"]


def simulate_dfa(dfa, input_string):
    """Validate, then run the DFA one symbol at a time and record a trace.

    Returns a JSON-friendly dictionary:
        {
          "input": "1011",
          "is_empty": False,
          "steps": [ {step, current_state, symbol, next_state, processed, remaining}, ...],
          "path":  ["q0", "q1", ...],         # visited states, length n+1
          "final_state": "q1",
          "accepted": False,
          "result": "REJECTED"
        }
    """
    dfa = validate_dfa(dfa)
    validate_input_string(input_string, dfa["alphabet"])

    transitions = dfa["transitions"]
    current = dfa["start_state"]          # step 0: start in q0
    path = [current]
    steps = []

    for index, symbol in enumerate(input_string):
        next_state = transitions[current][symbol]      # δ(current, symbol)
        steps.append({
            "step": index + 1,
            "current_state": current,
            "symbol": symbol,
            "next_state": next_state,
            "processed": input_string[: index + 1],
            "remaining": input_string[index + 1:],
        })
        current = next_state
        path.append(current)

    accepted = current in dfa["accept_states"]
    return {
        "input": input_string,
        "is_empty": input_string == "",
        "start_state": dfa["start_state"],
        "steps": steps,
        "path": path,
        "final_state": current,
        "accepted": accepted,
        "result": "ACCEPTED" if accepted else "REJECTED",
    }


# ---------------------------------------------------------------------------
# 4. Presentation helpers (used by the UI)
# ---------------------------------------------------------------------------

def get_transition_table(dfa):
    """Return the transition table as rows, ready to draw as an HTML table."""
    dfa = validate_dfa(dfa)
    rows = []
    for state in dfa["states"]:
        rows.append({
            "state": state,
            "is_start": state == dfa["start_state"],
            "is_accept": state in dfa["accept_states"],
            "next": [dfa["transitions"][state][a] for a in dfa["alphabet"]],
        })
    return {"alphabet": dfa["alphabet"], "rows": rows}


def _set_text(items):
    return "{" + ", ".join(items) + "}" if items else "∅"


def get_formal_definition(dfa):
    """Return M = (Q, Σ, δ, q0, F) written out as text."""
    dfa = validate_dfa(dfa)
    delta = [
        f"δ({s}, {a}) = {dfa['transitions'][s][a]}"
        for s in dfa["states"] for a in dfa["alphabet"]
    ]
    return {
        "tuple": "M = (Q, Σ, δ, q0, F)",
        "Q": _set_text(dfa["states"]),
        "Sigma": _set_text(dfa["alphabet"]),
        "q0": dfa["start_state"],
        "F": _set_text(dfa["accept_states"]),
        "delta": delta,
        "delta_signature": "δ : Q × Σ → Q",
    }


def to_dot(dfa, highlight_state=None, highlight_edge=None):
    """Build Graphviz DOT text from the real transition table.

    Edges between the same pair of states are merged into one arrow with
    a combined label like "0, 1" (the usual textbook drawing).
    The browser has its own copy of this logic in diagram.js so it can
    re-draw highlights instantly; this Python version is used by tests
    and the /api/dot endpoint.
    """
    dfa = validate_dfa(dfa)
    lines = [
        "digraph DFA {",
        "  rankdir=LR;",
        '  node [shape=circle, fontname="Helvetica"];',
        '  __start [shape=point, width=0.01, label=""];',
    ]
    for s in dfa["states"]:
        shape = "doublecircle" if s in dfa["accept_states"] else "circle"
        extra = ', style=filled, fillcolor="#fde68a"' if s == highlight_state else ""
        lines.append(f'  "{s}" [shape={shape}{extra}];')
    lines.append(f'  __start -> "{dfa["start_state"]}";')

    merged = {}
    for s in dfa["states"]:
        for a in dfa["alphabet"]:
            merged.setdefault((s, dfa["transitions"][s][a]), []).append(a)
    for (src, dst), symbols in merged.items():
        label = ", ".join(symbols).replace("\\", "\\\\").replace('"', '\\"')
        extra = ""
        if highlight_edge and highlight_edge[0] == src and highlight_edge[1] == dst:
            extra = ', color="#dc2626", penwidth=2.5'
        lines.append(f'  "{src}" -> "{dst}" [label="{label}"{extra}];')
    lines.append("}")
    return "\n".join(lines)


def complete_with_sink(dfa, sink_name="q_dead"):
    """Optional helper: turn a partial DFA into a total one.

    Every missing δ(state, symbol) is sent to a new non-accepting 'dead'
    state that loops to itself on every symbol. The language does not
    change, because a string that falls into the dead state can never be
    accepted. The builder only uses this when the user ticks the box.
    """
    if not isinstance(dfa, dict):
        raise DFAValidationError("DFA definition must be a JSON object.")
    states = list(dfa.get("states") or [])
    alphabet = list(dfa.get("alphabet") or [])
    transitions = {
        s: dict(row) for s, row in (dfa.get("transitions") or {}).items()
        if isinstance(row, dict)
    }
    while sink_name in states:
        sink_name += "_"
    needs_sink = False
    for s in states:
        row = transitions.setdefault(s, {})
        for a in alphabet:
            if not isinstance(row.get(a), str) or not row.get(a, "").strip():
                row[a] = sink_name
                needs_sink = True
    if needs_sink:
        states.append(sink_name)
        transitions[sink_name] = {a: sink_name for a in alphabet}
    result = dict(dfa)
    result.update(states=states, transitions=transitions)
    return result, (sink_name if needs_sink else None)
