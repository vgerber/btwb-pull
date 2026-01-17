from transform.parsers.remreps import RemRepsParser


def test_remreps_matches_basic_format():
    """Test matching '4 rounds, 4 mins each, of:' format"""
    parser = RemRepsParser()
    description = "4 rounds, 4 mins each, of:\n40 Bike Calories\nmax rep Box Jumps"
    assert parser.matches(description)


def test_remreps_matches_variation():
    """Test matching '3 rounds, 5 mins each' without 'of:'"""
    parser = RemRepsParser()
    description = "3 rounds, 5 mins each\n20 Cal Row\nmax rep Burpees"
    assert parser.matches(description)


def test_remreps_does_not_match_regular_rounds():
    """Test it doesn't match regular RFT format"""
    parser = RemRepsParser()
    description = "3 rounds for time:\n21-15-9"
    assert not parser.matches(description)


def test_remreps_parse_metadata():
    """Test parsing rounds and duration from RemReps format"""
    parser = RemRepsParser()
    description = "4 rounds, 4 mins each, of:\n40 Bike Calories"

    duration, interval = parser.parse_metadata(description)

    assert duration == {"type": "rounds", "count": 4}
    assert interval == {"type": "time", "seconds": 240}


def test_remreps_parse_metadata_different_values():
    """Test parsing different round and time values"""
    parser = RemRepsParser()
    description = "5 rounds, 3 mins each, of:\nWork"

    duration, interval = parser.parse_metadata(description)

    assert duration == {"type": "rounds", "count": 5}
    assert interval == {"type": "time", "seconds": 180}


def test_remreps_get_workout_type():
    """Test workout type is REMREPS"""
    parser = RemRepsParser()
    assert parser.get_workout_type() == "REMREPS"
