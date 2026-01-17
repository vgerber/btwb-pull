import pytest
from transform.parsers.for_time import ForTimeParser


def test_matches():
    parser = ForTimeParser()
    assert parser.matches("For Time")
    assert parser.matches("for time:")
    assert parser.matches("Complete for time")
    assert parser.matches("9-15-21-15-9 reps of:")
    assert parser.matches("FT:")
    assert parser.matches("FT: 100 m, Air Squats")
    assert parser.matches("Chipper: Wall Balls, Box Jumps")


def test_parse_metadata():
    parser = ForTimeParser()
    duration, interval = parser.parse_metadata("For Time")
    assert duration is None
    assert interval is None


def test_workout_type():
    parser = ForTimeParser()
    assert parser.get_workout_type() == "FOR_TIME"
