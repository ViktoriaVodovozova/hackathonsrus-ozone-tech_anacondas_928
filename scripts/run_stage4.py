from smart_sorter.application.web import create_app

if __name__ == "__main__":
    create_app("configs/geometry.yaml").launch()
