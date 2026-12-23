from dataclasses import dataclass
from enum import Enum
from typing import Iterable, Iterator, TypeVar


class DeliveryStatus(str, Enum):
    CREATED = "CREATED"
    ASSIGNED = "ASSIGNED"
    PICKED_UP = "PICKED_UP"
    IN_TRANSIT = "IN_TRANSIT"
    OUT_FOR_DELIVERY = "OUT_FOR_DELIVERY"
    DELIVERED = "DELIVERED"
    CANCELLED = "CANCELLED"


class LogisticsError(Exception):
    """Base exception for logistics business-rule errors."""


class InvalidStatusTransition(LogisticsError):
    """Raised when an order is moved through an unsupported status."""


class PartnerUnavailable(LogisticsError):
    """Raised when no eligible delivery partner can be assigned."""


@dataclass(frozen=True)
class ETAInput:
    weight_kg: float
    priority: int


@dataclass(frozen=True)
class ETAResult:
    minutes: int
    reason: str


def calculate_eta(data: ETAInput) -> ETAResult:
    """Return a simple deterministic ETA estimate for demonstration purposes."""
    if data.weight_kg <= 0:
        raise ValueError("Weight must be positive")
    if data.priority not in (1, 2, 3):
        raise ValueError("Priority must be 1, 2 or 3")

    base_minutes = 30 + int(data.weight_kg * 2)
    priority_adjustment = {1: 0, 2: 5, 3: 10}[data.priority]
    return ETAResult(
        minutes=max(10, base_minutes - priority_adjustment),
        reason="weight + priority heuristic",
    )


TRANSITIONS = {
    DeliveryStatus.CREATED.value: {
        DeliveryStatus.ASSIGNED.value,
        DeliveryStatus.CANCELLED.value,
    },
    DeliveryStatus.ASSIGNED.value: {
        DeliveryStatus.PICKED_UP.value,
        DeliveryStatus.CANCELLED.value,
    },
    DeliveryStatus.PICKED_UP.value: {
        DeliveryStatus.IN_TRANSIT.value,
        DeliveryStatus.CANCELLED.value,
    },
    DeliveryStatus.IN_TRANSIT.value: {
        DeliveryStatus.OUT_FOR_DELIVERY.value,
        DeliveryStatus.CANCELLED.value,
    },
    DeliveryStatus.OUT_FOR_DELIVERY.value: {
        DeliveryStatus.DELIVERED.value,
        DeliveryStatus.CANCELLED.value,
    },
    DeliveryStatus.DELIVERED.value: set(),
    DeliveryStatus.CANCELLED.value: set(),
}


def validate_transition(old: str, new: str) -> None:
    """Raise InvalidStatusTransition unless the requested transition is allowed."""
    if new not in TRANSITIONS.get(old, set()):
        raise InvalidStatusTransition(f"Cannot change {old} -> {new}")


T = TypeVar("T")


def chunked(items: Iterable[T], size: int) -> Iterator[list[T]]:
    """Yield an iterable in lists containing at most size items."""
    if size <= 0:
        raise ValueError("Chunk size must be greater than zero")

    batch: list[T] = []
    for item in items:
        batch.append(item)
        if len(batch) == size:
            yield batch
            batch = []

    if batch:
        yield batch
