import pytest
from transform.parsers.sets import SetsParser


def test_matches():
    parser = SetsParser()
    assert parser.matches("Sets")
    assert parser.matches("Sets\n5 Back Squats")
    assert parser.matches("SETS")


def test_parse_metadata():
    parser = SetsParser()
    duration, interval = parser.parse_metadata("Sets")
    assert duration is None
    assert interval is None


def test_workout_type():
    parser = SetsParser()
    assert parser.get_workout_type() == "SETS"
