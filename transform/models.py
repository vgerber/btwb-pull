from dataclasses import dataclass
from typing import Optional, List, Dict, Any


@dataclass
class Movement:
    """Structured movement data."""

    name: str
    repetitions: Optional[Any] = None  # int or string (e.g., 10 or "10-15")
    weight: Optional[Dict[str, Any]] = None  # {"value": 65, "unit": "kg"}
    distance: Optional[Dict[str, Any]] = None  # {"value": 100, "unit": "m"}
    time: Optional[Dict[str, Any]] = None  # {"value": 30, "unit": "seconds"}


@dataclass
class WorkoutStructure:
    """Structured workout data."""

    workout_type: str  # AMRAP, EMOM, For Time, etc.
    duration: Optional[Dict[str, Any]] = (
        None  # {"type": "time", "seconds": 600} or {"type": "rounds", "count": 5}
    )
    interval: Optional[Dict[str, Any]] = (
        None  # For EMOM: {"type": "time", "seconds": 60}
    )
    movements: List[Movement] = None

    def __post_init__(self):
        if self.movements is None:
            self.movements = []
