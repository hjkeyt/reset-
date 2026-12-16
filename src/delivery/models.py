"""Модели данных."""

from dataclasses import dataclass
from enum import StrEnum


class OrderStatus(StrEnum):
    NEW = "new"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"


@dataclass
class Order:
    id: int
    name: str
    weight: float
    distance: float
    tariff: str
    promo: str
    insured: bool
    cost: float
    status: OrderStatus = OrderStatus.NEW
