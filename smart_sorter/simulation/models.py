from dataclasses import dataclass, field
from enum import Enum
from typing import Any

class SortState(str, Enum):
    IDLE = "IDLE"
    DETECT = "DETECT"
    CLASSIFY = "CLASSIFY"
    PLAN = "PLAN"
    PICK = "PICK"
    TRANSFER = "TRANSFER"
    PLACE = "PLACE"
    COMPLETE = "COMPLETE"
    ERROR = "ERROR"

@dataclass(frozen=True)
class SortItem:
    object_name: str
    file_name: str
    category_code: str
    category_name: str
    target_zone: str
    decision_reason: str = ""
    dimensions_mm: tuple[float, float, float] = (0.0, 0.0, 0.0)
    circle_score: float = 0.0
    metadata: dict[str, Any] = field(default_factory=dict)

@dataclass(frozen=True)
class Waypoint:
    state: SortState
    x: float
    y: float
    gripper_closed: bool
    duration_s: float

@dataclass
class SortResult:
    object_name: str
    file_name: str
    category_name: str
    target_zone: str
    status: str
    cycle_time_s: float
    distance_units: float
    final_state: str
    error: str = ""
