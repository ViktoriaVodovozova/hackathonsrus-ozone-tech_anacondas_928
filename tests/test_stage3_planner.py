from smart_sorter.simulation import SortItem, MotionPlanner

def test_plan_reaches_target():
    item=SortItem('Короб','box.stl','ACCEPT','Допустимый','ACCEPT')
    plan=MotionPlanner().plan(item)
    assert plan[-2].state.value=='PLACE'
    assert MotionPlanner.path_distance(plan)>0
