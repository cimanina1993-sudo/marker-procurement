"""Тесты расчётного ядра V1. Примеры A, B, C из ТЗ (с. 4)."""
from api.core.packing_v1 import calculate


def test_a():
    """A: 11; 20; 90 → коробок 1, штучно 5, 190 руб."""
    r = calculate(11, 20, 90)
    assert r["ok"] is True
    assert r["boxes"] == 1
    assert r["units"] == 5
    assert r["total"] == 190


def test_b():
    """B: 12; 20; 90 → коробок 2, штучно 0, 180 руб."""
    r = calculate(12, 20, 90)
    assert r["ok"] is True
    assert r["boxes"] == 2
    assert r["units"] == 0
    assert r["total"] == 180


def test_c():
    """C: 0; 20; 80 → отказ «Проверьте заказ»."""
    r = calculate(0, 20, 80)
    assert r["ok"] is False
    assert "Проверьте заказ" in r["error"]