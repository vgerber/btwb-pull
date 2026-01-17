import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class MaxEffortParser(WorkoutTypeParser):
    """Parser for Max Effort / Rounds For Max Effort workouts."""

    def __init__(self):
        # Match "5 rounds, 1 min per station:" format
        self.pattern_per_station = re.compile(
            r"(\d+)\s*rounds?,\s*(\d+)\s*min(?:s|ute|utes)?\s*per\s*station", re.I
        )
        # Match "5 RF-ME / 1 min Stations:" format in titles
        self.pattern_rf_me = re.compile(
            r"(\d+)\s*RF-ME\s*/\s*(\d+)\s*min(?:s|ute|utes)?\s*(?:Stations?|Station)",
            re.I,
        )

    def matches(self, description: str) -> bool:
        return (
            self.pattern_per_station.search(description) is not None
            or self.pattern_rf_me.search(description) is not None
        )

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        # Try "per station" pattern first
        match = self.pattern_per_station.search(description)
        if match:
            rounds = int(match.group(1))
            interval_mins = int(match.group(2))

            duration = {"type": "rounds", "count": rounds}
            interval = {"type": "time", "seconds": interval_mins * 60}
            return duration, interval

        # Try RF-ME pattern
        match = self.pattern_rf_me.search(description)
        if match:
            rounds = int(match.group(1))
            interval_mins = int(match.group(2))

            duration = {"type": "rounds", "count": rounds}
            interval = {"type": "time", "seconds": interval_mins * 60}
            return duration, interval

        return None, None

    def get_workout_type(self) -> str:
        return "MAX_EFFORT"
