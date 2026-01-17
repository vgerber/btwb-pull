import pytest
from transform.parsers.rounds_for_time import RoundsForTimeParser


def test_matches():
    parser = RoundsForTimeParser()
    assert parser.matches("5 rounds for time")
    assert parser.matches("3 Rounds For Time")
    assert parser.matches("10 round for time")


def test_parse_metadata():
    parser = RoundsForTimeParser()
    duration, interval = parser.parse_metadata("5 rounds for time")
    assert duration == {"type": "rounds", "count": 5}
    assert interval is None


def test_parse_double_digits():
    parser = RoundsForTimeParser()
    duration, interval = parser.parse_metadata("21 rounds for time")
    assert duration == {"type": "rounds", "count": 21}
    assert interval is None


def test_matches_rounds_of_format():
    """Test 'X rounds of:' format."""
    parser = RoundsForTimeParser()
    assert parser.matches("5 rounds of:")
    assert parser.matches("3 rounds of:")
    assert parser.matches("3 rounds of:\n21 Box Jumps")


def test_parse_rounds_of_format():
    """Test parsing 'X rounds of:' format."""
    parser = RoundsForTimeParser()
    duration, interval = parser.parse_metadata("5 rounds of:")
    assert duration == {"type": "rounds", "count": 5}
    assert interval is None


def test_workout_type():
    parser = RoundsForTimeParser()
    assert parser.get_workout_type() == "FOR_TIME"
