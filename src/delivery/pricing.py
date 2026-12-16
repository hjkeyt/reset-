"""Расчёт итоговой стоимости заказа."""

from delivery.promo import apply_promo
from delivery.tariffs import Tariff

INSURANCE_RATE = 0.02
INSURANCE_FEE = 50
VAT_MULTIPLIER = 1.2


def calculate_cost(
    tariff: Tariff, weight: float, distance: float, promo: str, insured: bool
) -> float:
    cost = tariff.price(weight, distance)
    cost = apply_promo(promo, cost)
    if insured:
        cost = cost + cost * INSURANCE_RATE + INSURANCE_FEE
    return round(cost * VAT_MULTIPLIER, 2)
