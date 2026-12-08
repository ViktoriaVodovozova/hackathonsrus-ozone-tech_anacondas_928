# SmartSorter

Инженерный репозиторий интеллектуальной роботизированной системы сортировки товаров по геометрическим признакам.

## Состав репозитория

- `notebooks/` — исследования и эксперименты для Google Colab.
- `smart_sorter/geometry/` — загрузка 3D-моделей, вычисление признаков, анализ сечений и классификация.
- `smart_sorter/simulation/` — конечный автомат, планировщик движения и лёгкий цифровой двойник.
- `smart_sorter/application/` — прикладной сервис и Web MVP.
- `configs/` — настройки геометрического анализа и симуляции.
- `scripts/` — консольные сценарии этапов.
- `tests/` — автоматические тесты.
- `data/` — исходные модели и подготовленные результаты.
- `artifacts/` — графики, GIF и табличные результаты экспериментов.

Финальный отчёт и презентация в эту поставку не входят.

## Исследования в Google Colab

Загрузите репозиторий в Google Drive, например в:

```text
/content/drive/MyDrive/SmartSorter
```

Откройте ноутбуки из папки `notebooks/` через Google Colab и запускайте сверху вниз:

1. `01_Data_and_Geometry_Analysis.ipynb` — первичный анализ 3D-моделей.
2. `02_Geometry_Experiments.ipynb` — эксперименты с геометрическими признаками.
3. `03_Digital_Twin_Experiments.ipynb` — эксперименты с планировщиком и цифровым двойником.
4. `04_Approach_Comparison.ipynb` — сравнение базового и полного алгоритмов классификации.

## Локальная установка

```bash
python -m venv .venv
```

Linux/macOS:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Установка всех компонентов:

```bash
pip install -e ".[all]"
```

## Запуск Web MVP

```bash
python app.py
```

или:

```bash
smart-sorter-app
```

## Запуск этапов из командной строки

```bash
python scripts/run_stage2.py
python scripts/run_stage3.py
python scripts/run_stage4.py
```

## Тесты

```bash
pytest -q
```

## Архитектурное разделение

Модуль `simulation` не импортирует `trimesh`. Геометрические зависимости загружаются только при работе с `smart_sorter.geometry`. Ноутбуки отвечают за исследования, а основной пакет — за воспроизводимый запуск приложения.
## Кодировка файлов

Исходный код, конфигурации и ноутбуки сохранены в UTF-8. CSV-файлы сохранены в UTF-8 с BOM, поэтому русские названия корректно открываются в Microsoft Excel, Google Sheets, VS Code и Google Colab.

## Исходные STL-модели

Канонический каталог — `data/raw/stl_models/`: исходные модели и три синтетических тестовых объекта. Архив `data/raw/stl_models.zip` сохранён для первого ноутбука, который использует его для распаковки. Повторные каталоги с идентичными STL удалены; уникальные файлы не удалялись.
