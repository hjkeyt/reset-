"""Промокоды: диспетчеризация через словарь."""

from collections.abc import Callable

from delivery.errors import DeliveryError

VIP_MIN_COST = 1000


def _percent_off(rate: float) -> Callable[[float], float]:
    return lambda cost: cost - cost * rate


def _vip(cost: float) -> float:
    return cost - cost * 0.3 if cost > VIP_MIN_COST else cost


PROMOS: dict[str, Callable[[float], float]] = {
    "": lambda cost: cost,
    "SALE10": _percent_off(0.1),
    "SALE20": _percent_off(0.2),
    "VIP30": _vip,
}


def apply_promo(code: str, cost: float) -> float:
    try:
        return PROMOS[code](cost)
    except KeyError:
        raise DeliveryError("Ошибка: неверный промокод") from None
