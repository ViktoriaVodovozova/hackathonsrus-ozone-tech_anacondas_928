from pathlib import Path
from smart_sorter.application.web import create_app


def main() -> None:
    project_root = Path(__file__).resolve().parent
    app = create_app(project_root / "configs" / "geometry.yaml")
    app.launch()


if __name__ == "__main__":
    main()
