import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class RoundsForTimeParser(WorkoutTypeParser):
    """Parser for Rounds For Time workouts."""

    def __init__(self):
        # Match both "X rounds for time" and "X rounds of:"
        self.pattern_for_time = re.compile(r"(\d+)\s*rounds?\s*for\s*time", re.I)
        self.pattern_rounds_of = re.compile(r"(\d+)\s*rounds?\s*of:", re.I)

    def matches(self, description: str) -> bool:
        return (
            self.pattern_for_time.search(description) is not None
            or self.pattern_rounds_of.search(description) is not None
        )

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        # Try "for time" pattern first
        match = self.pattern_for_time.search(description)
        if match:
            rounds = int(match.group(1))
            duration = {"type": "rounds", "count": rounds}
            return duration, None

        # Try "rounds of:" pattern
        match = self.pattern_rounds_of.search(description)
        if match:
            rounds = int(match.group(1))
            duration = {"type": "rounds", "count": rounds}
            return duration, None

        return None, None

    def get_workout_type(self) -> str:
        return "FOR_TIME"
