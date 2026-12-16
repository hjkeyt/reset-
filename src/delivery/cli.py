"""Консольный интерфейс: весь ввод-вывод только здесь."""

from collections.abc import Callable

from delivery.errors import DeliveryError
from delivery.service import OrderService
from delivery.storage import JsonOrderRepository
from delivery.tariffs import get_tariff

MENU = (
    "=== Служба доставки ===\n"
    "1. Новый заказ\n"
    "2. Список заказов\n"
    "3. Выручка\n"
    "4. Отмена заказа\n"
    "5. Заказ доставлен\n"
    "0. Выход"
)
TARIFF_PROMPT = "Тариф (standard/express/economy/international/same_day): "

InputFn = Callable[[str], str]
PrintFn = Callable[[str], None]


def parse_positive(text: str, label: str) -> float:
    try:
        value = float(text)
    except ValueError:
        raise DeliveryError(f"Ошибка: {label} быть числом") from None
    if value <= 0:
        raise DeliveryError(f"Ошибка: {label} быть положительным")
    return value


def parse_order_id(text: str) -> int:
    try:
        return int(text)
    except ValueError:
        raise DeliveryError("Ошибка: неверный номер") from None


class Cli:
    def __init__(self, service: OrderService, read: InputFn, write: PrintFn) -> None:
        self._service = service
        self._read = read
        self._write = write

    def run(self) -> None:
        handlers = {
            "1": self._new_order,
            "2": self._list_orders,
            "3": self._revenue,
            "4": self._cancel,
            "5": self._deliver,
        }
        while True:
            self._write(MENU)
            choice = self._read("> ").strip()
            if choice == "0":
                self._write("До свидания!")
                return
            handler = handlers.get(choice)
            if handler is None:
                self._write("Неизвестная команда")
                continue
            try:
                handler()
            except DeliveryError as error:
                self._write(str(error))

    def _new_order(self) -> None:
        name = self._read("Имя клиента: ").strip()
        if not name:
            raise DeliveryError("Ошибка: имя не может быть пустым")
        weight = parse_positive(self._read("Вес, кг: "), "вес должен")
        distance = parse_positive(self._read("Расстояние, км: "), "расстояние должно")
        tariff_name = self._read(TARIFF_PROMPT).strip()
        get_tariff(tariff_name).validate(weight, distance)
        promo = self._read("Промокод (Enter - нет): ").strip().upper()
        insured = self._read("Страховка (y/n): ").strip().lower() == "y"
        order = self._service.create_order(name, weight, distance, tariff_name, promo, insured)
        self._write(f"Заказ №{order.id} создан, стоимость: {order.cost:.2f} руб.")

    def _list_orders(self) -> None:
        orders = self._service.orders
        if not orders:
            self._write("Заказов нет")
        for o in orders:
            self._write(f"№{o.id} | {o.name} | {o.tariff} | {o.cost:.2f} руб. | {o.status}")

    def _revenue(self) -> None:
        total, count = self._service.revenue()
        self._write(f"Выручка: {total:.2f} руб. (заказов: {count})")

    def _cancel(self) -> None:
        order = self._service.cancel(parse_order_id(self._read("Номер заказа: ")))
        self._write(f"Заказ №{order.id} отменён")

    def _deliver(self) -> None:
        order = self._service.deliver(parse_order_id(self._read("Номер заказа: ")))
        self._write(f"Заказ №{order.id} доставлен")


def main() -> None:
    service = OrderService(JsonOrderRepository("orders.json"))
    Cli(service, input, print).run()
