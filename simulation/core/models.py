from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class Record(BaseModel):
    model_config = ConfigDict(frozen=True, extra="forbid", strict=True)


class PlayerState(Record):
    role: Literal["operator", "observer"] = "operator"
    morale: int = Field(85, ge=0, le=100)


class DivisionState(Record):
    name: Literal["Blue", "Red", "Engineering", "GRC"]
    operations: int = Field(0, ge=0)


class Event(Record):
    revision: int = Field(gt=0)
    command_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    action: str
    report: str


class GameState(Record):
    version: Literal[1] = 1
    campaign: Literal["The Silent Breach"] = "The Silent Breach"
    seed: int = Field(1, ge=0)
    revision: int = Field(0, ge=0)
    turn: int = Field(1, gt=0)
    alert: Literal["YELLOW", "GREEN"] = "YELLOW"
    budget: int = Field(100, ge=0)
    compliance: int = Field(78, ge=0, le=100)
    player: PlayerState = PlayerState()
    divisions: tuple[DivisionState, ...] = tuple(
        DivisionState(name=n) for n in ("Blue", "Red", "Engineering", "GRC")
    )
    quarantined: bool = False
    qos: bool = False
    validated: bool = False
    completed: bool = False
    history: tuple[Event, ...] = ()


class Command(Record):
    command_id: str = Field(pattern=r"^[a-zA-Z0-9_-]{1,64}$")
    expected_revision: int = Field(ge=0)
    action: str = Field(min_length=1, max_length=64)
