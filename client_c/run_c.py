"""Клиент C — Приёмка и выдача. V1 (упрощённый).

Роль: заведующий складом.
В V2 добавим полноценную приёмку по факту с браком (Ф-06).
"""
import tkinter as tk
from tkinter import ttk, messagebox

import httpx

API = "http://localhost:8000"


def show_order():
    """Показать позиции из сводки."""
    try:
        r = httpx.get(f"{API}/procurement/aggregate", timeout=10)
        text.delete("1.0", "end")
        items = r.json()["items"]
        if not items:
            text.insert("end", "Нет данных для отображения.\n")
            return
        for item in items:
            text.insert("end", f"{item['sku']}: {item['total_qty']} шт. (заявок: {item['cnt']})\n")
    except Exception as e:
        messagebox.showerror("Сеть", str(e))


# === GUI ===
root = tk.Tk()
root.title("C — Приёмка и выдача")
root.geometry("600x450")

ttk.Label(root, text="Код заказа:").pack(pady=5)
entry_order = ttk.Entry(root)
entry_order.pack(pady=5)

ttk.Button(root, text="Показать позиции", command=show_order).pack(pady=5)

text = tk.Text(root, height=15)
text.pack(fill="both", expand=True, padx=10, pady=5)

root.mainloop()