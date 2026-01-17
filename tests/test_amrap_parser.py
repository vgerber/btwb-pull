import pytest
from transform.parsers.amrap import AmrapParser


def test_matches_standard_format():
    parser = AmrapParser()
    assert parser.matches("AMRAP 16 mins")
    assert parser.matches("amrap 10 minutes")
    assert parser.matches("AMRAP in 20 mins")


def test_matches_time_prefix_format():
    parser = AmrapParser()
    assert parser.matches("10:00 AMRAP")
    assert parser.matches("16:00 amrap")
    assert parser.matches("05:30 AMReps")


def test_parse_standard_format():
    parser = AmrapParser()
    duration, interval = parser.parse_metadata("AMRAP 16 mins")
    assert duration == {"type": "time", "seconds": 960}
    assert interval is None


def test_parse_time_prefix_format():
    parser = AmrapParser()
    duration, interval = parser.parse_metadata("10:00 AMRAP")
    assert duration == {"type": "time", "seconds": 600}
    assert interval is None


def test_parse_with_seconds():
    parser = AmrapParser()
    duration, interval = parser.parse_metadata("05:30 AMRAP")
    assert duration == {"type": "time", "seconds": 330}
    assert interval is None


def test_workout_type():
    parser = AmrapParser()
    assert parser.get_workout_type() == "AMRAP"
