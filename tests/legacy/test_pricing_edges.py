"""Перевірка граничних випадків розрахунку вартості."""

import pytest

from legacy.pricing import calculate_order_total


def test_empty_order():
    assert calculate_order_total([], "regular", None, "local") == 0.0


@pytest.mark.parametrize("quantity", [0, -2])
def test_nonpositive_quantity_is_ignored(quantity):
    items = [
        {"price": 100, "quantity": 1},
        {"price": 200, "quantity": quantity},
    ]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


@pytest.mark.parametrize("price", [0, -100])
def test_nonpositive_price_is_ignored(price):
    items = [
        {"price": 100, "quantity": 1},
        {"price": price, "quantity": 3},
    ]

    assert calculate_order_total(items, "regular", None, "local") == 100.0


def test_single_item():
    items = [{"price": 125, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 125.0


@pytest.mark.parametrize(
    "quantity,expected",
    [
        (9, 180.0),
        (10, 190.0),
        (11, 209.0),
    ],
)
def test_bulk_discount_boundary(quantity, expected):
    items = [{"price": 20, "quantity": quantity}]

    assert calculate_order_total(items, "regular", None, "local") == expected


@pytest.mark.parametrize(
    "customer_type,price,expected",
    [
        ("regular", 500, 500.0),
        ("regular", 501, 475.95),
        ("regular", 1000, 950.0),
        ("regular", 1001, 900.90),
        ("vip", 500, 500.0),
        ("vip", 501, 450.90),
        ("vip", 1000, 900.0),
        ("vip", 1001, 850.85),
        ("staff", 500, 500.0),
        ("staff", 501, 425.85),
        ("staff", 1000, 850.0),
        ("staff", 1001, 800.80),
        ("guest", 1200, 1200.0),
    ],
)
def test_customer_discount_boundaries(customer_type, price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, customer_type, None, "local") == expected


@pytest.mark.parametrize(
    "promo_code,price,expected",
    [
        ("WELCOME", 400, 380.0),
        ("SPRING", 299, 299.0),
        ("SPRING", 300, 300.0),
        ("SPRING", 301, 251.0),
        ("UNKNOWN", 400, 400.0),
        (None, 400, 400.0),
    ],
)
def test_promo_codes(promo_code, price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, "regular", promo_code, "local") == expected


@pytest.mark.parametrize(
    "region,price,expected",
    [
        ("local", 800, 800.0),
        ("national", 799, 859.0),
        ("national", 800, 860.0),
        ("national", 801, 801.0),
        ("international", 799, 949.0),
        ("international", 800, 950.0),
        ("international", 801, 901.0),
    ],
)
def test_delivery_boundaries(region, price, expected):
    items = [{"price": price, "quantity": 1}]

    assert calculate_order_total(items, "guest", None, region) == expected


def test_delivery_is_calculated_after_discounts():
    items = [{"price": 860, "quantity": 1}]

    assert calculate_order_total(items, "regular", "WELCOME", "national") == 836.15


def test_spring_applies_after_customer_discount():
    items = [{"price": 850, "quantity": 1}]

    assert calculate_order_total(items, "regular", "SPRING", "national") == 817.50


def test_total_is_rounded_to_two_decimal_places():
    items = [{"price": 12.3456, "quantity": 1}]

    assert calculate_order_total(items, "regular", None, "local") == 12.35
