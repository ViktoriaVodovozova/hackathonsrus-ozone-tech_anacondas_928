from __future__ import annotations
from pathlib import Path
import numpy as np
from .config import GeometryConfig
from .io import load_mesh, safe_stem
from .mesh import align_to_obb, dimensions_descending, mesh_warnings
from .models import ClassificationResult
from .sections import analyze_sections, infer_circular_section

CATEGORY_NAMES = {
    "ACCEPT": "Подходит для сортировки",
    "OVERSIZE": "Не подходит для сортировки по габаритам",
    "REPACK": "Не подходит для сортировки без доупаковки",
}
ZONE_BY_CATEGORY = {"ACCEPT":"B", "OVERSIZE":"C", "REPACK":"D"}

class GeometryClassifier:
    def __init__(self, config: GeometryConfig | None = None):
        self.config=config or GeometryConfig()

    def check_dimensions(self, dimensions_desc: tuple[float,float,float]) -> tuple[bool,bool,bool]:
        d=np.asarray(dimensions_desc,float)
        mn=np.asarray(self.config.dimensions.minimum_mm,float)
        mx=np.asarray(self.config.dimensions.maximum_descending_mm,float)
        if self.config.dimensions.strict_bounds:
            min_ok=bool(np.all(d>mn)); max_ok=bool(np.all(d<mx))
        else:
            min_ok=bool(np.all(d>=mn)); max_ok=bool(np.all(d<=mx))
        return min_ok and max_ok,min_ok,max_ok

    @staticmethod
    def decision(size_ok: bool, circular: bool) -> tuple[str,str]:
        if not size_ok: return "OVERSIZE","Габариты проверяются раньше формы и выходят за допустимые строгие границы."
        if circular: return "REPACK","Габариты допустимы, но найдено устойчивое круглое сечение."
        return "ACCEPT","Габариты допустимы, устойчивое круглое сечение не обнаружено."

    def classify(self, path: str | Path) -> ClassificationResult:
        p=Path(path); mesh=load_mesh(p); aligned,extents,_=align_to_obb(mesh)
        dims=dimensions_descending(extents); size_ok,min_ok,max_ok=self.check_dimensions(dims)
        sections=analyze_sections(aligned,self.config.sections)
        circular,score,best=infer_circular_section(sections,self.config.sections)
        code,reason=self.decision(size_ok,circular)
        volume=float(abs(mesh.volume)) if mesh.is_volume else None
        return ClassificationResult(
            object_name=safe_stem(p), file_name=p.name, vertices=len(mesh.vertices), faces=len(mesh.faces),
            watertight=bool(mesh.is_watertight), volume_mm3=volume, surface_area_mm2=float(mesh.area),
            dimensions_mm=dims, minimum_size_ok=min_ok, maximum_size_ok=max_ok, size_ok=size_ok,
            has_circular_section=circular, circle_score=score,
            best_section_axis=best.axis if best else None,
            best_section_fraction=best.fraction if best else None,
            category_code=code, category_name=CATEGORY_NAMES[code], target_zone=ZONE_BY_CATEGORY[code],
            decision_reason=reason, section_count=len(sections), warnings=mesh_warnings(mesh), sections=sections)

def classify_file(path: str | Path, config_path: str | Path | None = None) -> ClassificationResult:
    cfg=GeometryConfig.from_yaml(config_path) if config_path else GeometryConfig()
    return GeometryClassifier(cfg).classify(path)
