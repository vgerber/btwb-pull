from abc import ABC, abstractmethod
from typing import Optional, Dict, Any, Tuple


class WorkoutTypeParser(ABC):
    """Base class for workout type parsers."""

    @abstractmethod
    def matches(self, description: str) -> bool:
        """Check if this parser can handle the description."""
        pass

    @abstractmethod
    def parse_metadata(
        self, description: str
    ) -> Tuple[Optional[Dict[str, Any]], Optional[Dict[str, Any]]]:
        """Parse workout metadata (duration, interval)."""
        pass

    @abstractmethod
    def get_workout_type(self) -> str:
        """Return the workout type name."""
        pass
