from smart_sorter.application import SorterService


def test_record_to_prediction():
    view = SorterService().from_record({
        "object_name": "Короб",
        "file_name": "box.stl",
        "category_code": "ACCEPT",
        "category_name": "Подходит",
        "target_zone": "B",
        "dim_1_mm": 300,
        "dim_2_mm": 200,
        "dim_3_mm": 100,
        "circle_score": 0.1,
    })
    assert view.target_zone == "ACCEPT"
    assert view.cycle_time_s > 0
