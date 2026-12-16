"""Модульные тесты расчёта стоимости: тарифы, промокоды, граничные значения."""

import pytest

from delivery.errors import DeliveryError
from delivery.pricing import calculate_cost
from delivery.promo import apply_promo
from delivery.tariffs import get_tariff


def test_standard_basic_price_with_vat():
    # (100 + 5*15 + 100*8) = 975 -> * 1.2 = 1170
    assert calculate_cost(get_tariff("standard"), 5, 100, "", False) == 1170.0


def test_insurance_adds_two_percent_and_fixed_fee():
    base = 100 + 5 * 15 + 10 * 8
    expected = round((base + base * 0.02 + 50) * 1.2, 2)
    assert calculate_cost(get_tariff("standard"), 5, 10, "", True) == expected


@pytest.mark.parametrize(
    ("code", "cost", "expected"),
    [
        ("", 1000, 1000),
        ("SALE10", 1000, 900),
        ("SALE20", 1000, 800),
        ("VIP30", 2000, 1400),
    ],
)
def test_promo_codes(code, cost, expected):
    assert apply_promo(code, cost) == pytest.approx(expected)


def test_vip_promo_boundary_not_applied_at_exactly_1000():
    assert apply_promo("VIP30", 1000) == 1000
    assert apply_promo("VIP30", 1000.01) < 1000.01


def test_unknown_promo_raises():
    with pytest.raises(DeliveryError, match="неверный промокод"):
        apply_promo("HACK", 100)


@pytest.mark.parametrize(("weight", "surcharged"), [(20, False), (20.01, True)])
def test_heavy_surcharge_boundary_is_strictly_above_20kg(weight, surcharged):
    tariff = get_tariff("economy")
    plain = tariff.base + weight * tariff.per_kg + 10 * tariff.per_km
    price = tariff.price(weight, 10)
    assert (price > plain) is surcharged


@pytest.mark.parametrize(("distance", "surcharged"), [(500, False), (501, True)])
def test_long_distance_surcharge_boundary(distance, surcharged):
    tariff = get_tariff("standard")
    plain = tariff.base + 1 * tariff.per_kg + distance * tariff.per_km
    assert (tariff.price(1, distance) == plain + 300) is surcharged


def test_international_has_no_long_distance_surcharge():
    tariff = get_tariff("international")
    assert tariff.price(1, 5000) == 1500 + 90 + 5000 * 3


def test_unknown_tariff_raises():
    with pytest.raises(DeliveryError, match="неизвестный тариф"):
        get_tariff("teleport")


@pytest.mark.parametrize(
    ("tariff", "weight", "distance", "message"),
    [
        ("standard", 30.5, 10, "лимит веса для тарифа"),
        ("international", 100.5, 10, "лимит веса"),
        ("same_day", 5, 50.5, "только до 50 км"),
    ],
)
def test_tariff_limits_are_validated(tariff, weight, distance, message):
    with pytest.raises(DeliveryError, match=message):
        get_tariff(tariff).validate(weight, distance)


def test_limits_accept_boundary_values():
    get_tariff("standard").validate(30, 10)
    get_tariff("international").validate(100, 10)
    get_tariff("same_day").validate(5, 50)
