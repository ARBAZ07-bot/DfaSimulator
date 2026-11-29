"""
predefined_dfas.py
------------------
Four ready-made textbook DFAs over the alphabet {0, 1}.

Every DFA here is checked automatically by tests/test_predefined_dfas.py:
the test runs all binary strings up to length 10 through the DFA and
compares the answer with a plain Python rule (for example
"s.endswith('01')"). So the tables below are proven to match their
descriptions, not just believed to.
"""

import copy

from dfa_engine import validate_dfa

PREDEFINED_DFAS = {
    # ------------------------------------------------------------------ A
    "even_ones": {
        "id": "even_ones",
        "name": "Even number of 1s",
        "short": "Accepts binary strings with an even number of 1s.",
        "language": "L = { w ∈ {0,1}* | w contains an even number of 1s }",
        "states": ["q0", "q1"],
        "alphabet": ["0", "1"],
        "transitions": {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q1", "1": "q0"},
        },
        "start_state": "q0",
        "accept_states": ["q0"],
        "state_meanings": {
            "q0": "Even number of 1s read so far (zero counts as even).",
            "q1": "Odd number of 1s read so far.",
        },
        "explanation": (
            "The machine only needs to remember one bit of information: is the "
            "count of 1s even or odd? Reading a 0 changes nothing, so both states "
            "loop on 0. Reading a 1 flips the parity, so 1 moves between q0 and q1. "
            "The empty string has zero 1s, which is even, so ε is accepted."
        ),
        "accepted_examples": ["", "0", "11", "1001", "0110", "1111"],
        "rejected_examples": ["1", "10", "111", "1011", "0001"],
    },
    # ------------------------------------------------------------------ B
    "ends_with_01": {
        "id": "ends_with_01",
        "name": "Ends with 01",
        "short": "Accepts binary strings whose last two symbols are 01.",
        "language": "L = { w ∈ {0,1}* | w ends with 01 }",
        "states": ["q0", "q1", "q2"],
        "alphabet": ["0", "1"],
        "transitions": {
            "q0": {"0": "q1", "1": "q0"},
            "q1": {"0": "q1", "1": "q2"},
            "q2": {"0": "q1", "1": "q0"},
        },
        "start_state": "q0",
        "accept_states": ["q2"],
        "state_meanings": {
            "q0": "No useful suffix: the string is empty or ends in 1 (but not 01).",
            "q1": "The string ends in 0 (the first half of 01 has been seen).",
            "q2": "The string ends in 01 (accepting).",
        },
        "explanation": (
            "We only care about the end of the string, so each state remembers "
            "how much of the pattern 01 the current suffix matches. A 0 always "
            "means 'we might be starting 01', so every state goes to q1 on 0. "
            "From q1 a 1 completes 01 (q2). From q2 another 1 breaks the pattern "
            "(the string now ends in 11), so we fall back to q0. Three states are "
            "the minimum: the suffixes 'ends in 0', 'ends in 01' and 'other' "
            "must all be told apart."
        ),
        "accepted_examples": ["01", "001", "101", "1101", "0101"],
        "rejected_examples": ["", "0", "1", "10", "011", "0110"],
    },
    # ------------------------------------------------------------------ C
    "even0_odd1": {
        "id": "even0_odd1",
        "name": "Even 0s and odd 1s",
        "short": "Accepts binary strings with an even number of 0s AND an odd number of 1s.",
        "language": "L = { w ∈ {0,1}* | #0(w) is even and #1(w) is odd }",
        "states": ["q0", "q1", "q2", "q3"],
        "alphabet": ["0", "1"],
        "transitions": {
            "q0": {"0": "q2", "1": "q1"},
            "q1": {"0": "q3", "1": "q0"},
            "q2": {"0": "q0", "1": "q3"},
            "q3": {"0": "q1", "1": "q2"},
        },
        "start_state": "q0",
        "accept_states": ["q1"],
        "state_meanings": {
            "q0": "Even 0s, even 1s.",
            "q1": "Even 0s, odd 1s (accepting).",
            "q2": "Odd 0s, even 1s.",
            "q3": "Odd 0s, odd 1s.",
        },
        "explanation": (
            "Two independent parities give 2 × 2 = 4 combinations, one state each. "
            "Reading 0 flips only the 0-parity (q0↔q2, q1↔q3); reading 1 flips only "
            "the 1-parity (q0↔q1, q2↔q3). Only the combination 'even 0s, odd 1s' "
            "(q1) is accepting. This is the product construction of two small DFAs."
        ),
        "accepted_examples": ["1", "001", "100", "111", "0011100"],
        "rejected_examples": ["", "0", "11", "01", "0101"],
    },
    # ------------------------------------------------------------------ D
    "contains_101": {
        "id": "contains_101",
        "name": "Contains 101",
        "short": "Accepts binary strings that contain 101 as a substring.",
        "language": "L = { w ∈ {0,1}* | 101 is a substring of w }",
        "states": ["q0", "q1", "q2", "q3"],
        "alphabet": ["0", "1"],
        "transitions": {
            "q0": {"0": "q0", "1": "q1"},
            "q1": {"0": "q2", "1": "q1"},
            "q2": {"0": "q0", "1": "q3"},
            "q3": {"0": "q3", "1": "q3"},
        },
        "start_state": "q0",
        "accept_states": ["q3"],
        "state_meanings": {
            "q0": "No progress towards 101.",
            "q1": "Matched '1' (the first symbol of 101).",
            "q2": "Matched '10'.",
            "q3": "Found 101 somewhere - stays accepting forever (trap state).",
        },
        "explanation": (
            "Each state records the longest prefix of 101 that the input currently "
            "ends with. In q1, another 1 keeps us in q1 because the newest 1 could "
            "still start 101. In q2 ('10'), a 0 gives '100', which matches nothing, "
            "so we go back to q0. Once 101 is found the answer can never change, so "
            "q3 loops on both symbols."
        ),
        "accepted_examples": ["101", "0101", "1101", "10100", "111011"],
        "rejected_examples": ["", "1", "10", "100", "1001", "110011"],
    },
}


def list_predefined_dfas():
    """Short summaries for the cards on the home and simulator pages."""
    return [
        {"id": d["id"], "name": d["name"], "short": d["short"], "states": len(d["states"])}
        for d in PREDEFINED_DFAS.values()
    ]


def get_predefined_dfa(dfa_id):
    """Return a deep copy (so callers can't change the originals) or None."""
    dfa = PREDEFINED_DFAS.get(dfa_id)
    if dfa is None:
        return None
    validate_dfa(dfa)          # safety net: never serve a broken DFA
    return copy.deepcopy(dfa)
