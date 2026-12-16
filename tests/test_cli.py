"""Тесты консольного слоя через подмену input/print (без subprocess)."""

from delivery.cli import Cli


def run_script(service, lines):
    inputs = iter(lines)
    output = []
    Cli(service, lambda _prompt: next(inputs), output.append).run()
    return output


def test_full_order_flow_in_memory(service):
    out = run_script(
        service,
        ["1", "Иван", "5", "100", "standard", "", "n", "2", "3", "0"],
    )
    assert "Заказ №1 создан, стоимость: 1170.00 руб." in out
    assert "№1 | Иван | standard | 1170.00 руб. | new" in out
    assert "Выручка: 1170.00 руб. (заказов: 1)" in out
    assert out[-1] == "До свидания!"


def test_unknown_command_and_error_are_reported(service):
    out = run_script(service, ["9", "1", "", "0"])
    assert "Неизвестная команда" in out
    assert "Ошибка: имя не может быть пустым" in out
