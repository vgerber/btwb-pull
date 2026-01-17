import re
from typing import Optional, Dict, Any, Tuple
from ..base import WorkoutTypeParser


class EmomParser(WorkoutTypeParser):
    """Parser for EMOM workouts."""

    def __init__(self):
        # Match whole minutes: "Every 1 min for 12 mins" or "EMOM 2 minutes for 20 minutes"
        self.pattern = re.compile(
            r"(?:EMOM|Every)\s*(\d+)\s*min(?:s|utes)?(?: for)?\s*(\d+)\s*min(?:s|utes)?",
            re.I,
        )
        # Match MM:SS format: "Every 1:30 for 12 mins"
        self.pattern_mm_ss = re.compile(
            r"(?:EMOM|Every)\s*(\d+):(\d+)\s*(?:for)?\s*(\d+)\s*min(?:s|utes)?",
            re.I,
        )  # Match seconds interval: "Every 30 secs for 20 mins"
        self.pattern_seconds = re.compile(
            r"(?:EMOM|Every)\s*(\d+)\s*sec(?:s|onds)?(?:\s+for)?\s*(\d+)\s*min(?:s|utes)?",
            re.I,
        )
        # Match MM:SS duration: "Every 1:30 for 7:30:"
        self.pattern_mm_ss_duration = re.compile(
            r"(?:EMOM|Every)\s*(\d+):(\d+)\s*(?:for)?\s*(\d+):(\d+)",
            re.I,
        )

    def matches(self, description: str) -> bool:
        return (
            self.pattern.search(description) is not None
            or self.pattern_mm_ss.search(description) is not None
            or self.pattern_seconds.search(description) is not None
            or self.pattern_mm_ss_duration.search(description) is not None
        )

    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        # Try MM:SS duration format first (most specific)
        match = self.pattern_mm_ss_duration.search(description)
        if match:
            interval_mins = int(match.group(1))
            interval_secs = int(match.group(2))
            total_mins = int(match.group(3))
            total_secs = int(match.group(4))

            interval = {"type": "time", "seconds": interval_mins * 60 + interval_secs}
            duration = {"type": "time", "seconds": total_mins * 60 + total_secs}
            return duration, interval

        # Try MM:SS interval format
        match = self.pattern_mm_ss.search(description)
        if match:
            interval_mins = int(match.group(1))
            interval_secs = int(match.group(2))
            total_mins = int(match.group(3))

            interval = {"type": "time", "seconds": interval_mins * 60 + interval_secs}
            duration = {"type": "time", "seconds": total_mins * 60}
            return duration, interval

        # Try seconds interval format
        match = self.pattern_seconds.search(description)
        if match:
            interval_secs = int(match.group(1))
            total_mins = int(match.group(2))

            interval = {"type": "time", "seconds": interval_secs}
            duration = {"type": "time", "seconds": total_mins * 60}
            return duration, interval

        # Try whole minutes format
        match = self.pattern.search(description)
        if match:
            interval_mins = int(match.group(1))
            total_mins = int(match.group(2)) if match.group(2) else None

            interval = {"type": "time", "seconds": interval_mins * 60}
            duration = (
                {"type": "time", "seconds": total_mins * 60} if total_mins else None
            )
            return duration, interval
        return None, None

    def get_workout_type(self) -> str:
        return "EMOM"
