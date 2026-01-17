import pytest
from transform.parsers.emom import EmomParser


def test_matches():
    parser = EmomParser()
    assert parser.matches("Every 1 min for 12 mins")
    assert parser.matches("EMOM 2 minutes for 20 minutes")
    assert parser.matches("Every 3 mins for 15 mins")
    assert parser.matches("Every 1:30 for 12 mins")
    assert parser.matches("Every 2:00 for 10 mins")
    assert parser.matches("Every 30 secs for 20 mins")
    assert parser.matches("Every 1:30 for 7:30:")


def test_parse_metadata():
    parser = EmomParser()
    duration, interval = parser.parse_metadata("Every 1 min for 12 mins")
    assert interval == {"type": "time", "seconds": 60}
    assert duration == {"type": "time", "seconds": 720}


def test_parse_longer_intervals():
    parser = EmomParser()
    duration, interval = parser.parse_metadata("Every 3 minutes for 21 minutes")
    assert interval == {"type": "time", "seconds": 180}
    assert duration == {"type": "time", "seconds": 1260}


def test_parse_mm_ss_interval():
    parser = EmomParser()
    duration, interval = parser.parse_metadata("Every 1:30 for 12 mins")
    assert interval == {"type": "time", "seconds": 90}
    assert duration == {"type": "time", "seconds": 720}


def test_parse_seconds_interval():
    parser = EmomParser()
    duration, interval = parser.parse_metadata("Every 30 secs for 20 mins")
    assert interval == {"type": "time", "seconds": 30}
    assert duration == {"type": "time", "seconds": 1200}


def test_parse_mm_ss_duration():
    parser = EmomParser()
    duration, interval = parser.parse_metadata("Every 1:30 for 7:30:")
    assert interval == {"type": "time", "seconds": 90}
    assert duration == {"type": "time", "seconds": 450}


def test_workout_type():
    parser = EmomParser()
    assert parser.get_workout_type() == "EMOM"
