import pytest
from smart_sorter.simulation import SortFSM, SortState

def test_nominal_cycle():
    fsm=SortFSM()
    for state in [SortState.DETECT,SortState.CLASSIFY,SortState.PLAN,SortState.PICK,
                  SortState.TRANSFER,SortState.PLACE,SortState.COMPLETE,SortState.IDLE]:
        fsm.transition(state)
    assert fsm.state is SortState.IDLE

def test_invalid_transition():
    with pytest.raises(ValueError):
        SortFSM().transition(SortState.PICK)
