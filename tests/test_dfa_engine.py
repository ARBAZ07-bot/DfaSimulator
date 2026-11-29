"""Tests for the simulation logic in dfa_engine.py."""
import pytest

from dfa_engine import (
    DFAValidationError,
    get_formal_definition,
    get_transition_table,
    run_dfa,
    simulate_dfa,
    to_dot,
)

EVEN_ONES = {
    "states": ["q0", "q1"],
    "alphabet": ["0", "1"],
    "transitions": {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q1", "1": "q0"}},
    "start_state": "q0",
    "accept_states": ["q0"],
}


def test_example_trace_from_project_brief():
    """Input 1011 on the 'even 1s' DFA: q0 -1-> q1 -0-> q1 -1-> q0 -1-> q1, REJECTED."""
    result = simulate_dfa(EVEN_ONES, "1011")
    assert result["path"] == ["q0", "q1", "q1", "q0", "q1"]
    assert [(s["current_state"], s["symbol"], s["next_state"]) for s in result["steps"]] == [
        ("q0", "1", "q1"),
        ("q1", "0", "q1"),
        ("q1", "1", "q0"),
        ("q0", "1", "q1"),
    ]
    assert [s["step"] for s in result["steps"]] == [1, 2, 3, 4]
    assert result["final_state"] == "q1"
    assert result["accepted"] is False
    assert result["result"] == "REJECTED"


def test_empty_string_accepted_when_start_is_accepting():
    result = simulate_dfa(EVEN_ONES, "")
    assert result["is_empty"] is True
    assert result["steps"] == []
    assert result["path"] == ["q0"]
    assert result["final_state"] == "q0"
    assert result["result"] == "ACCEPTED"


def test_empty_string_rejected_when_start_not_accepting():
    dfa = dict(EVEN_ONES, accept_states=["q1"])
    assert simulate_dfa(dfa, "")["result"] == "REJECTED"


def test_single_symbol_inputs():
    assert simulate_dfa(EVEN_ONES, "0")["accepted"] is True
    assert simulate_dfa(EVEN_ONES, "1")["accepted"] is False


def test_accepted_and_rejected_strings():
    assert simulate_dfa(EVEN_ONES, "1001")["result"] == "ACCEPTED"
    assert simulate_dfa(EVEN_ONES, "111")["result"] == "REJECTED"


def test_self_loop_and_repeated_symbols():
    result = simulate_dfa(EVEN_ONES, "0000")
    assert result["path"] == ["q0"] * 5          # q0 loops on 0 four times
    assert result["accepted"] is True
    assert simulate_dfa(EVEN_ONES, "1111")["accepted"] is True


def test_long_input():
    s = "10" * 500                                   # 1000 symbols, 500 ones
    result = simulate_dfa(EVEN_ONES, s)
    assert len(result["steps"]) == 1000
    assert result["accepted"] is True


def test_processed_and_remaining_parts():
    steps = simulate_dfa(EVEN_ONES, "101")["steps"]
    assert [(s["processed"], s["remaining"]) for s in steps] == [
        ("1", "01"), ("10", "1"), ("101", ""),
    ]


def test_invalid_symbol_is_reported_not_simulated():
    with pytest.raises(DFAValidationError) as info:
        simulate_dfa(EVEN_ONES, "1021")
    assert "'2' at position 3" in str(info.value)


def test_whitespace_is_invalid_input():
    with pytest.raises(DFAValidationError):
        simulate_dfa(EVEN_ONES, "1 0")


def test_input_too_long():
    with pytest.raises(DFAValidationError):
        simulate_dfa(EVEN_ONES, "0" * 1001)


def test_run_dfa_matches_simulate_dfa():
    for s in ["", "0", "1", "1011", "110", "0110"]:
        assert run_dfa(EVEN_ONES, s) == simulate_dfa(EVEN_ONES, s)["accepted"]


def test_transition_table_and_formal_definition():
    table = get_transition_table(EVEN_ONES)
    assert table["alphabet"] == ["0", "1"]
    assert table["rows"][0] == {"state": "q0", "is_start": True, "is_accept": True, "next": ["q0", "q1"]}
    formal = get_formal_definition(EVEN_ONES)
    assert formal["Q"] == "{q0, q1}"
    assert formal["Sigma"] == "{0, 1}"
    assert formal["q0"] == "q0"
    assert formal["F"] == "{q0}"
    assert "δ(q1, 1) = q0" in formal["delta"]


def test_empty_accept_set_shown_as_empty_set():
    assert get_formal_definition(dict(EVEN_ONES, accept_states=[]))["F"] == "∅"


def test_dot_is_built_from_the_table():
    dot = to_dot(EVEN_ONES)
    assert '"q0" [shape=doublecircle]' in dot
    assert '"q1" [shape=circle]' in dot
    assert '__start -> "q0"' in dot
    assert '"q0" -> "q0" [label="0"]' in dot           # self-loop
    assert '"q1" -> "q0" [label="1"]' in dot


def test_parallel_edges_are_merged():
    dfa = {
        "states": ["a"], "alphabet": ["x", "y"],
        "transitions": {"a": {"x": "a", "y": "a"}},
        "start_state": "a", "accept_states": [],
    }
    assert '"a" -> "a" [label="x, y"]' in to_dot(dfa)
