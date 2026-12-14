"""Розрахунок вартості замовлення."""

BULK_QUANTITY = 10
BULK_DISCOUNT = 0.05

LOW_DISCOUNT_THRESHOLD = 500
HIGH_DISCOUNT_THRESHOLD = 1000

CUSTOMER_DISCOUNTS = {
    "regular": (0.05, 0.10),
    "vip": (0.10, 0.15),
    "staff": (0.15, 0.20),
}

WELCOME_DISCOUNT = 0.05
SPRING_THRESHOLD = 300
SPRING_DISCOUNT = 50

DELIVERY_THRESHOLD = 800
FREE_DELIVERY = 0
NATIONAL_DELIVERY = 60
INTERNATIONAL_DELIVERY = 150
DISCOUNTED_INTERNATIONAL_DELIVERY = 100


def _calculate_subtotal(items):
    total = 0

    for item in items:
        if item["quantity"] <= 0:
            continue

        if item["price"] <= 0:
            continue

        line = item["price"] * item["quantity"]

        if item["quantity"] >= BULK_QUANTITY:
            line = line - line * BULK_DISCOUNT

        total += line

    return total


def _apply_customer_discount(total, customer_type):
    discounts = CUSTOMER_DISCOUNTS.get(customer_type)

    if discounts is None:
        return total

    low_discount, high_discount = discounts

    if total > HIGH_DISCOUNT_THRESHOLD:
        return total - total * high_discount

    if total > LOW_DISCOUNT_THRESHOLD:
        return total - total * low_discount

    return total


def _apply_promo(total, promo_code):
    if promo_code == "WELCOME":
        total = total - total * WELCOME_DISCOUNT

    if promo_code == "SPRING" and total > SPRING_THRESHOLD:
        total = total - SPRING_DISCOUNT

    return total


def _calculate_delivery(total, region):
    if region == "local":
        return FREE_DELIVERY

    if region == "national":
        if total > DELIVERY_THRESHOLD:
            return FREE_DELIVERY
        return NATIONAL_DELIVERY

    if total > DELIVERY_THRESHOLD:
        return DISCOUNTED_INTERNATIONAL_DELIVERY

    return INTERNATIONAL_DELIVERY


def calculate_order_total(items, customer_type, promo_code, region):
    total = _calculate_subtotal(items)
    total = _apply_customer_discount(total, customer_type)
    total = _apply_promo(total, promo_code)
    total += _calculate_delivery(total, region)

    return round(max(total, 0), 2)
