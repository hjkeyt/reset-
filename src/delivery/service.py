"""Бизнес-логика работы с заказами (без ввода-вывода)."""

from delivery.errors import DeliveryError
from delivery.models import Order, OrderStatus
from delivery.pricing import calculate_cost
from delivery.storage import JsonOrderRepository
from delivery.tariffs import get_tariff


class OrderService:
    def __init__(self, repository: JsonOrderRepository) -> None:
        self._repository = repository
        self._orders = repository.load()

    @property
    def orders(self) -> list[Order]:
        return list(self._orders)

    def create_order(
        self,
        name: str,
        weight: float,
        distance: float,
        tariff_name: str,
        promo: str,
        insured: bool,
    ) -> Order:
        tariff = get_tariff(tariff_name)
        cost = calculate_cost(tariff, weight, distance, promo, insured)
        next_id = max((o.id for o in self._orders), default=0) + 1
        order = Order(next_id, name, weight, distance, tariff_name, promo, insured, cost)
        self._orders.append(order)
        self._repository.save(self._orders)
        return order

    def revenue(self) -> tuple[float, int]:
        paid = [o for o in self._orders if o.status != OrderStatus.CANCELLED]
        return sum(o.cost for o in paid), len(paid)

    def cancel(self, order_id: int) -> Order:
        order = self._find(order_id)
        if order.status == OrderStatus.DELIVERED:
            raise DeliveryError("Нельзя отменить доставленный заказ")
        if order.status == OrderStatus.CANCELLED:
            raise DeliveryError("Заказ уже отменён")
        return self._set_status(order, OrderStatus.CANCELLED)

    def deliver(self, order_id: int) -> Order:
        order = self._find(order_id)
        if order.status == OrderStatus.CANCELLED:
            raise DeliveryError("Нельзя доставить отменённый заказ")
        if order.status == OrderStatus.DELIVERED:
            raise DeliveryError("Заказ уже доставлен")
        return self._set_status(order, OrderStatus.DELIVERED)

    def _find(self, order_id: int) -> Order:
        for order in self._orders:
            if order.id == order_id:
                return order
        raise DeliveryError("Заказ не найден")

    def _set_status(self, order: Order, status: OrderStatus) -> Order:
        order.status = status
        self._repository.save(self._orders)
        return order
