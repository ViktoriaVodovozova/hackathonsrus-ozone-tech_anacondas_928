from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

import pandas as pd

from smart_sorter.simulation import MotionPlanner, SortItem, normalize_zone


@dataclass(frozen=True)
class PredictionView:
    object_name: str
    file_name: str
    category_code: str
    category_name: str
    target_zone: str
    decision_reason: str
    dimensions_mm: tuple[float, float, float]
    circle_score: float
    cycle_time_s: float
    distance_units: float

    def as_dict(self) -> dict[str, Any]:
        return asdict(self)


class SorterService:
    """Coordinates geometry classification and motion planning.

    Geometry modules are imported only inside ``classify_mesh``. Therefore the
    digital twin and CSV workflows do not require trimesh or shapely.
    """

    def __init__(self, config_path: str | Path | None = None):
        self.config_path = Path(config_path) if config_path else None
        self.planner = MotionPlanner()

    def _to_view(self, item: SortItem) -> PredictionView:
        plan = self.planner.plan(item)
        return PredictionView(
            object_name=item.object_name,
            file_name=item.file_name,
            category_code=item.category_code,
            category_name=item.category_name,
            target_zone=normalize_zone(item.target_zone),
            decision_reason=item.decision_reason,
            dimensions_mm=item.dimensions_mm,
            circle_score=float(item.circle_score),
            cycle_time_s=float(sum(point.duration_s for point in plan)),
            distance_units=float(self.planner.path_distance(plan)),
        )

    def classify_mesh(self, file_path: str | Path) -> PredictionView:
        try:
            from smart_sorter.geometry import classify_file
        except ModuleNotFoundError as exc:
            raise RuntimeError(
                "Для анализа STL установите geometry-зависимости: pip install -e '.[geometry]'"
            ) from exc

        result = classify_file(file_path, self.config_path)
        item = SortItem(
            object_name=result.object_name,
            file_name=result.file_name,
            category_code=result.category_code,
            category_name=result.category_name,
            target_zone=result.target_zone,
            decision_reason=result.decision_reason,
            dimensions_mm=tuple(float(x) for x in result.dimensions_mm),
            circle_score=float(result.circle_score),
        )
        return self._to_view(item)

    def from_record(self, record: dict[str, Any]) -> PredictionView:
        def first(*names: str, default: Any = "") -> Any:
            for name in names:
                value = record.get(name)
                if value is not None and not pd.isna(value):
                    return value
            return default

        dims = (
            float(first("dim_1_mm", "length_mm", default=0.0)),
            float(first("dim_2_mm", "width_mm", default=0.0)),
            float(first("dim_3_mm", "height_mm", default=0.0)),
        )
        item = SortItem(
            object_name=str(first("object_name", "name", default="Объект")),
            file_name=str(first("file_name", "filename", default="unknown.stl")),
            category_code=str(first("category_code", "category", default="ACCEPT")),
            category_name=str(first("category_name", default="Результат классификации")),
            target_zone=str(first("target_zone", "zone", default="ACCEPT")),
            decision_reason=str(first("decision_reason", "reason", default="")),
            dimensions_mm=dims,
            circle_score=float(first("circle_score", default=0.0)),
        )
        return self._to_view(item)
