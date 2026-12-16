"""Тарифы доставки (паттерн Стратегия: каждый тариф сам знает свою цену и лимиты)."""

from dataclasses import dataclass

from delivery.errors import DeliveryError

HEAVY_WEIGHT_KG = 20
HEAVY_SURCHARGE_RATE = 0.1
LONG_DISTANCE_KM = 500
LONG_DISTANCE_SURCHARGE = 300
DOMESTIC_MAX_WEIGHT_KG = 30
ABSOLUTE_MAX_WEIGHT_KG = 100


@dataclass(frozen=True)
class Tariff:
    """Базовая стратегия расчёта: base + weight * per_kg + distance * per_km."""

    name: str
    base: float
    per_kg: float
    per_km: float
    max_weight: float | None = DOMESTIC_MAX_WEIGHT_KG
    max_distance: float | None = None
    long_distance_surcharge: bool = True

    def validate(self, weight: float, distance: float) -> None:
        if self.max_weight is not None and weight > self.max_weight:
            raise DeliveryError("Ошибка: превышен лимит веса для тарифа")
        if weight > ABSOLUTE_MAX_WEIGHT_KG:
            raise DeliveryError("Ошибка: превышен лимит веса")
        if self.max_distance is not None and distance > self.max_distance:
            raise DeliveryError(f"Ошибка: {self.name} только до {self.max_distance:g} км")

    def price(self, weight: float, distance: float) -> float:
        cost = self.base + weight * self.per_kg + distance * self.per_km
        if weight > HEAVY_WEIGHT_KG:
            cost = cost + cost * HEAVY_SURCHARGE_RATE
        if self.long_distance_surcharge and distance > LONG_DISTANCE_KM:
            cost = cost + LONG_DISTANCE_SURCHARGE
        return cost


TARIFFS: dict[str, Tariff] = {
    "standard": Tariff("standard", 100, 15, 8),
    "express": Tariff("express", 250, 25, 14),
    "economy": Tariff("economy", 60, 10, 5),
    "international": Tariff(
        "international",
        1500,
        90,
        3,
        max_weight=None,
        long_distance_surcharge=False,
    ),
    "same_day": Tariff(
        "same_day",
        400,
        30,
        20,
        max_distance=50,
        long_distance_surcharge=False,
    ),
}


def get_tariff(name: str) -> Tariff:
    try:
        return TARIFFS[name]
    except KeyError:
        raise DeliveryError("Ошибка: неизвестный тариф") from None
