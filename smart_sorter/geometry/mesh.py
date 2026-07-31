from __future__ import annotations
import numpy as np
import trimesh

def align_to_obb(mesh: trimesh.Trimesh) -> tuple[trimesh.Trimesh, np.ndarray, np.ndarray]:
    try:
        # Пробуем построить повёрнутый габарит (OBB) — как в ноутбуке
        obb = mesh.bounding_box_oriented
        world_from_box = np.asarray(obb.primitive.transform, dtype=float)
        aligned = mesh.copy()
        aligned.apply_transform(np.linalg.inv(world_from_box))
        extents = np.asarray(aligned.bounds[1] - aligned.bounds[0], dtype=float)
        return aligned, extents, world_from_box
    except Exception:
        # Если OBB падает (например, из-за кривых полигонов), используем обычные прямые габариты (AABB)
        aligned = mesh.copy()
        centroid = aligned.bounds.mean(axis=0)
        aligned.apply_translation(-centroid)
        extents = np.asarray(aligned.bounds[1] - aligned.bounds[0], dtype=float)
        return aligned, extents, np.eye(4)

def dimensions_descending(extents: np.ndarray) -> tuple[float, float, float]:
    return tuple(float(x) for x in np.sort(np.asarray(extents, dtype=float))[::-1])

def mesh_warnings(mesh: trimesh.Trimesh) -> list[str]:
    warnings = []
    if not mesh.is_watertight:
        warnings.append("mesh_not_watertight")
    if not mesh.is_winding_consistent:
        warnings.append("inconsistent_winding")
    if not mesh.is_volume:
        warnings.append("volume_unreliable")
    return warnings
