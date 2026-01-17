import re
from typing import Optional, Dict, Any
from .models import Movement


class MovementParser:
    """Parser for individual movements."""

    @staticmethod
    def parse_movement(movement_line: str) -> Movement:
        """Parse a single movement line into a Movement object."""
        # Split on " | " to separate prescribed vs actual
        parts = movement_line.split(" | ")
        movement_text = parts[0].strip()

        # Strip "max rep" or "max reps" prefix
        movement_text = re.sub(
            r"^max\s+reps?\s+", "", movement_text, flags=re.IGNORECASE
        )

        # Extract repetitions from second part (actual performance) if it exists
        reps = None
        if len(parts) > 1:
            # Try to extract reps from "X reps" format in second part
            rep_match = re.search(r"(\d+)\s*(?:reps?|rep)", parts[1], re.IGNORECASE)
            if rep_match:
                reps = int(rep_match.group(1))

        # Extract weight from the second part if it exists
        weight_info = None
        if len(parts) > 1:
            weight_match = re.search(
                r"(\d+(?:\.\d+)?)\s*(kg|lbs?|#)", parts[1], re.IGNORECASE
            )
            if weight_match:
                unit = weight_match.group(2).lower()
                # Normalize lbs to lb
                if unit == "lbs":
                    unit = "lb"
                weight_info = {
                    "value": float(weight_match.group(1)),
                    "unit": unit,
                }

        # Try to extract weight from the first part if not found
        if not weight_info:
            weight_match = re.search(
                r"(\d+(?:\.\d+)?)\s*(kg|lbs?|#)", movement_text, re.IGNORECASE
            )
            if weight_match:
                unit = weight_match.group(2).lower()
                # Normalize lbs to lb
                if unit == "lbs":
                    unit = "lb"
                weight_info = {
                    "value": float(weight_match.group(1)),
                    "unit": unit,
                }

        # Extract distance
        distance_info = None
        distance_match = re.search(
            r"(\d+(?:\.\d+)?)\s*(m|km|ft|in|inches?|mi|miles?|meters?)",
            movement_text,
            re.IGNORECASE,
        )
        if distance_match:
            unit = distance_match.group(2).lower()
            # Normalize inches to in
            if unit == "inches" or unit == "inch":
                unit = "in"
            distance_info = {
                "value": float(distance_match.group(1)),
                "unit": unit,
            }

        # Extract repetitions from first part if not already found
        if reps is None:
            # First try explicit "reps" keyword
            rep_match = re.search(
                r"(\d+)\s*(?:reps?|rep|x)", movement_text, re.IGNORECASE
            )
            if rep_match:
                reps = int(rep_match.group(1))
            # If no explicit keyword, check for leading number pattern (e.g., "14 Box Jumps")
            elif re.match(r"^(\d+)\s+[A-Za-z]", movement_text):
                leading_num_match = re.match(r"^(\d+)\s+", movement_text)
                if leading_num_match:
                    reps = int(leading_num_match.group(1))

        # Extract time (for movements like "30 second hold" or ", 1 min" or "| 1:30" or "Rest 1:30")
        time_info = None

        # First check for MM:SS format in the movement text itself (e.g., "Rest 1:30")
        mmss_in_text = re.search(r"(\d+):(\d+)", movement_text)
        if mmss_in_text:
            minutes = int(mmss_in_text.group(1))
            seconds = int(mmss_in_text.group(2))
            total_seconds = minutes * 60 + seconds
            time_info = {"value": total_seconds, "unit": "seconds"}
        # Check for MM:SS format in second part (after pipe)
        elif len(parts) > 1:
            mmss_match = re.search(r"(\d+):(\d+)", parts[1])
            if mmss_match:
                minutes = int(mmss_match.group(1))
                seconds = int(mmss_match.group(2))
                total_seconds = minutes * 60 + seconds
                time_info = {"value": total_seconds, "unit": "seconds"}

        # If no MM:SS format found, try standard time format
        if time_info is None:
            time_match = re.search(
                r",?\s*(\d+)\s*(seconds?|secs?|minutes?|mins?|hours?|hrs?)",
                movement_text,
                re.IGNORECASE,
            )
            if time_match:
                value = int(time_match.group(1))
                unit = time_match.group(2).lower()
                # Normalize to seconds
                if unit.startswith("min"):
                    value *= 60
                elif unit.startswith("hour") or unit.startswith("hr"):
                    value *= 3600
                time_info = {"value": value, "unit": "seconds"}

        # Extract movement name (clean up numbers and units)
        name = movement_text
        # Remove leading number if we have reps (e.g., "5 Wall Walks" -> "Wall Walks")
        if reps is not None:
            name = re.sub(r"^\d+\s+", "", name)
        # Remove rep counts
        name = re.sub(r"\d+\s*(?:reps?|rep|x)\b", "", name, flags=re.IGNORECASE)
        # Remove weights (with word boundary to avoid partial matches)
        name = re.sub(
            r",?\s*\d+(?:\.\d+)?\s*(?:kg|lbs?|#)\b", "", name, flags=re.IGNORECASE
        )
        # Remove distances
        name = re.sub(
            r",?\s*\d+(?:\.\d+)?\s*(?:m|km|ft|in|inches?|mi|miles?|meters?)\b",
            "",
            name,
            flags=re.IGNORECASE,
        )
        # Remove times (including with comma prefix like ", 1 min" and MM:SS format)
        name = re.sub(r"\d+:\d+", "", name)  # Remove MM:SS format
        name = re.sub(
            r",?\s*\d+\s*(?:seconds?|secs?|minutes?|mins?|hours?|hrs?)\b",
            "",
            name,
            flags=re.IGNORECASE,
        )
        # Clean up extra commas and whitespace
        name = re.sub(r",\s*,", ",", name)  # Remove double commas
        name = name.strip().strip(",").strip()

        return Movement(
            name=name,
            repetitions=reps,
            weight=weight_info,
            distance=distance_info,
            time=time_info,
        )
