"""Клиент A — Заявки учебных кабинетов. V1.

Роль: ответственный за кабинет.
Действия: создать заявку, увидеть список.
"""
import uuid
import tkinter as tk
from tkinter import ttk, messagebox

import httpx

API = "http://localhost:8000"


def submit():
    """Отправить заявку в API."""
    request_number = entry_number.get().strip()
    room = entry_room.get().strip()
    sku = entry_sku.get().strip()
    try:
        qty = int(entry_qty.get())
    except ValueError:
        messagebox.showerror("Ошибка", "Количество должно быть числом")
        return

    if not all([request_number, room, sku]) or qty <= 0:
        messagebox.showerror("Ошибка", "Заполните все поля корректно (qty > 0)")
        return

    payload = {
        "command_id": str(uuid.uuid4()),
        "author": "room_manager_1",
        "room_code": room,
        "request_number": request_number,
        "priority": 1,
        "positions": [{"sku": sku, "qty": qty}],
    }
    try:
        r = httpx.post(f"{API}/cases", json=payload, timeout=10)
    except Exception as e:
        messagebox.showerror("Сеть", f"API недоступен: {e}")
        return

    if r.status_code == 200:
        data = r.json()
        messagebox.showinfo(
            "Готово",
            f"Заявка {data['caseId']} создана (версия {data['version']}, состояние {data['state']})",
        )
        refresh()
    else:
        messagebox.showerror("Отказ", r.text)


def refresh():
    """Перечитать список заявок из API."""
    tree.delete(*tree.get_children())
    try:
        r = httpx.get(f"{API}/cases", timeout=10)
        for item in r.json()["items"]:
            tree.insert(
                "", "end",
                values=(
                    item["request_number"], item["room_code"], item["sku"],
                    item["qty"], item["status"],
                ),
            )
    except Exception as e:
        messagebox.showerror("Сеть", str(e))


# === GUI ===
root = tk.Tk()
root.title("A — Заявки учебных кабинетов")
root.geometry("700x500")

frame = ttk.LabelFrame(root, text="Новая заявка")
frame.pack(fill="x", padx=10, pady=10)

ttk.Label(frame, text="Номер заявки:").grid(row=0, column=0, sticky="w", padx=5, pady=3)
entry_number = ttk.Entry(frame)
entry_number.grid(row=0, column=1, padx=5, pady=3)

ttk.Label(frame, text="Кабинет:").grid(row=1, column=0, sticky="w", padx=5, pady=3)
entry_room = ttk.Entry(frame)
entry_room.grid(row=1, column=1, padx=5, pady=3)

ttk.Label(frame, text="Артикул:").grid(row=2, column=0, sticky="w", padx=5, pady=3)
entry_sku = ttk.Entry(frame)
entry_sku.grid(row=2, column=1, padx=5, pady=3)

ttk.Label(frame, text="Количество:").grid(row=3, column=0, sticky="w", padx=5, pady=3)
entry_qty = ttk.Entry(frame)
entry_qty.grid(row=3, column=1, padx=5, pady=3)

ttk.Button(frame, text="Отправить", command=submit).grid(
    row=4, column=0, columnspan=2, pady=8
)

tree = ttk.Treeview(
    root, columns=("number", "room", "sku", "qty", "status"), show="headings"
)
for c, t in [("number", "Номер"), ("room", "Кабинет"), ("sku", "Артикул"),
             ("qty", "Кол-во"), ("status", "Статус")]:
    tree.heading(c, text=t)
    tree.column(c, width=120)
tree.pack(fill="both", expand=True, padx=10, pady=5)

ttk.Button(root, text="Обновить", command=refresh).pack(pady=5)

refresh()
root.mainloop()