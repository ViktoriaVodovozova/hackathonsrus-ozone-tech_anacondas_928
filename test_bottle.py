from smart_sorter.geometry.classifier import GeometryClassifier
from pathlib import Path

# Путь к файлу Бутылка.stl (убедись, что путь верный)
file_path = Path("data/raw/stl_models/Бутылка.stl")

# Классифицируем
result = GeometryClassifier().classify(file_path)

# Выводим результат
print(f"Объект: {result.object_name}")
print(f"Категория: {result.category_code} ({result.category_name})")
print(f"Целевая зона: {result.target_zone}")
print(f"Оценка круглого сечения: {result.circle_score:.3f}")
print(f"Круглое сечение обнаружено: {result.has_circular_section}")
