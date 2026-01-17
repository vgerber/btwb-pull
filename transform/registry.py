from typing import List, Optional
from .base import WorkoutTypeParser


class WorkoutParserRegistry:
    """Registry for workout type parsers."""

    def __init__(self):
        self.parsers: List[WorkoutTypeParser] = []

    def register(self, parser: WorkoutTypeParser):
        """Register a workout type parser."""
        self.parsers.append(parser)

    def find_parser(self, description: str) -> Optional[WorkoutTypeParser]:
        """Find the first parser that matches the description."""
        for parser in self.parsers:
            if parser.matches(description):
                return parser
        return None
