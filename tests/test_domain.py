import pytest

from orders.domain import (
    ETAInput,
    InvalidStatusTransition,
    calculate_eta,
    chunked,
    validate_transition,
)


def test_eta_for_standard_priority():
    assert calculate_eta(ETAInput(5, 1)).minutes == 40


@pytest.mark.parametrize(
    ("weight", "priority", "expected"),
    [(5, 2, 35), (5, 3, 30), (1, 3, 22)],
)
def test_eta_priority_adjustment(weight, priority, expected):
    assert calculate_eta(ETAInput(weight, priority)).minutes == expected


@pytest.mark.parametrize(
    "data",
    [ETAInput(0, 1), ETAInput(-1, 1), ETAInput(5, 0), ETAInput(5, 4)],
)
def test_eta_rejects_invalid_inputs(data):
    with pytest.raises(ValueError):
        calculate_eta(data)


def test_valid_status_transition():
    assert validate_transition("CREATED", "ASSIGNED") is None


@pytest.mark.parametrize(
    ("old_status", "new_status"),
    [
        ("CREATED", "DELIVERED"),
        ("DELIVERED", "CANCELLED"),
        ("CANCELLED", "ASSIGNED"),
        ("UNKNOWN", "ASSIGNED"),
    ],
)
def test_invalid_transition(old_status, new_status):
    with pytest.raises(InvalidStatusTransition):
        validate_transition(old_status, new_status)


def test_generator_chunks_items():
    assert list(chunked([1, 2, 3, 4, 5], 2)) == [[1, 2], [3, 4], [5]]


def test_chunked_accepts_empty_iterable():
    assert list(chunked([], 3)) == []


@pytest.mark.parametrize("size", [0, -1])
def test_chunked_rejects_non_positive_size(size):
    with pytest.raises(ValueError, match="greater than zero"):
        list(chunked([1, 2], size))
