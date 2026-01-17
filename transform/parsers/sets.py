import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class SetsParser(WorkoutTypeParser):
    """Parser for Sets/Strength workouts."""

    def __init__(self):
        self.pattern = re.compile(r"^Sets\s*$", re.I | re.M)

    def matches(self, description: str) -> bool:
        return self.pattern.search(description) is not None

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        return None, None

    def get_workout_type(self) -> str:
        return "SETS"
