from __future__ import annotations
from dataclasses import dataclass, field
from pathlib import Path
from typing import Sequence
import yaml

@dataclass(frozen=True)
class DimensionConfig:
    minimum_mm: tuple[float, float, float] = (10.0, 10.0, 10.0)
    maximum_descending_mm: tuple[float, float, float] = (450.0, 320.0, 320.0)
    strict_bounds: bool = True

@dataclass(frozen=True)
class SectionConfig:
    fractions: int = 25
    edge_margin: float = 0.05
    raster_size: int = 512
    minimum_points: int = 8
    minimum_area_ratio: float = 0.005
    circularity_threshold: float = 0.72
    aspect_ratio_threshold: float = 0.78
    radius_ratio_threshold: float = 0.80
    minimum_consistent_slices: int = 2
    consistency_delta: float = 0.08

@dataclass(frozen=True)
class GeometryConfig:
    dimensions: DimensionConfig = field(default_factory=DimensionConfig)
    sections: SectionConfig = field(default_factory=SectionConfig)
    random_seed: int = 42

    @classmethod
    def from_yaml(cls, path: str | Path) -> "GeometryConfig":
        raw = yaml.safe_load(Path(path).read_text(encoding="utf-8")) or {}
        dim = raw.get("dimensions", {})
        sec = raw.get("sections", {})
        runtime = raw.get("runtime", {})
        return cls(
            dimensions=DimensionConfig(
                minimum_mm=tuple(map(float, dim.get("minimum_mm", (10,10,10)))),
                maximum_descending_mm=tuple(map(float, dim.get("maximum_descending_mm", (450,320,320)))),
                strict_bounds=bool(dim.get("strict_bounds", True)),
            ),
            sections=SectionConfig(**{k:v for k,v in sec.items() if k in SectionConfig.__dataclass_fields__}),
            random_seed=int(runtime.get("random_seed", 42)),
        )
