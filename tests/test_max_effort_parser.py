import pytest
from transform.parsers.max_effort import MaxEffortParser


def test_matches_rounds_per_station():
    parser = MaxEffortParser()
    assert parser.matches("5 rounds, 1 min per station:")


def test_matches_rf_me_title():
    parser = MaxEffortParser()
    assert parser.matches("5 RF-ME / 1 min Stations:")


def test_does_not_match_other():
    parser = MaxEffortParser()
    assert not parser.matches("10:00 AMRAP")


def test_parse_metadata():
    parser = MaxEffortParser()
    duration, interval = parser.parse_metadata("5 rounds, 1 min per station:")

    assert duration == {"type": "rounds", "count": 5}
    assert interval == {"type": "time", "seconds": 60}


def test_parse_from_title():
    parser = MaxEffortParser()
    duration, interval = parser.parse_metadata("5 RF-ME / 1 min Stations:")

    assert duration == {"type": "rounds", "count": 5}
    assert interval == {"type": "time", "seconds": 60}


def test_workout_type():
    parser = MaxEffortParser()
    assert parser.get_workout_type() == "MAX_EFFORT"
