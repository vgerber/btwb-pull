import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class AmrapParser(WorkoutTypeParser):
    """Parser for AMRAP workouts."""

    def __init__(self):
        # Match both "AMRAP 16 mins" and "16:00 AMRAP" formats
        self.pattern_standard = re.compile(
            r"(?:AMRAP|AMReps|As many (?:rounds|reps))(?: in)?\s*(\d+)\s*min(?:s|utes)?",
            re.I,
        )
        self.pattern_time_prefix = re.compile(
            r"(\d+):(\d+)\s*(?:AMRAP|AMReps)",
            re.I,
        )

    def matches(self, description: str) -> bool:
        return (
            self.pattern_standard.search(description) is not None
            or self.pattern_time_prefix.search(description) is not None
        )

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        # Try time prefix format first (e.g., "16:00 AMRAP")
        match = self.pattern_time_prefix.search(description)
        if match:
            minutes = int(match.group(1))
            seconds = int(match.group(2))
            total_seconds = minutes * 60 + seconds
            duration = {"type": "time", "seconds": total_seconds}
            return duration, None

        # Try standard format (e.g., "AMRAP 16 mins")
        match = self.pattern_standard.search(description)
        if match:
            minutes = int(match.group(1))
            duration = {"type": "time", "seconds": minutes * 60}
            return duration, None

        return None, None

    def get_workout_type(self) -> str:
        return "AMRAP"
