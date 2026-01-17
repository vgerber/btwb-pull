from transform.movement_parser import MovementParser


def test_parse_reps_and_name():
    m = MovementParser.parse_movement("10 Box Jumps")
    assert m.name == "Box Jumps"
    assert m.repetitions == 10


def test_parse_weight_kg():
    m = MovementParser.parse_movement("5 Deadlifts, 100 kg")
    assert m.name == "Deadlifts"
    assert m.repetitions == 5
    assert m.weight == {"value": 100.0, "unit": "kg"}


def test_parse_weight_lbs_normalized():
    m = MovementParser.parse_movement("5 Deadlifts, 225 lbs")
    assert m.name == "Deadlifts"
    assert m.repetitions == 5
    assert m.weight == {"value": 225.0, "unit": "lb"}


def test_parse_distance():
    m = MovementParser.parse_movement("Run, 400 m")
    assert m.name == "Run"
    assert m.distance == {"value": 400.0, "unit": "m"}


def test_parse_time_with_comma():
    m = MovementParser.parse_movement("Plank Hold, 1 min")
    assert m.name == "Plank Hold"
    assert m.time == {"value": 60, "unit": "seconds"}


def test_parse_pipe_separator():
    m = MovementParser.parse_movement("5 Deadlifts, 50% 1RM | 70 kg")
    assert m.name == "Deadlifts, 50% 1RM"
    assert m.repetitions == 5
    assert m.weight == {"value": 70.0, "unit": "kg"}


def test_parse_combined():
    m = MovementParser.parse_movement("10 Back Squats, 135 lbs, 2 mins")
    assert m.name == "Back Squats"
    assert m.repetitions == 10
    assert m.weight == {"value": 135.0, "unit": "lb"}
    assert m.time == {"value": 120, "unit": "seconds"}


def test_parse_pipe_with_actual_reps():
    """Test format: '5 Wall Walks | 5 reps' should parse correctly."""
    m = MovementParser.parse_movement("5 Wall Walks | 5 reps")
    assert m.name == "Wall Walks"
    assert m.repetitions == 5


def test_parse_pipe_with_weight_and_reps():
    """Test format: '25 Deadlifts, 102 kg | 25 reps'."""
    m = MovementParser.parse_movement("25 Deadlifts, 102 kg | 25 reps")
    assert m.name == "Deadlifts"
    assert m.repetitions == 25
    assert m.weight == {"value": 102.0, "unit": "kg"}


def test_parse_leading_number_as_reps():
    """Test format: '14 Box Jumps' should recognize 14 as reps."""
    m = MovementParser.parse_movement("14 Box Jumps, 24 in")
    assert m.name == "Box Jumps"
    assert m.repetitions == 14
    assert m.distance == {"value": 24.0, "unit": "in"}


def test_parse_leading_number_with_weight():
    """Test format: '16 Dumbbell Lunges, 24 kg'."""
    m = MovementParser.parse_movement("16 Dumbbell Lunges, 24 kg")
    assert m.name == "Dumbbell Lunges"
    assert m.repetitions == 16
    assert m.weight == {"value": 24.0, "unit": "kg"}


def test_parse_time_mmss_format_after_pipe():
    """Test format: 'Plank Hold | 1:30' should parse MM:SS time."""
    m = MovementParser.parse_movement("Plank Hold | 1:30")
    assert m.name == "Plank Hold"
    assert m.time == {"value": 90, "unit": "seconds"}


def test_parse_time_mmss_format_various():
    """Test various MM:SS formats."""
    m1 = MovementParser.parse_movement("Plank Hold | 2:30")
    assert m1.time == {"value": 150, "unit": "seconds"}

    m2 = MovementParser.parse_movement("Plank Hold | 0:45")
    assert m2.time == {"value": 45, "unit": "seconds"}

    m3 = MovementParser.parse_movement("Plank Hold | 1:00")
    assert m3.time == {"value": 60, "unit": "seconds"}


def test_parse_max_rep_prefix():
    """Test that 'max rep' prefix is stripped from movement names."""
    m = MovementParser.parse_movement("max rep Box Jumps")
    assert m.name == "Box Jumps"
    assert m.repetitions is None


def test_parse_max_rep_with_distance():
    """Test 'max rep' with distance specification."""
    m = MovementParser.parse_movement("max rep Box Jumps, 24 in")
    assert m.name == "Box Jumps"
    assert m.repetitions is None
    assert m.distance == {"value": 24.0, "unit": "in"}


def test_parse_rest_with_duration():
    """Test that 'Rest X:XX' is parsed with time duration."""
    m = MovementParser.parse_movement("Rest 1:30")
    assert m.name == "Rest"
    assert m.time == {"value": 90, "unit": "seconds"}


def test_parse_rest_with_minutes():
    """Test that 'Rest X mins' is parsed with time duration."""
    m = MovementParser.parse_movement("Rest 2 mins")
    assert m.name == "Rest"
    assert m.time == {"value": 120, "unit": "seconds"}
