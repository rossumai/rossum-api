from __future__ import annotations

from rossum_api.domain_logic.payloads import omit_none, omit_unset
from rossum_api.types import UNSET


def test_omit_unset_drops_unset_fields():
    assert omit_unset(name="expedite", color=UNSET) == {"name": "expedite"}


def test_omit_unset_keeps_none():
    """An explicit None is sent, so a field can be cleared with a partial update."""
    assert omit_unset(color=None) == {"color": None}


def test_omit_unset_keeps_falsy_values():
    assert omit_unset(name="", count=0, flag=False, items=[]) == {
        "name": "",
        "count": 0,
        "flag": False,
        "items": [],
    }


def test_omit_unset_all_unset():
    assert omit_unset(name=UNSET, color=UNSET) == {}


def test_unset_repr():
    """The repr shows up in signatures rendered by Sphinx and IDEs."""
    assert repr(UNSET) == "UNSET"


def test_omit_none_drops_none_fields():
    assert omit_none(name="expedite", key=None) == {"name": "expedite"}


def test_omit_none_keeps_falsy_values():
    assert omit_none(name="", count=0, flag=False, items=[]) == {
        "name": "",
        "count": 0,
        "flag": False,
        "items": [],
    }
