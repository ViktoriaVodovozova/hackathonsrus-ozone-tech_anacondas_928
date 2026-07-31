from __future__ import annotations

import json
from pathlib import Path

from .service import SorterService


def _format_result(view):
    data = view.as_dict()
    dims = " × ".join(f"{v:.1f}" for v in view.dimensions_mm)
    markdown = f"""
### Результат

**Объект:** {view.object_name}  
**Категория:** {view.category_name} (`{view.category_code}`)  
**Целевая зона:** `{view.target_zone}`  
**Габариты:** {dims} мм  
**Оценка круглого сечения:** {view.circle_score:.3f}  
**Расчётное время цикла:** {view.cycle_time_s:.2f} с  
**Длина маршрута:** {view.distance_units:.2f} усл. ед.

**Обоснование:** {view.decision_reason}
"""
    return markdown, json.dumps(data, ensure_ascii=False, indent=2)


def create_app(config_path: str | Path | None = None):
    try:
        import gradio as gr
    except ModuleNotFoundError as exc:
        raise RuntimeError("Установите web-зависимости: pip install -e '.[app]'") from exc

    service = SorterService(config_path)

    def classify(uploaded):
        if uploaded is None:
            raise gr.Error("Загрузите STL-файл.")
        try:
            view = service.classify_mesh(uploaded)
            return _format_result(view)
        except Exception as exc:
            raise gr.Error(str(exc)) from exc

    with gr.Blocks(title="SmartSorter MVP") as demo:
        gr.Markdown(
            "# SmartSorter — интеллектуальная сортировка\n"
            "Загрузите STL-модель товара. Система оценит габариты и форму, "
            "назначит категорию и рассчитает маршрут манипулятора."
        )
        with gr.Row():
            upload = gr.File(label="STL-модель", file_types=[".stl", ".obj", ".ply"], type="filepath")
            with gr.Column():
                run = gr.Button("Классифицировать", variant="primary")
                result = gr.Markdown()
        details = gr.Code(label="Машиночитаемый результат", language="json")
        run.click(classify, inputs=upload, outputs=[result, details])
    return demo


def main():
    create_app("configs/geometry.yaml").launch()


if __name__ == "__main__":
    main()
