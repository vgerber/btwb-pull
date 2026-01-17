import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class TabataParser(WorkoutTypeParser):
    """Parser for Tabata workouts."""

    def __init__(self):
        self.pattern = re.compile(r"Tabata", re.I)

    def matches(self, description: str) -> bool:
        return self.pattern.search(description) is not None

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        # Tabata is typically 8 rounds of 20s work, 10s rest
        return None, None

    def get_workout_type(self) -> str:
        return "TABATA"
