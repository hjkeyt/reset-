"""Общие настройки и фикстуры тестов."""

import pytest

from delivery.service import OrderService
from delivery.storage import JsonOrderRepository


@pytest.fixture
def repo(tmp_path):
    return JsonOrderRepository(tmp_path / "orders.json")


@pytest.fixture
def service(repo):
    return OrderService(repo)
