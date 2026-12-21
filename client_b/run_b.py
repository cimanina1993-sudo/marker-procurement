"""Клиент B — План закупок. V2.

Роль: снабженец, заведующий хозяйством.
Действия: сводная потребность, подтверждение закупки, приёмка по факту, диагностика.
"""
import uuid
import tkinter as tk
from tkinter import ttk, messagebox

import httpx

API = "http://localhost:8000"


def aggregate():
    tree.delete(*tree.get_children())
    try:
        r = httpx.get(f"{API}/procurement/aggregate", timeout=10)
        for item in r.json()["items"]:
            tree.insert("", "end", values=(item["sku"], item["total_qty"], item["cnt"]))
    except Exception as e:
        messagebox.showerror("Сеть", str(e))


def confirm():
    code = entry_order.get().strip()
    if not code:
        messagebox.showerror("Ошибка", "Укажите код заказа")
        return
    payload = {
        "command_id": str(uuid.uuid4()),
        "author": "procurement_manager",
        "order_code": code,
    }
    try:
        r = httpx.post(f"{API}/procurement/confirm", json=payload, timeout=10)
    except Exception as e:
        messagebox.showerror("Сеть", str(e))
        return
    if r.status_code == 200:
        data = r.json()
        messagebox.showinfo(
            "Готово",
            f"Заказ {data['orderCode']} подтверждён, сумма {data['total_amount']} руб.",
        )
        aggregate()
    else:
        messagebox.showerror("Отказ", r.text)


def receive():
    """Приёмка по факту (Ф-06)."""
    sku = entry_recv_sku.get().strip()
    try:
        qty = int(entry_recv_qty.get())
        dmg = int(entry_recv_dmg.get() or 0)
    except ValueError:
        messagebox.showerror("Ошибка", "Количество должно быть числом")
        return
    if not sku or qty <= 0:
        messagebox.showerror("Ошибка", "Заполните артикул и количество")
        return

    payload = {
        "command_id": str(uuid.uuid4()),
        "author": "procurement_manager",
        "delivery_number": f"D-{uuid.uuid4().hex[:6]}",
        "sku": sku,
        "received_qty": qty,
        "damaged_qty": dmg,
    }
    try:
        r = httpx.post(f"{API}/warehouse/receive", json=payload, timeout=10)
    except Exception as e:
        messagebox.showerror("Сеть", str(e))
        return
    if r.status_code == 200:
        data = r.json()
        issued_text = ", ".join(f"{i['request']}:{i['qty']}" for i in data["issued"]) or "—"
        messagebox.showinfo(
            "Готово",
            f"Принято {data['received']}, брак {data['damaged']}, "
            f"выдано: {issued_text}, свободный запас: {data['free_stock_added']}",
        )
        aggregate()
    else:
        messagebox.showerror("Отказ", r.text)


def check_health():
    try:
        r = httpx.get(f"{API}/health", timeout=5)
        d = r.json()
        label_health.config(text=f"Сервис: {d['status']} (схема {d['schema_version']})")
    except Exception:
        label_health.config(text="Сервис: НЕДОСТУПЕН")


root = tk.Tk()
root.title("B — План закупок")
root.geometry("850x650")

ttk.Label(root, text="Сводная потребность", font=("TkDefaultFont", 12, "bold")).pack(pady=5)

tree = ttk.Treeview(root, columns=("sku", "qty", "cnt"), show="headings")
for c, t in [("sku", "Артикул"), ("qty", "Всего шт."), ("cnt", "Заявок")]:
    tree.heading(c, text=t)
    tree.column(c, width=150)
tree.pack(fill="both", expand=True, padx=10, pady=5)

frame = ttk.LabelFrame(root, text="Подтверждение закупки")
frame.pack(fill="x", padx=10, pady=5)
ttk.Label(frame, text="Код заказа:").grid(row=0, column=0, padx=5, pady=3)
entry_order = ttk.Entry(frame)
entry_order.grid(row=0, column=1, padx=5, pady=3)
ttk.Button(frame, text="Подтвердить", command=confirm).grid(row=0, column=2, padx=5, pady=3)

ttk.Button(root, text="Обновить свод", command=aggregate).pack(pady=5)

recv_frame = ttk.LabelFrame(root, text="Приёмка по факту (Ф-06)")
recv_frame.pack(fill="x", padx=10, pady=5)
ttk.Label(recv_frame, text="Артикул:").grid(row=0, column=0)
entry_recv_sku = ttk.Entry(recv_frame)
entry_recv_sku.grid(row=0, column=1)
ttk.Label(recv_frame, text="Принято:").grid(row=0, column=2)
entry_recv_qty = ttk.Entry(recv_frame)
entry_recv_qty.grid(row=0, column=3)
ttk.Label(recv_frame, text="Брак:").grid(row=0, column=4)
entry_recv_dmg = ttk.Entry(recv_frame)
entry_recv_dmg.grid(row=0, column=5)
ttk.Button(recv_frame, text="Принять", command=receive).grid(row=0, column=6, padx=5)

diag = ttk.LabelFrame(root, text="Панель диагностики")
diag.pack(fill="x", padx=10, pady=5)
label_health = ttk.Label(diag, text="Сервис: не проверен")
label_health.pack(padx=5, pady=3)
ttk.Button(diag, text="Проверить", command=check_health).pack(padx=5, pady=3)

aggregate()
check_health()
root.mainloop()