import pytest
from transform.workout_parser import WorkoutDescriptionParser


def test_parse_amrap():
    parser = WorkoutDescriptionParser()
    description = "10:00 AMRAP\n10 Push-ups\n10 Sit-ups"
    result = parser.parse(description)

    assert result.workout_type == "AMRAP"
    assert result.duration == {"type": "time", "seconds": 600}
    assert result.interval is None
    assert len(result.movements) == 2


def test_parse_emom():
    parser = WorkoutDescriptionParser()
    description = "Every 1 min for 12 mins\n10 Burpees"
    result = parser.parse(description)

    assert result.workout_type == "EMOM"
    assert result.duration == {"type": "time", "seconds": 720}
    assert result.interval == {"type": "time", "seconds": 60}
    # Check that Burpees movement exists (leading 10 is recognized as reps now)
    assert any(m.name == "Burpees" and m.repetitions == 10 for m in result.movements)


def test_parse_rounds_for_time():
    parser = WorkoutDescriptionParser()
    description = "5 rounds for time\n10 Pull-ups\n20 Push-ups"
    result = parser.parse(description)

    assert result.workout_type == "FOR_TIME"
    assert result.duration == {"type": "rounds", "count": 5}
    assert len(result.movements) == 2


def test_parse_rounds_of_format():
    parser = WorkoutDescriptionParser()
    description = "5 rounds of:\n21 Box Jumpovers\n18 Russian Kettlebell Swings, 32 kg\n15 Burpee-to-Targets"
    result = parser.parse(description)

    assert result.workout_type == "FOR_TIME"
    assert result.duration == {"type": "rounds", "count": 5}
    assert len(result.movements) == 3
    # Verify "rounds of:" is NOT in movements
    assert not any("rounds of" in m.name.lower() for m in result.movements)
    # Verify actual movements are present
    assert any(
        m.name == "Box Jumpovers" and m.repetitions == 21 for m in result.movements
    )


def test_parse_rep_scheme_format():
    parser = WorkoutDescriptionParser()
    description = "9-15-21-15-9 reps of:\nSingle Dumbbell Hang Clean & Jerk, 22.5 kg\nBurpee Over Dumbbell"
    result = parser.parse(description)

    assert result.workout_type == "FOR_TIME"
    assert len(result.movements) == 2
    # Verify rep scheme line is NOT in movements
    assert not any("reps of" in m.name.lower() for m in result.movements)
    # Verify actual movements are present
    assert any(m.name == "Single Dumbbell Hang Clean & Jerk" for m in result.movements)
    assert any(m.name == "Burpee Over Dumbbell" for m in result.movements)


def test_parse_ft_abbreviation_in_title():
    parser = WorkoutDescriptionParser()
    title = "FT: 100 m, Air Squats, 200 m, and 5 more"
    description = "Run, 100 m\n12 Air Squats\nRun, 200 m\n24 Air Squats"
    result = parser.parse(description, title)

    assert result.workout_type == "FOR_TIME"
    assert len(result.movements) == 4
    assert any(
        m.name == "Run" and m.distance == {"value": 100.0, "unit": "m"}
        for m in result.movements
    )
    assert any(m.name == "Air Squats" and m.repetitions == 12 for m in result.movements)


def test_parse_max_effort_rounds():
    parser = WorkoutDescriptionParser()
    title = "5 RF-ME / 1 min Stations: Assault Bike Calories, American Kettlebell Swings, and Pull-ups"
    description = "5 rounds, 1 min per station:\nAssault Bike Calorie\nAmerican Kettlebell Swing, 24 kg\nPull-up\nRest 1 min"
    result = parser.parse(description, title)

    assert result.workout_type == "MAX_EFFORT"
    assert result.duration == {"type": "rounds", "count": 5}
    assert result.interval == {"type": "time", "seconds": 60}
    assert len(result.movements) == 4
    # Verify "per station" header is NOT in movements
    assert not any("per station" in m.name.lower() for m in result.movements)
    assert any(m.name == "Assault Bike Calorie" for m in result.movements)
    assert any(m.name == "Pull-up" for m in result.movements)


def test_parse_chipper_format():
    parser = WorkoutDescriptionParser()
    title = "Chipper: Wall Balls, Box Jumps, Deadlifts"
    description = "50 Wall Balls\n40 Box Jumps\n30 Deadlifts, 100 kg"
    result = parser.parse(description, title)

    assert result.workout_type == "FOR_TIME"
    assert len(result.movements) == 3
    assert any(m.name == "Wall Balls" and m.repetitions == 50 for m in result.movements)
    assert any(m.name == "Deadlifts" for m in result.movements)


def test_infer_for_time_from_result():
    parser = WorkoutDescriptionParser()
    description = "21 Dumbbell Snatches\n21 Burpees\n15 Dumbbell Snatches\n15 Burpees"
    result_string = "14 mins 30 secs | Not Rx'd"
    result = parser.parse(description, "", result_string)

    assert result.workout_type == "FOR_TIME"
    assert len(result.movements) == 4


def test_unknown_without_time_result():
    parser = WorkoutDescriptionParser()
    description = "Some custom workout\n10 Squats"
    result = parser.parse(description)

    assert result.workout_type == "UNKNOWN"
    assert result.duration is None
    assert any(m.name == "Squats" and m.repetitions == 10 for m in result.movements)


def test_unknown_single_line_no_movements():
    parser = WorkoutDescriptionParser()
    description = "Gymnastic Movement, 15 mins"
    result = parser.parse(description)

    assert result.workout_type == "UNKNOWN"
    assert (
        len(result.movements) == 0
    )  # Should not parse single-line UNKNOWN as movement
