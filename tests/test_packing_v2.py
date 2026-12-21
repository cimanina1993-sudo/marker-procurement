"""Тесты расчётного ядра V2. Примеры из ТЗ (с. 5)."""
from api.core.packing_v2 import calculate


def test_repeat_a():
    """Повтор A: 11; 20; 90 → 2; 0; 180 (строгая экономия)."""
    r = calculate(11, 20, 90)
    assert r == {"ok": True, "boxes": 2, "units": 0, "total": 180}


def test_d():
    """D: 4; 25; 95 → 1; 0; 95."""
    r = calculate(4, 25, 95)
    assert r == {"ok": True, "boxes": 1, "units": 0, "total": 95}


def test_b_unchanged():
    """B: 12; 20; 90 → 2; 0; 180 (как в V1, полные коробки)."""
    r = calculate(12, 20, 90)
    assert r["boxes"] == 2 and r["units"] == 0 and r["total"] == 180


def test_c_unchanged():
    """C: 0; 20; 80 → отказ."""
    r = calculate(0, 20, 80)
    assert not r["ok"]


def test_strict_economy_required():
    """Граница: если экономия не строгая — не берём коробку."""
    # required=6, unit=15, box=90: total = 6*15 = 90, extra_box = 90
    # 90 < 90 — False, коробка не берётся
    r = calculate(6, 15, 90)
    assert r["ok"]
    assert r["total"] == 90