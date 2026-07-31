from __future__ import annotations
import math
import cv2
import numpy as np
import trimesh
from shapely.geometry import Polygon, MultiPolygon
from .config import SectionConfig
from .models import SectionMetric

AXES = (("X", np.array([1.,0.,0.])), ("Y", np.array([0.,1.,0.])), ("Z", np.array([0.,0.,1.])))

def _largest_polygon(path2d) -> Polygon | None:
    if path2d is None:
        return None
    polygons = list(path2d.polygons_full)
    if not polygons:
        return None
    polygon = max(polygons, key=lambda p: p.area)
    if isinstance(polygon, MultiPolygon):
        polygon = max(polygon.geoms, key=lambda p: p.area)
    if not polygon.is_valid:
        polygon = polygon.buffer(0)
    return polygon if (not polygon.is_empty and polygon.area > 0) else None

def extract_polygon(mesh: trimesh.Trimesh, axis_index: int, position: float) -> Polygon | None:
    normal = np.zeros(3)
    normal[axis_index] = 1.0
    origin = np.zeros(3)
    origin[axis_index] = position
    try:
        section = mesh.section(plane_origin=origin, plane_normal=normal)
    except Exception:
        return None
    if section is None:
        return None
    try:
        planar, _ = section.to_planar()
    except Exception:
        try:
            planar, _ = section.to_2D()
        except Exception:
            return None
    return _largest_polygon(planar)

def circle_metric_from_polygon(polygon: Polygon, raster_size: int = 512) -> dict | None:
    coords = np.asarray(polygon.exterior.coords, dtype=np.float32)
    if len(coords) < 12:
        return None
    # Находим описанную окружность через минимальный ограничивающий круг
    (_, _), r_out = cv2.minEnclosingCircle(coords.reshape(-1,1,2))
    if r_out <= 1e-9:
        return None

    # **НОВАЯ ЧАСТЬ**: вместо distance transform ищем вписанную окружность через центроид и минимальное расстояние до границы.
    # Вычисляем центроид полигона
    centroid = polygon.centroid
    # Преобразуем центроид в массив координат
    cx, cy = centroid.x, centroid.y
    # Вычисляем минимальное расстояние от центроида до границы полигона
    # Это будет приближенным радиусом вписанной окружности
    exterior_coords = np.asarray(polygon.exterior.coords)
    distances = np.sqrt((exterior_coords[:,0] - cx)**2 + (exterior_coords[:,1] - cy)**2)
    r_in = float(np.min(distances))

    return {
        "r_in_mm": r_in,
        "r_out_mm": float(r_out),
        "k_ratio": float(r_in / r_out),
    }

def analyze_sections(mesh_aligned: trimesh.Trimesh, cfg: SectionConfig) -> list[SectionMetric]:
    bounds = mesh_aligned.bounds
    ext = bounds[1] - bounds[0]
    fractions = np.linspace(cfg.edge_margin, 1 - cfg.edge_margin, cfg.fractions)
    metrics = []
    for axis_idx, axis_name in enumerate(AXES):
        for frac in fractions:
            pos = float(bounds[0][axis_idx] + frac * ext[axis_idx])
            polygon = extract_polygon(mesh_aligned, axis_idx, pos)
            if polygon is None:
                continue
            area = float(polygon.area)
            perimeter = float(polygon.length)
            projected_area = ext[(axis_idx + 1) % 3] * ext[(axis_idx + 2) % 3]
            min_area_ratio = 0.015
            if area < min_area_ratio * projected_area:
                continue
            metric = circle_metric_from_polygon(polygon, cfg.raster_size)
            if metric is None:
                continue
            metrics.append(SectionMetric(
                axis=axis_name,
                fraction=float(frac),
                position_mm=pos,
                area_mm2=area,
                perimeter_mm=perimeter,
                radius_ratio=metric["k_ratio"],
                circularity=0.0,
                aspect_ratio=0.0,
                solidity=0.0,
                r_in_mm=metric["r_in_mm"],
                r_out_mm=metric["r_out_mm"],
                accepted=metric["k_ratio"] > 0.8
            ))
    return metrics

def infer_circular_section(metrics: list[SectionMetric], cfg: SectionConfig) -> tuple[bool, float, SectionMetric | None]:
    if not metrics:
        return False, 0.0, None
    best = max(metrics, key=lambda m: m.radius_ratio)
    # Считаем, сколько всего сечений имеют K > порога (0.8)
    good_sections = [m for m in metrics if m.radius_ratio > cfg.radius_ratio_threshold]
    # Если таких сечений хотя бы 2, считаем объект круглым
    if len(good_sections) >= 2:
        return True, float(best.radius_ratio), best
    return False, float(best.radius_ratio), best
