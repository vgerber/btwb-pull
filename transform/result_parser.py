import re
from typing import Dict, Any, Optional


class ResultParser:
    """Parser for workout result strings."""

    def __init__(self):
        # Match time results: "14 mins 30 secs" or "6 mins 49 secs"
        self.time_pattern = re.compile(r"(\d+)\s*mins?\s*(?:(\d+)\s*secs?)?", re.I)
        # Match rounds: "8.0 rounds" or "211 reps"
        self.rounds_pattern = re.compile(r"([\d.]+)\s*rounds?", re.I)
        self.reps_pattern = re.compile(r"(\d+)\s*reps?", re.I)
        # Match Rx status (with or without pipe)
        self.rx_pattern = re.compile(r"(?:\|\s*)?(Not\s+)?Rx['\']?d", re.I)

    def parse(self, result: str) -> Optional[Dict[str, Any]]:
        """Parse a result string into structured format."""
        if not result or not result.strip():
            return None

        structured = {}

        # Parse Rx status
        rx_match = self.rx_pattern.search(result)
        if rx_match:
            structured["rx"] = rx_match.group(1) is None  # True if no "Not" prefix

        # Parse result type and value
        # Try time first
        time_match = self.time_pattern.search(result)
        if time_match:
            mins = int(time_match.group(1))
            secs = int(time_match.group(2)) if time_match.group(2) else 0
            total_seconds = mins * 60 + secs

            structured["type"] = "time"
            structured["duration"] = {"value": total_seconds, "unit": "seconds"}
            return structured

        # Try rounds
        rounds_match = self.rounds_pattern.search(result)
        if rounds_match:
            rounds = float(rounds_match.group(1))
            structured["type"] = "rounds"
            structured["value"] = rounds
            return structured

        # Try reps
        reps_match = self.reps_pattern.search(result)
        if reps_match:
            reps = int(reps_match.group(1))
            structured["type"] = "reps"
            structured["value"] = reps
            return structured

        # If we have Rx status but no other data, still return it
        if structured:
            return structured

        return None
