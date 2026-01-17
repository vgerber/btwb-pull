import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class RemRepsParser(WorkoutTypeParser):
    """Parser for Remaining Reps (RemReps) workouts.

    Format: X rounds, Y mins each, of:
    Example: 4 rounds, 4 mins each, of:
             40 Bike Calories
             max rep Box Jumps
    """

    def matches(self, description: str) -> bool:
        """Check if description matches RemReps format."""
        pattern = r"^\d+\s+rounds?,\s+\d+\s+mins?\s+each"
        return bool(re.search(pattern, description, re.IGNORECASE))

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """Parse RemReps workout metadata."""
        # Pattern: "4 rounds, 4 mins each"
        pattern = r"(\d+)\s+rounds?,\s+(\d+)\s+mins?\s+each"
        match = re.search(pattern, description, re.IGNORECASE)

        if not match:
            return None, None

        rounds = int(match.group(1))
        mins_each = int(match.group(2))

        duration = {"type": "rounds", "count": rounds}
        interval = {"type": "time", "seconds": mins_each * 60}

        return duration, interval

    def get_workout_type(self) -> str:
        """Return the workout type identifier."""
        return "REMREPS"
