"""Модульные тесты сервиса заказов и хранилища (без консоли)."""

import json

import pytest

from delivery.cli import parse_order_id, parse_positive
from delivery.errors import DeliveryError
from delivery.models import OrderStatus
from delivery.service import OrderService


def make(service, name="Иван", tariff="standard", promo=""):
    return service.create_order(name, 5, 100, tariff, promo, False)


def test_create_order_assigns_incremental_ids_and_cost(service):
    first, second = make(service), make(service)
    assert (first.id, second.id) == (1, 2)
    assert first.cost == 1170.0
    assert first.status is OrderStatus.NEW


def test_create_order_with_bad_promo_does_not_save(service):
    with pytest.raises(DeliveryError):
        make(service, promo="NOPE")
    assert service.orders == []


def test_orders_are_persisted_and_reloaded(repo):
    OrderService(repo).create_order("Анна", 2, 10, "economy", "", True)
    reloaded = OrderService(repo).orders
    assert len(reloaded) == 1
    assert reloaded[0].name == "Анна"
    assert reloaded[0].insured is True


def test_storage_format_is_compatible_with_v1(repo, tmp_path):
    make(OrderService(repo))
    data = json.loads((tmp_path / "orders.json").read_text(encoding="utf-8"))
    assert data[0]["status"] == "new"
    assert set(data[0]) == {
        "id",
        "name",
        "weight",
        "distance",
        "tariff",
        "promo",
        "insured",
        "cost",
        "status",
    }


def test_broken_storage_file_yields_empty_list(tmp_path):
    (tmp_path / "orders.json").write_text("{not json", encoding="utf-8")
    from delivery.storage import JsonOrderRepository

    assert OrderService(JsonOrderRepository(tmp_path / "orders.json")).orders == []


def test_cancel_and_deliver_state_machine(service):
    a, b = make(service), make(service)
    service.cancel(a.id)
    service.deliver(b.id)
    with pytest.raises(DeliveryError, match="уже отменён"):
        service.cancel(a.id)
    with pytest.raises(DeliveryError, match="Нельзя доставить"):
        service.deliver(a.id)
    with pytest.raises(DeliveryError, match="Нельзя отменить"):
        service.cancel(b.id)
    with pytest.raises(DeliveryError, match="уже доставлен"):
        service.deliver(b.id)


def test_unknown_order_id(service):
    with pytest.raises(DeliveryError, match="не найден"):
        service.cancel(42)


def test_revenue_ignores_cancelled_orders(service):
    a, _ = make(service), make(service)
    service.cancel(a.id)
    assert service.revenue() == (1170.0, 1)


def test_revenue_empty(service):
    assert service.revenue() == (0, 0)


@pytest.mark.parametrize("text", ["abc", "", "0", "-3"])
def test_parse_positive_rejects_bad_input(text):
    with pytest.raises(DeliveryError):
        parse_positive(text, "вес должен")


def test_parse_positive_accepts_float():
    assert parse_positive("2.5", "вес должен") == 2.5


def test_parse_order_id():
    assert parse_order_id("7") == 7
    with pytest.raises(DeliveryError, match="неверный номер"):
        parse_order_id("x")
