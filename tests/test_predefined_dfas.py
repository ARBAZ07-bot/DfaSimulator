"""Prove the four predefined DFAs are correct.

For every binary string up to length 10 (2047 strings) we compare the
DFA's answer with a direct Python definition of the language.
"""
from itertools import product

import pytest

from dfa_engine import run_dfa, simulate_dfa, validate_dfa
from predefined_dfas import PREDEFINED_DFAS, get_predefined_dfa, list_predefined_dfas

LANGUAGES = {
    "even_ones": lambda s: s.count("1") % 2 == 0,
    "ends_with_01": lambda s: s.endswith("01"),
    "even0_odd1": lambda s: s.count("0") % 2 == 0 and s.count("1") % 2 == 1,
    "contains_101": lambda s: "101" in s,
}


def all_binary_strings(max_len):
    for n in range(max_len + 1):
        for bits in product("01", repeat=n):
            yield "".join(bits)


def test_there_are_four_predefined_dfas():
    assert set(PREDEFINED_DFAS) == set(LANGUAGES)
    assert len(list_predefined_dfas()) == 4


@pytest.mark.parametrize("dfa_id", sorted(LANGUAGES))
def test_dfa_is_valid_and_total(dfa_id):
    dfa = validate_dfa(PREDEFINED_DFAS[dfa_id])
    for s in dfa["states"]:
        assert set(dfa["transitions"][s]) == {"0", "1"}


@pytest.mark.parametrize("dfa_id", sorted(LANGUAGES))
def test_dfa_matches_language_exhaustively(dfa_id):
    dfa = validate_dfa(PREDEFINED_DFAS[dfa_id])
    in_language = LANGUAGES[dfa_id]
    for s in all_binary_strings(10):
        assert run_dfa(dfa, s) == in_language(s), f"{dfa_id} wrong on '{s}'"


@pytest.mark.parametrize("dfa_id", sorted(LANGUAGES))
def test_listed_examples_are_correct(dfa_id):
    dfa = PREDEFINED_DFAS[dfa_id]
    for s in dfa["accepted_examples"]:
        assert simulate_dfa(dfa, s)["accepted"], f"{dfa_id}: '{s}' should be accepted"
        assert LANGUAGES[dfa_id](s)
    for s in dfa["rejected_examples"]:
        assert not simulate_dfa(dfa, s)["accepted"], f"{dfa_id}: '{s}' should be rejected"
        assert not LANGUAGES[dfa_id](s)


@pytest.mark.parametrize("dfa_id", sorted(LANGUAGES))
def test_every_state_has_a_meaning(dfa_id):
    dfa = PREDEFINED_DFAS[dfa_id]
    assert set(dfa["state_meanings"]) == set(dfa["states"])


def test_ends_with_01_is_minimal_three_states():
    assert len(PREDEFINED_DFAS["ends_with_01"]["states"]) == 3


def test_get_predefined_returns_copy_and_none_for_unknown():
    copy1 = get_predefined_dfa("even_ones")
    copy1["accept_states"].append("q1")             # change the copy...
    assert PREDEFINED_DFAS["even_ones"]["accept_states"] == ["q0"]   # ...original unchanged
    assert get_predefined_dfa("does_not_exist") is None
