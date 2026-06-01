import tkinter as tk
from tkinter import messagebox, ttk

import database
from order_form import OrderFormWindow


class OrdersWindow(tk.Toplevel):
    def __init__(self, parent, role, full_name):
        super().__init__(parent)
        self.parent_window = parent
        self.role = role
        self.can_edit = role == "admin"

        self.title("Заказы — Книжный магазин")
        self.geometry("780x420")
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        header = tk.Frame(self)
        header.pack(fill=tk.X, padx=10, pady=8)
        tk.Label(header, text="Список заказов", font=("Segoe UI", 12, "bold")).pack(side=tk.LEFT)
        if full_name:
            tk.Label(header, text=full_name, font=("Segoe UI", 10)).pack(side=tk.RIGHT)

        columns = (
            "id",
            "article",
            "status",
            "address",
            "order_date",
            "delivery_date",
            "product",
        )
        self.tree = ttk.Treeview(self, columns=columns, show="headings", height=14)
        headings = {
            "id": "№",
            "article": "Артикул",
            "status": "Статус",
            "address": "Адрес выдачи",
            "order_date": "Дата заказа",
            "delivery_date": "Дата выдачи",
            "product": "Товар",
        }
        widths = {
            "id": 40,
            "article": 90,
            "status": 120,
            "address": 180,
            "order_date": 100,
            "delivery_date": 110,
            "product": 120,
        }
        for column in columns:
            self.tree.heading(column, text=headings[column])
            self.tree.column(column, width=widths[column], anchor=tk.CENTER)
        self.tree.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        if self.can_edit:
            self.tree.bind("<Double-1>", self.on_edit_order)

        button_frame = tk.Frame(self)
        button_frame.pack(pady=10)

        if self.can_edit:
            tk.Button(
                button_frame,
                text="Добавить заказ",
                width=16,
                command=self.on_add_order,
            ).pack(side=tk.LEFT, padx=5)

        tk.Button(button_frame, text="Назад", width=12, command=self.on_close).pack(
            side=tk.LEFT, padx=5
        )

        self.load_orders()

    def load_orders(self):
        for row in self.tree.get_children():
            self.tree.delete(row)
        for order in database.get_orders():
            self.tree.insert(
                "",
                tk.END,
                iid=str(order["id"]),
                values=(
                    order["id"],
                    order["article"],
                    order["status_name"],
                    order["pickup_address"],
                    order["order_date"],
                    order["delivery_date"],
                    order["product_name"] or "—",
                ),
            )

    def on_add_order(self):
        OrderFormWindow(self, None, self.load_orders)

    def on_edit_order(self, event):
        if not self.can_edit:
            return
        selected = self.tree.selection()
        if not selected:
            return
        order_id = int(selected[0])
        OrderFormWindow(self, order_id, self.load_orders)

    def on_close(self):
        self.destroy()
