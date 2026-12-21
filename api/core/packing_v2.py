"""Изолированное правило расчёта упаковки V2 (Ф-05).

Отличие от V1: при ненулевом остатке сравниваем стоимость
отдельных маркеров и ещё одной коробки. Берём лишние
только при строгой экономии (extra_box_total < total).
"""
from api.core.packing_v1 import BOX_SIZE


def calculate(required: int, unit_price: int, box_price: int) -> dict:
    if not isinstance(required, int) or isinstance(required, bool) or required <= 0:
        return {"ok": False, "error": "Проверьте заказ: количество должно быть > 0"}
    if not isinstance(unit_price, int) or isinstance(unit_price, bool) or unit_price <= 0:
        return {"ok": False, "error": "Проверьте заказ: цена штуки должна быть > 0"}
    if not isinstance(box_price, int) or isinstance(box_price, bool) or box_price <= 0:
        return {"ok": False, "error": "Проверьте заказ: цена коробки должна быть > 0"}

    boxes = required // BOX_SIZE
    units = required % BOX_SIZE
    total = boxes * box_price + units * unit_price

    if units > 0:
        extra_box_total = (boxes + 1) * box_price
        if extra_box_total < total:  # строгая экономия
            boxes += 1
            units = 0
            total = extra_box_total

    return {"ok": True, "boxes": boxes, "units": units, "total": total}