from pathlib import Path
import pandas as pd
from .models import SortItem

COLUMN_ALIASES = {
    "object_name": ["object_name", "name", "object", "item_name"],
    "file_name": ["file_name", "filename", "file"],
    "category_code": ["category_code", "category", "decision", "class_code"],
    "category_name": ["category_name", "class_name", "label"],
    "target_zone": ["target_zone", "zone", "destination"],
    "decision_reason": ["decision_reason", "reason"],
    "circle_score": ["circle_score", "circularity_score"],
}

def _resolve(columns, aliases, required=True):
    lookup = {str(c).strip().lower(): c for c in columns}
    for alias in aliases:
        if alias.lower() in lookup:
            return lookup[alias.lower()]
    if required:
        raise KeyError(f"Не найден столбец. Допустимые варианты: {aliases}. Имеются: {list(columns)}")
    return None

def load_geometry_results(path: str | Path) -> tuple[pd.DataFrame, list[SortItem]]:
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(path)
    df = pd.read_csv(path)
    cols = {key: _resolve(df.columns, aliases, key in {"object_name", "file_name", "target_zone"})
            for key, aliases in COLUMN_ALIASES.items()}
    dim_cols = []
    for i in (1, 2, 3):
        dim_cols.append(_resolve(df.columns, [f"dim_{i}_mm", f"dimension_{i}_mm"], required=False))
    items=[]
    for _, row in df.iterrows():
        dims=tuple(float(row[c]) if c and pd.notna(row[c]) else 0.0 for c in dim_cols)
        def value(key, default=""):
            c=cols[key]
            return default if c is None or pd.isna(row[c]) else row[c]
        items.append(SortItem(
            object_name=str(value("object_name")),
            file_name=str(value("file_name")),
            category_code=str(value("category_code", value("target_zone"))),
            category_name=str(value("category_name", value("category_code", value("target_zone")))),
            target_zone=str(value("target_zone")),
            decision_reason=str(value("decision_reason")),
            dimensions_mm=dims,
            circle_score=float(value("circle_score", 0.0)),
            metadata=row.to_dict(),
        ))
    return df, items

def find_geometry_csv(root: str | Path) -> Path:
    root=Path(root)
    preferred=root/'data/processed/geometry_results_stage2.csv'
    if preferred.exists():
        return preferred
    matches=list(root.rglob('geometry_results_stage2.csv'))
    if not matches:
        raise FileNotFoundError("Не найден geometry_results_stage2.csv")
    return matches[0]
