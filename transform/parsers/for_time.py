import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class ForTimeParser(WorkoutTypeParser):
    """Parser for generic For Time workouts."""

    def __init__(self):
        self.pattern = re.compile(r"For [Tt]ime", re.I)
        # Match rep schemes like "9-15-21-15-9 reps of:" or "21-15-9 reps of:"
        self.rep_scheme_pattern = re.compile(r"\d+(?:-\d+)+\s+reps?\s+of:", re.I)
        # Match "FT:" abbreviation (common in workout titles)
        self.ft_pattern = re.compile(r"\bFT:\s*", re.I)
        # Match "Chipper:" format
        self.chipper_pattern = re.compile(r"\bChipper:\s*", re.I)

    def matches(self, description: str) -> bool:
        return (
            self.pattern.search(description) is not None
            or self.rep_scheme_pattern.search(description) is not None
            or self.ft_pattern.search(description) is not None
            or self.chipper_pattern.search(description) is not None
        )

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        return None, None

    def get_workout_type(self) -> str:
        return "FOR_TIME"
