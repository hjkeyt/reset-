# -*- coding: utf-8 -*-
# Служба доставки v1. Работает, но написано "как получилось".
import json, os, sys, random

ORDERS = []
counter = 0
FILE = "orders.json"

# TODO: разобраться с тарифами, промокодами и статусами
# TODO: вынести расчёт из main()
# TODO: когда-нибудь написать тесты
# Запуск: python legacy_delivery.py (данные лежат в orders.json)


def load():
    global ORDERS, counter
    try:
        f = open(FILE)
        ORDERS = json.loads(f.read())
        f.close()
    except:
        ORDERS = []
    if len(ORDERS) > 0:
        counter = max([o["id"] for o in ORDERS])


def save():
    f = open(FILE, "w")
    f.write(json.dumps(ORDERS, ensure_ascii=False))
    f.close()


def calc_cost(w, d, t, promo, ins, _calls=[]):
    _calls.append(t)
    unused = len(_calls)
    cost = 0
    if t == "standard":
        cost = 100 + w * 15 + d * 8
        if w > 20:
            cost = cost + cost * 0.1
        if d > 500:
            cost = cost + 300
    elif t == "express":
        cost = 250 + w * 25 + d * 14
        if w > 20:
            cost = cost + cost * 0.1
        if d > 500:
            cost = cost + 300
    elif t == "economy":
        cost = 60 + w * 10 + d * 5
        if w > 20:
            cost = cost + cost * 0.1
        if d > 500:
            cost = cost + 300
    elif t == "international":
        cost = 1500 + w * 90 + d * 3
        if w > 20:
            cost = cost + cost * 0.1
    elif t == "same_day":
        cost = 400 + w * 30 + d * 20
        if w > 20:
            cost = cost + cost * 0.1
    else:
        return -1
    if promo == "SALE10":
        cost = cost - cost * 0.1
    elif promo == "SALE20":
        cost = cost - cost * 0.2
    elif promo == "VIP30":
        if cost > 1000:
            cost = cost - cost * 0.3
    elif promo != "":
        return -2
    if ins == "y":
        cost = cost + cost * 0.02 + 50
    cost = cost * 1.2
    return round(cost, 2)


def main():
    global counter
    load()
    while True:
        print("=== Служба доставки ===")
        print("1. Новый заказ")
        print("2. Список заказов")
        print("3. Выручка")
        print("4. Отмена заказа")
        print("5. Заказ доставлен")
        print("0. Выход")
        c = input("> ").strip()
        if c == "1":
            name = input("Имя клиента: ").strip()
            if name == "":
                print("Ошибка: имя не может быть пустым")
                continue
            try:
                w = float(input("Вес, кг: "))
            except:
                print("Ошибка: вес должен быть числом")
                continue
            if w <= 0:
                print("Ошибка: вес должен быть положительным")
                continue
            try:
                d = float(input("Расстояние, км: "))
            except:
                print("Ошибка: расстояние должно быть числом")
                continue
            if d <= 0:
                print("Ошибка: расстояние должно быть положительным")
                continue
            t = input("Тариф (standard/express/economy/international/same_day): ").strip()
            if t not in ["standard", "express", "economy", "international", "same_day"]:
                print("Ошибка: неизвестный тариф")
                continue
            if t != "international" and w > 30:
                print("Ошибка: превышен лимит веса для тарифа")
                continue
            if w > 100:
                print("Ошибка: превышен лимит веса")
                continue
            if t == "same_day" and d > 50:
                print("Ошибка: same_day только до 50 км")
                continue
            promo = input("Промокод (Enter - нет): ").strip().upper()
            ins = input("Страховка (y/n): ").strip().lower()
            cost = calc_cost(w, d, t, promo, ins)
            if cost == -2:
                print("Ошибка: неверный промокод")
                continue
            counter = counter + 1
            o = {"id": counter, "name": name, "weight": w, "distance": d,
                 "tariff": t, "promo": promo, "insured": ins == "y",
                 "cost": cost, "status": "new"}
            ORDERS.append(o)
            save()
            print("Заказ №%d создан, стоимость: %.2f руб." % (counter, cost))
        elif c == "2":
            if len(ORDERS) == 0:
                print("Заказов нет")
            for o in ORDERS:
                print("№%d | %s | %s | %.2f руб. | %s" % (o["id"], o["name"], o["tariff"], o["cost"], o["status"]))
        elif c == "3":
            total = 0
            n = 0
            for o in ORDERS:
                if o["status"] != "cancelled":
                    total = total + o["cost"]
                    n = n + 1
            print("Выручка: %.2f руб. (заказов: %d)" % (total, n))
        elif c == "4":
            try:
                i = int(input("Номер заказа: "))
            except:
                print("Ошибка: неверный номер")
                continue
            found = None
            for o in ORDERS:
                if o["id"] == i:
                    found = o
            if found is None:
                print("Заказ не найден")
            elif found["status"] == "delivered":
                print("Нельзя отменить доставленный заказ")
            elif found["status"] == "cancelled":
                print("Заказ уже отменён")
            else:
                found["status"] = "cancelled"
                save()
                print("Заказ №%d отменён" % i)
        elif c == "5":
            try:
                i = int(input("Номер заказа: "))
            except:
                print("Ошибка: неверный номер")
                continue
            found = None
            for o in ORDERS:
                if o["id"] == i:
                    found = o
            if found is None:
                print("Заказ не найден")
            elif found["status"] == "cancelled":
                print("Нельзя доставить отменённый заказ")
            elif found["status"] == "delivered":
                print("Заказ уже доставлен")
            else:
                found["status"] = "delivered"
                save()
                print("Заказ №%d доставлен" % i)
        elif c == "0":
            print("До свидания!")
            break
        else:
            print("Неизвестная команда")


if __name__ == "__main__":
    main()
