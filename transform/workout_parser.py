from typing import Dict, Any
from .models import Movement, WorkoutStructure
from .registry import WorkoutParserRegistry
from .movement_parser import MovementParser
from .parsers import (
    AmrapParser,
    EmomParser,
    RoundsForTimeParser,
    ForTimeParser,
    TabataParser,
    SetsParser,
    MaxEffortParser,
    RemRepsParser,
)


class WorkoutDescriptionParser:
    """Main parser for workout descriptions."""

    def __init__(self):
        self.registry = WorkoutParserRegistry()
        # Register all parsers
        self.registry.register(AmrapParser())
        self.registry.register(EmomParser())
        self.registry.register(RoundsForTimeParser())
        self.registry.register(MaxEffortParser())
        self.registry.register(RemRepsParser())
        self.registry.register(TabataParser())
        self.registry.register(SetsParser())
        self.registry.register(ForTimeParser())  # Keep this last as it's most generic

    def parse(
        self, description: str, title: str = "", result: str = ""
    ) -> WorkoutStructure:
        """Parse a workout description into a structured format.

        Args:
            description: The workout description text
            title: Optional workout title (used as fallback for type detection)
            result: Optional result string (used to infer type if UNKNOWN)
        """
        # Find matching parser - check description first, then title as fallback
        parser = self.registry.find_parser(description)
        if not parser and title:
            parser = self.registry.find_parser(title)

        if parser:
            workout_type = parser.get_workout_type()
            duration, interval = parser.parse_metadata(description)
        else:
            workout_type = "UNKNOWN"
            duration = None
            interval = None

        # Infer workout type from result if still UNKNOWN
        if workout_type == "UNKNOWN" and result:
            workout_type = self._infer_type_from_result(result)

        # Parse movements
        movements = self._parse_movements(description, workout_type)

        return WorkoutStructure(
            workout_type=workout_type,
            duration=duration,
            interval=interval,
            movements=movements,
        )

    def _infer_type_from_result(self, result: str) -> str:
        """Infer workout type from result string if possible."""
        import re

        # If result contains time (mins/secs), it's likely FOR_TIME
        if re.search(r"\d+\s*mins?", result, re.I):
            return "FOR_TIME"
        return "UNKNOWN"

    def _parse_movements(
        self, description: str, workout_type: str = "UNKNOWN"
    ) -> list[Movement]:
        """Extract and parse movements from description.

        Args:
            description: The workout description text
            workout_type: The determined workout type (used to decide if movements should be parsed)
        """
        movements = []
        lines = description.split("\n")

        # Skip movement parsing for UNKNOWN workouts with only a single line
        # These are likely just workout descriptions, not actual movements
        if workout_type == "UNKNOWN" and len([l for l in lines if l.strip()]) == 1:
            return movements

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Skip lines that are workout type indicators
            if any(
                keyword in line.upper()
                for keyword in [
                    "AMRAP",
                    "EMOM",
                    "EVERY",
                    "FOR TIME",
                    "TABATA",
                    "ROUNDS FOR TIME",
                    "ROUNDS OF",
                    "ROUNDS,",
                    "ROUNDS EACH",
                    "REPS OF",
                    "PER STATION",
                    "CHIPPER",
                    "SETS",
                ]
            ):
                continue

            # Skip lines that are just numbers (round indicators)
            if line.isdigit():
                continue

            # Try to parse as movement
            try:
                movement = MovementParser.parse_movement(line)
                # Only add if we extracted some meaningful information
                if movement.name:
                    movements.append(movement)
            except Exception:
                # Skip lines that can't be parsed as movements
                continue

        return movements
