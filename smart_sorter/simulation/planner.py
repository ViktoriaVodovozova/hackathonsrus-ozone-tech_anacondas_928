from math import hypot
from .models import SortItem, SortState, Waypoint

ZONE_POSITIONS = {
    "ACCEPT": (8.6, 3.3),
    "REPACK": (8.6, 2.0),
    "OVERSIZE": (8.6, 0.7),
    "REJECT": (8.6, 0.7),
}

def normalize_zone(zone: str) -> str:
    z=str(zone).strip().upper()
    aliases={"ZONE_A":"ACCEPT", "A":"ACCEPT", "ZONE_B":"ACCEPT", "B":"ACCEPT",
             "ZONE_C":"OVERSIZE", "C":"OVERSIZE", "ZONE_D":"REPACK", "D":"REPACK",
             "OVERSIZED":"OVERSIZE"}
    return aliases.get(z, z if z in ZONE_POSITIONS else "REPACK")

class MotionPlanner:
    def __init__(self, pickup=(3.0, 2.0), home=(5.0, 3.65)):
        self.pickup=pickup
        self.home=home

    def plan(self, item: SortItem) -> list[Waypoint]:
        target=ZONE_POSITIONS[normalize_zone(item.target_zone)]
        return [
            Waypoint(SortState.DETECT, *self.home, False, 0.25),
            Waypoint(SortState.CLASSIFY, *self.home, False, 0.20),
            Waypoint(SortState.PLAN, *self.home, False, 0.20),
            Waypoint(SortState.PICK, self.pickup[0], self.pickup[1], False, 0.55),
            Waypoint(SortState.PICK, self.pickup[0], self.pickup[1], True, 0.25),
            Waypoint(SortState.TRANSFER, 5.8, 3.15, True, 0.70),
            Waypoint(SortState.TRANSFER, target[0]-0.6, target[1], True, 0.65),
            Waypoint(SortState.PLACE, *target, True, 0.35),
            Waypoint(SortState.PLACE, *target, False, 0.20),
            Waypoint(SortState.COMPLETE, *self.home, False, 0.60),
        ]

    @staticmethod
    def path_distance(plan: list[Waypoint]) -> float:
        return sum(hypot(b.x-a.x, b.y-a.y) for a,b in zip(plan, plan[1:]))
