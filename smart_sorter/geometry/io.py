from __future__ import annotations
from pathlib import Path
import re
import trimesh

SUPPORTED = {".stl", ".step", ".stp", ".obj", ".ply"}

def repair_mojibake(text: str) -> str:
    """Repair UTF-8 text accidentally decoded as CP437 (common in ZIP names)."""
    try:
        candidate = text.encode("cp437").decode("utf-8")
        if any("А" <= c <= "я" or c in "Ёё" for c in candidate):
            return candidate
    except (UnicodeEncodeError, UnicodeDecodeError):
        pass
    return text

def safe_stem(path: str | Path) -> str:
    return repair_mojibake(Path(path).stem)

def load_mesh(path: str | Path) -> trimesh.Trimesh:
    path = Path(path)
    if path.suffix.lower() not in SUPPORTED:
        raise ValueError(f"Unsupported geometry format: {path.suffix}")
    loaded = trimesh.load(path, force="mesh", process=False)
    if isinstance(loaded, trimesh.Scene):
        geoms = [g for g in loaded.geometry.values() if isinstance(g, trimesh.Trimesh)]
        if not geoms:
            raise ValueError(f"No polygon mesh in {path.name}")
        mesh = trimesh.util.concatenate(geoms)
    else:
        mesh = loaded
    if not isinstance(mesh, trimesh.Trimesh) or len(mesh.faces) == 0:
        raise ValueError(f"Empty mesh: {path.name}")
    mesh = mesh.copy()
    mesh.remove_infinite_values()
    mesh.remove_unreferenced_vertices()
    try: mesh.merge_vertices()
    except Exception: pass
    return mesh

def discover_geometry(root: str | Path) -> list[Path]:
    root = Path(root)
    return sorted([p for p in root.rglob("*") if p.is_file() and p.suffix.lower() in SUPPORTED], key=lambda p: p.name.lower())
