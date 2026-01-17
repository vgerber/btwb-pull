import pytest
from transform.parsers.tabata import TabataParser


def test_matches():
    parser = TabataParser()
    assert parser.matches("Tabata")
    assert parser.matches("tabata intervals")
    assert parser.matches("TABATA style")


def test_parse_metadata():
    parser = TabataParser()
    duration, interval = parser.parse_metadata("Tabata")
    assert duration is None
    assert interval is None


def test_workout_type():
    parser = TabataParser()
    assert parser.get_workout_type() == "TABATA"
