import tkinter as tk
from tkinter import messagebox, ttk

import database


class OrderFormWindow(tk.Toplevel):
    _open_instance = None

    def __init__(self, parent, order_id, on_saved):
        if OrderFormWindow._open_instance is not None:
            messagebox.showwarning(
                "Внимание",
                "Уже открыто окно редактирования заказа.\nЗакройте его перед открытием нового.",
                parent=parent,
            )
            OrderFormWindow._open_instance.lift()
            return

        super().__init__(parent)
        OrderFormWindow._open_instance = self
        self.order_id = order_id
        self.on_saved = on_saved
        self.is_edit = order_id is not None

        title = "Редактирование заказа" if self.is_edit else "Добавление заказа"
        self.title(f"{title} — Книжный магазин")
        self.geometry("520x360")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.statuses = database.get_order_statuses()
        self.products = database.get_products_for_order_combo()

        self._build_form()
        if self.is_edit:
            self._load_order()

        self.transient(parent)
        self.grab_set()

    def _build_form(self):
        main = tk.Frame(self, padx=16, pady=16)
        main.pack(fill=tk.BOTH, expand=True)

        left = tk.Frame(main)
        left.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 12))

        right = tk.Frame(main)
        right.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        if self.is_edit:
            tk.Label(left, text="ID заказа:").pack(anchor="w")
            self.id_var = tk.StringVar()
            tk.Entry(left, textvariable=self.id_var, state="readonly", width=30).pack(anchor="w", pady=(0, 8))

        tk.Label(left, text="Артикул:").pack(anchor="w")
        self.article_var = tk.StringVar()
        tk.Entry(left, textvariable=self.article_var, width=30).pack(anchor="w", pady=(0, 8))

        tk.Label(left, text="Статус заказа:").pack(anchor="w")
        self.status_var = tk.StringVar()
        status_names = [item[1] for item in self.statuses]
        self.status_combo = ttk.Combobox(
            left, textvariable=self.status_var, values=status_names, state="readonly", width=28
        )
        self.status_combo.pack(anchor="w", pady=(0, 8))
        if status_names:
            self.status_combo.current(0)

        tk.Label(left, text="Адрес пункта выдачи:").pack(anchor="w")
        self.address_var = tk.StringVar()
        tk.Entry(left, textvariable=self.address_var, width=30).pack(anchor="w", pady=(0, 8))

        tk.Label(left, text="Товар (для связи):").pack(anchor="w")
        self.product_var = tk.StringVar()
        product_labels = ["— не выбран —"] + [f"{item[0]} — {item[1]}" for item in self.products]
        self.product_combo = ttk.Combobox(
            left, textvariable=self.product_var, values=product_labels, state="readonly", width=28
        )
        self.product_combo.pack(anchor="w", pady=(0, 8))
        self.product_combo.current(0)

        tk.Label(right, text="Дата заказа (ГГГГ-ММ-ДД):").pack(anchor="w")
        self.order_date_var = tk.StringVar()
        tk.Entry(right, textvariable=self.order_date_var, width=30).pack(anchor="w", pady=(0, 8))

        tk.Label(right, text="Дата доставки/выдачи:").pack(anchor="w")
        self.delivery_date_var = tk.StringVar()
        tk.Entry(right, textvariable=self.delivery_date_var, width=30).pack(anchor="w", pady=(0, 8))

        button_frame = tk.Frame(main)
        button_frame.pack(side=tk.BOTTOM, pady=12)
        tk.Button(button_frame, text="Сохранить", width=12, command=self.on_save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Отмена", width=12, command=self.on_close).pack(side=tk.LEFT, padx=5)

        if self.is_edit:
            tk.Button(button_frame, text="Удалить", width=12, command=self.on_delete).pack(
                side=tk.LEFT, padx=5
            )

    def _load_order(self):
        order = database.get_order_by_id(self.order_id)
        if order is None:
            messagebox.showerror("Ошибка", "Заказ не найден.", parent=self)
            self.on_close()
            return
        self.id_var.set(str(order["id"]))
        self.article_var.set(order["article"])
        self.address_var.set(order["pickup_address"])
        self.order_date_var.set(order["order_date"])
        self.delivery_date_var.set(order["delivery_date"])

        status_name = self._name_by_id(self.statuses, order["status_id"])
        if status_name:
            self.status_var.set(status_name)

        if order.get("product_id"):
            label = self._product_label(order["product_id"])
            if label:
                self.product_var.set(label)

    def _name_by_id(self, items, item_id):
        for current_id, name in items:
            if current_id == item_id:
                return name
        return None

    def _id_by_name(self, items, name):
        for current_id, item_name in items:
            if item_name == name:
                return current_id
        return None

    def _product_label(self, product_id):
        for current_id, name in self.products:
            if current_id == product_id:
                return f"{current_id} — {name}"
        return None

    def _product_id_from_label(self, label):
        if label == "— не выбран —" or not label.strip():
            return None
        try:
            return int(label.split("—")[0].strip())
        except ValueError:
            return None

    def _validate(self):
        article = self.article_var.get().strip()
        address = self.address_var.get().strip()
        order_date = self.order_date_var.get().strip()
        delivery_date = self.delivery_date_var.get().strip()

        if not article:
            messagebox.showwarning("Внимание", "Заполните артикул заказа.", parent=self)
            return None
        if not address:
            messagebox.showwarning("Внимание", "Заполните адрес пункта выдачи.", parent=self)
            return None
        if not order_date or not delivery_date:
            messagebox.showwarning(
                "Внимание",
                "Укажите дату заказа и дату доставки в формате ГГГГ-ММ-ДД.",
                parent=self,
            )
            return None

        status_id = self._id_by_name(self.statuses, self.status_var.get())
        if status_id is None:
            messagebox.showwarning("Внимание", "Выберите статус заказа.", parent=self)
            return None

        return {
            "article": article,
            "status_id": status_id,
            "pickup_address": address,
            "order_date": order_date,
            "delivery_date": delivery_date,
            "product_id": self._product_id_from_label(self.product_var.get()),
        }

    def on_save(self):
        data = self._validate()
        if data is None:
            return
        if self.is_edit:
            database.update_order(self.order_id, data)
            messagebox.showinfo("Информация", "Заказ обновлён.", parent=self)
        else:
            database.insert_order(data)
            messagebox.showinfo("Информация", "Заказ добавлен.", parent=self)
        self.on_saved()
        self.on_close()

    def on_delete(self):
        confirmed = messagebox.askyesno(
            "Подтверждение",
            "Удалить заказ?\nЭто действие нельзя отменить.",
            parent=self,
        )
        if not confirmed:
            return
        database.delete_order(self.order_id)
        messagebox.showinfo("Информация", "Заказ удалён.", parent=self)
        self.on_saved()
        self.on_close()

    def on_close(self):
        OrderFormWindow._open_instance = None
        self.grab_release()
        self.destroy()
