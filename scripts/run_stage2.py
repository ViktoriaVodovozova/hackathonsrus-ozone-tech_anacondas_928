from pathlib import Path
from smart_sorter.geometry.config import GeometryConfig
from smart_sorter.geometry.classifier import GeometryClassifier
from smart_sorter.geometry.batch import classify_directory
from smart_sorter.geometry.visualization import plot_summary

root=Path(__file__).resolve().parents[1]
cfg=GeometryConfig.from_yaml(root/'configs/geometry.yaml')
results,sections=classify_directory(root/'data/raw/stl_models',root/'data/processed',GeometryClassifier(cfg))
plot_summary(results,root/'reports/stage2_figures')
print(results[['object_name','dim_1_mm','dim_2_mm','dim_3_mm','circle_score','category_code','target_zone','section_count']].to_string(index=False))
