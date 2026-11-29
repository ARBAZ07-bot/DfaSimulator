"""Tests for DFA definition validation and the sink-state helper."""
import copy

import pytest

from dfa_engine import DFAValidationError, complete_with_sink, simulate_dfa, validate_dfa

GOOD = {
    "states": ["q0", "q1"],
    "alphabet": ["0", "1"],
    "transitions": {"q0": {"0": "q0", "1": "q1"}, "q1": {"0": "q1", "1": "q0"}},
    "start_state": "q0",
    "accept_states": ["q0"],
}


def broken(**changes):
    dfa = copy.deepcopy(GOOD)
    dfa.update(changes)
    return dfa


def errors_of(dfa):
    with pytest.raises(DFAValidationError) as info:
        validate_dfa(dfa)
    return info.value.errors


def test_valid_dfa_passes_and_is_cleaned():
    messy = broken(states=[" q0", "q1 "], start_state=" q0 ")
    messy["transitions"] = {"q0": {"0": "q0", "1": " q1"}, "q1": {"0": "q1", "1": "q0"}}
    clean = validate_dfa(messy)
    assert clean["states"] == ["q0", "q1"]
    assert clean["start_state"] == "q0"
    assert clean["transitions"]["q0"]["1"] == "q1"


def test_missing_transition():
    dfa = copy.deepcopy(GOOD)
    del dfa["transitions"]["q1"]["1"]
    assert "Missing transition δ(q1, 1)." in errors_of(dfa)


def test_blank_cell_counts_as_missing():
    dfa = copy.deepcopy(GOOD)
    dfa["transitions"]["q0"]["0"] = ""
    assert "Missing transition δ(q0, 0)." in errors_of(dfa)


def test_whole_state_row_missing_reports_every_cell():
    dfa = copy.deepcopy(GOOD)
    del dfa["transitions"]["q1"]
    errs = errors_of(dfa)
    assert "Missing transition δ(q1, 0)." in errs and "Missing transition δ(q1, 1)." in errs


def test_invalid_destination_state():
    dfa = copy.deepcopy(GOOD)
    dfa["transitions"]["q0"]["1"] = "q9"
    assert any("'q9', which is not a defined state" in e for e in errors_of(dfa))


def test_invalid_initial_state():
    assert any("Start state 'q7'" in e for e in errors_of(broken(start_state="q7")))


def test_missing_initial_state():
    assert any("start state" in e.lower() for e in errors_of(broken(start_state="")))


def test_invalid_accepting_state():
    assert any("Accepting state 'qX'" in e for e in errors_of(broken(accept_states=["qX"])))


def test_duplicate_states():
    assert any("Duplicate state names: q0" in e for e in errors_of(broken(states=["q0", "q1", "q0"])))


def test_duplicate_alphabet_symbols():
    assert any("Duplicate alphabet symbols: 0" in e for e in errors_of(broken(alphabet=["0", "1", "0"])))


def test_multi_character_symbol_rejected():
    assert any("'ab' is invalid" in e for e in errors_of(broken(alphabet=["ab", "1"])))


def test_bad_state_name_rejected():
    assert any("is invalid" in e for e in errors_of(broken(states=["q0", "q 1"])))


def test_transition_on_unknown_symbol_rejected():
    dfa = copy.deepcopy(GOOD)
    dfa["transitions"]["q0"]["2"] = "q0"
    assert any("not in the alphabet" in e for e in errors_of(dfa))


def test_transition_from_unknown_state_rejected():
    dfa = copy.deepcopy(GOOD)
    dfa["transitions"]["zz"] = {"0": "q0", "1": "q0"}
    assert any("unknown state 'zz'" in e for e in errors_of(dfa))


@pytest.mark.parametrize("bad", [None, [], "dfa", 42, {}])
def test_empty_or_malformed_definition(bad):
    with pytest.raises(DFAValidationError):
        validate_dfa(bad)


@pytest.mark.parametrize("field,value", [
    ("states", "q0,q1"), ("states", [1, 2]), ("alphabet", None),
    ("transitions", ["q0"]), ("accept_states", "q0"),
])
def test_wrong_types_do_not_crash(field, value):
    with pytest.raises(DFAValidationError):
        validate_dfa(broken(**{field: value}))


def test_all_errors_reported_together():
    dfa = broken(start_state="nope", accept_states=["bad"])
    del dfa["transitions"]["q0"]
    assert len(errors_of(dfa)) >= 4


def test_empty_accept_set_is_allowed():
    assert validate_dfa(broken(accept_states=[]))["accept_states"] == []


def test_initial_state_can_be_accepting():
    assert simulate_dfa(GOOD, "")["accepted"] is True


def test_sink_completion_makes_dfa_valid_without_changing_language():
    partial = {
        "states": ["s0", "s1"],
        "alphabet": ["a", "b"],
        "transitions": {"s0": {"a": "s1"}, "s1": {"b": "s1"}},   # accepts a b*
        "start_state": "s0",
        "accept_states": ["s1"],
    }
    with pytest.raises(DFAValidationError):
        validate_dfa(partial)
    completed, sink = complete_with_sink(partial)
    assert sink == "q_dead"
    full = validate_dfa(completed)
    assert full["transitions"]["q_dead"] == {"a": "q_dead", "b": "q_dead"}
    assert "q_dead" not in full["accept_states"]
    assert simulate_dfa(full, "abbb")["accepted"] is True
    assert simulate_dfa(full, "aba")["accepted"] is False
    assert simulate_dfa(full, "b")["final_state"] == "q_dead"


def test_sink_not_added_when_already_complete():
    _, sink = complete_with_sink(GOOD)
    assert sink is None


def test_sink_name_avoids_existing_state():
    partial = broken(states=["q0", "q_dead"])
    partial["transitions"] = {"q0": {"0": "q0"}}
    completed, sink = complete_with_sink(partial)
    assert sink == "q_dead_"
    validate_dfa(completed)
