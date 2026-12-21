"""Изолированное правило расчёта упаковки V1.

Не обращается к БД, не открывает окна, не меняет входные коллекции.
Соответствует Ф-04 ТЗ варианта 18.
"""

BOX_SIZE = 6


def calculate(required: int, unit_price: int, box_price: int) -> dict:
    """Рассчитать состав заказа для требуемого количества маркеров.

    Вход:
        required   — требуемое количество, целое, > 0
        unit_price — цена штуки, целое, > 0
        box_price  — цена коробки (6 шт.), целое, > 0

    Выход:
        {"ok": True, "boxes": int, "units": int, "total": int}
        или {"ok": False, "error": str}
    """
    if not isinstance(required, int) or isinstance(required, bool) or required <= 0:
        return {"ok": False, "error": "Проверьте заказ: количество должно быть > 0"}
    if not isinstance(unit_price, int) or isinstance(unit_price, bool) or unit_price <= 0:
        return {"ok": False, "error": "Проверьте заказ: цена штуки должна быть > 0"}
    if not isinstance(box_price, int) or isinstance(box_price, bool) or box_price <= 0:
        return {"ok": False, "error": "Проверьте заказ: цена коробки должна быть > 0"}

    boxes = required // BOX_SIZE
    units = required % BOX_SIZE
    total = boxes * box_price + units * unit_price

    return {"ok": True, "boxes": boxes, "units": units, "total": total}