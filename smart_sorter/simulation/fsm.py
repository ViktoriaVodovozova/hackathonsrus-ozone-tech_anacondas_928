from dataclasses import dataclass, field
from .models import SortState

_ALLOWED = {
    SortState.IDLE: {SortState.DETECT},
    SortState.DETECT: {SortState.CLASSIFY, SortState.ERROR},
    SortState.CLASSIFY: {SortState.PLAN, SortState.ERROR},
    SortState.PLAN: {SortState.PICK, SortState.ERROR},
    SortState.PICK: {SortState.TRANSFER, SortState.ERROR},
    SortState.TRANSFER: {SortState.PLACE, SortState.ERROR},
    SortState.PLACE: {SortState.COMPLETE, SortState.ERROR},
    SortState.COMPLETE: {SortState.IDLE},
    SortState.ERROR: {SortState.IDLE},
}

@dataclass
class SortFSM:
    state: SortState = SortState.IDLE
    history: list[SortState] = field(default_factory=lambda: [SortState.IDLE])

    def transition(self, new_state: SortState) -> None:
        if new_state not in _ALLOWED[self.state]:
            raise ValueError(f"Недопустимый переход: {self.state.value} -> {new_state.value}")
        self.state = new_state
        self.history.append(new_state)

    def reset(self) -> None:
        if self.state not in (SortState.COMPLETE, SortState.ERROR):
            raise ValueError("Сброс разрешён только после COMPLETE или ERROR")
        self.transition(SortState.IDLE)
