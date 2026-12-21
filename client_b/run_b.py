"""Клиент B — План закупок. V1.

Роль: снабженец, заведующий хозяйством.
Действия: сводная потребность, подтверждение закупки, диагностика.
"""
import uuid
import tkinter as tk
from tkinter import ttk, messagebox

import httpx

API = "http://localhost:8000"


def aggregate():
    """Обновить сводную потребность."""
    tree.delete(*tree.get_children())
    try:
        r = httpx.get(f"{API}/procurement/aggregate", timeout=10)
        for item in r.json()["items"]:
            tree.insert("", "end", values=(item["sku"], item["total_qty"], item["cnt"]))
    except Exception as e:
        messagebox.showerror("Сеть", str(e))


def confirm():
    """Подтвердить закупку — создать заказ."""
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


def check_health():
    """Проверить доступность API и версию схемы."""
    try:
        r = httpx.get(f"{API}/health", timeout=5)
        d = r.json()
        label_health.config(text=f"Сервис: {d['status']} (схема {d['schema_version']})")
    except Exception:
        label_health.config(text="Сервис: НЕДОСТУПЕН")


# === GUI ===
root = tk.Tk()
root.title("B — План закупок")
root.geometry("750x550")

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

diag = ttk.LabelFrame(root, text="Панель диагностики")
diag.pack(fill="x", padx=10, pady=5)
label_health = ttk.Label(diag, text="Сервис: не проверен")
label_health.pack(padx=5, pady=3)
ttk.Button(diag, text="Проверить", command=check_health).pack(padx=5, pady=3)

aggregate()
check_health()
root.mainloop()