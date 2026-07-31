from __future__ import annotations
from dataclasses import asdict, dataclass, field
from typing import Any

@dataclass
class SectionMetric:
    axis: str
    fraction: float
    position_mm: float
    area_mm2: float
    perimeter_mm: float
    radius_ratio: float
    circularity: float
    aspect_ratio: float
    solidity: float
    r_in_mm: float
    r_out_mm: float
    accepted: bool

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)

@dataclass
class ClassificationResult:
    object_name: str
    file_name: str
    vertices: int
    faces: int
    watertight: bool
    volume_mm3: float | None
    surface_area_mm2: float
    dimensions_mm: tuple[float, float, float]
    minimum_size_ok: bool
    maximum_size_ok: bool
    size_ok: bool
    has_circular_section: bool
    circle_score: float
    best_section_axis: str | None
    best_section_fraction: float | None
    category_code: str
    category_name: str
    target_zone: str
    decision_reason: str
    section_count: int
    warnings: list[str] = field(default_factory=list)
    sections: list[SectionMetric] = field(default_factory=list, repr=False)

    def to_dict(self, include_sections: bool = False) -> dict[str, Any]:
        data = asdict(self)
        if not include_sections:
            data.pop("sections", None)
        return data
