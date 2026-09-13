import pytest
from orders.domain import ETAInput,calculate_eta,validate_transition,InvalidStatusTransition,chunked
def test_eta():
    assert calculate_eta(ETAInput(5,1)).minutes==40
def test_invalid_transition():
    with pytest.raises(InvalidStatusTransition): validate_transition("CREATED","DELIVERED")
def test_generator():
    assert list(chunked([1,2,3,4,5],2))==[[1,2],[3,4],[5]]
