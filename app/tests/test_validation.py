import pytest

from src.validation import validate_price


@pytest.mark.parametrize("price", [0, 1, 19.99])
def test_validate_price_accepts_non_negative_numbers(price):
    assert validate_price(price)


@pytest.mark.parametrize("price", [-0.01, "10", None, True, float("nan"), float("inf")])
def test_validate_price_rejects_invalid_values(price):
    assert not validate_price(price)
