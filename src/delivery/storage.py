"""Слой хранения: заказы в JSON-файле."""

import json
from pathlib import Path

from delivery.models import Order, OrderStatus


class JsonOrderRepository:
    def __init__(self, path: Path | str = "orders.json") -> None:
        self._path = Path(path)

    def load(self) -> list[Order]:
        try:
            with self._path.open(encoding="utf-8") as file:
                raw = json.load(file)
            return [Order(**{**item, "status": OrderStatus(item["status"])}) for item in raw]
        except (OSError, ValueError, TypeError, KeyError):
            return []

    def save(self, orders: list[Order]) -> None:
        data = [{**vars(order), "status": str(order.status)} for order in orders]
        with self._path.open("w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False)
