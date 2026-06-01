import tkinter as tk
from tkinter import messagebox, ttk

import config
import database
from orders_window import OrdersWindow
from product_card import ProductCard
from product_form import ProductFormWindow


class ScrollableProductList(tk.Frame):
    def __init__(self, parent):
        super().__init__(parent)
        self.canvas = tk.Canvas(self, highlightthickness=0)
        scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.inner_frame = tk.Frame(self.canvas)

        self.inner_frame.bind(
            "<Configure>",
            lambda event: self.canvas.configure(scrollregion=self.canvas.bbox("all")),
        )
        self.canvas_window = self.canvas.create_window((0, 0), window=self.inner_frame, anchor="nw")
        self.canvas.configure(yscrollcommand=scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.canvas.bind("<Configure>", self._on_canvas_resize)
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_canvas_resize(self, event):
        self.canvas.itemconfig(self.canvas_window, width=event.width)

    def _on_mousewheel(self, event):
        if self.winfo_ismapped():
            self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def clear(self):
        for child in self.inner_frame.winfo_children():
            child.destroy()

    def add_card(self, product, on_click=None, clickable=False):
        card = ProductCard(self.inner_frame, product, on_click=on_click, clickable=clickable)
        card.pack(fill=tk.X, pady=4, padx=4)
        return card


class ProductsWindow(tk.Toplevel):
    def __init__(self, login_window, user_id, full_name, role, is_guest):
        super().__init__(login_window)
        self.login_window = login_window
        self.user_id = user_id
        self.full_name = full_name
        self.role = role
        self.is_guest = is_guest

        self.has_advanced_tools = role in ("manager", "admin")
        self.can_edit_products = role == "admin"
        self.can_view_orders = role in ("manager", "admin")

        role_title = config.ROLE_TITLES.get(role, role)
        self.title(f"Список товаров ({role_title}) — Книжный магазин")
        self.geometry("900x620")
        self.protocol("WM_DELETE_WINDOW", self.on_logout)

        self.search_var = tk.StringVar()
        self.discount_filter_var = tk.StringVar(value=config.DISCOUNT_FILTERS[0][0])
        self.sort_var = tk.StringVar(value=config.SORT_OPTIONS[0][0])

        self._build_header()
        if self.has_advanced_tools:
            self._build_toolbar()
        self._build_product_list()
        self._build_footer()

        self.search_var.trace_add("write", lambda *args: self.load_products())
        if self.has_advanced_tools:
            self.discount_combo.bind("<<ComboboxSelected>>", lambda event: self.load_products())
            self.sort_combo.bind("<<ComboboxSelected>>", lambda event: self.load_products())

        self.load_products()

    def _build_header(self):
        header = tk.Frame(self)
        header.pack(fill=tk.X, padx=10, pady=8)

        logo_frame = tk.Frame(header)
        logo_frame.pack(side=tk.LEFT)
        tk.Label(
            logo_frame,
            text="📚 Книжный магазин",
            font=("Segoe UI", 14, "bold"),
            fg="#2C3E50",
        ).pack(anchor="w")
        tk.Label(
            logo_frame,
            text="Список товаров",
            font=("Segoe UI", 10),
        ).pack(anchor="w")

        if not self.is_guest and self.full_name:
            tk.Label(header, text=self.full_name, font=("Segoe UI", 10, "bold")).pack(
                side=tk.RIGHT
            )

    def _build_toolbar(self):
        toolbar = tk.Frame(self)
        toolbar.pack(fill=tk.X, padx=10, pady=4)

        tk.Label(toolbar, text="Поиск:").pack(side=tk.LEFT)
        search_entry = tk.Entry(toolbar, textvariable=self.search_var, width=28)
        search_entry.pack(side=tk.LEFT, padx=6)

        tk.Label(toolbar, text="Скидка:").pack(side=tk.LEFT, padx=(12, 0))
        discount_names = [item[0] for item in config.DISCOUNT_FILTERS]
        self.discount_combo = ttk.Combobox(
            toolbar,
            textvariable=self.discount_filter_var,
            values=discount_names,
            state="readonly",
            width=18,
        )
        self.discount_combo.pack(side=tk.LEFT, padx=6)

        tk.Label(toolbar, text="Сортировка:").pack(side=tk.LEFT, padx=(12, 0))
        sort_names = [item[0] for item in config.SORT_OPTIONS]
        self.sort_combo = ttk.Combobox(
            toolbar,
            textvariable=self.sort_var,
            values=sort_names,
            state="readonly",
            width=16,
        )
        self.sort_combo.pack(side=tk.LEFT, padx=6)

    def _build_product_list(self):
        self.product_list = ScrollableProductList(self)
        self.product_list.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

    def _build_footer(self):
        footer = tk.Frame(self)
        footer.pack(fill=tk.X, pady=10)

        if self.can_edit_products:
            tk.Button(
                footer,
                text="Добавить товар",
                width=16,
                command=self.on_add_product,
            ).pack(side=tk.LEFT, padx=10)

        if self.can_view_orders:
            tk.Button(
                footer,
                text="Заказы",
                width=12,
                command=self.on_open_orders,
            ).pack(side=tk.LEFT, padx=5)

        tk.Button(footer, text="Выход", width=12, command=self.on_logout).pack(
            side=tk.RIGHT, padx=10
        )

    def _get_discount_range(self):
        selected = self.discount_filter_var.get()
        for label, value in config.DISCOUNT_FILTERS:
            if label == selected:
                return value
        return None

    def _get_sort_params(self):
        selected = self.sort_var.get()
        for label, field, ascending in config.SORT_OPTIONS:
            if label == selected:
                return field, ascending
        return None, True

    def load_products(self):
        self.product_list.clear()

        search_text = ""
        discount_range = None
        sort_field = None
        sort_ascending = True

        if self.has_advanced_tools:
            search_text = self.search_var.get()
            discount_range = self._get_discount_range()
            sort_field, sort_ascending = self._get_sort_params()

        products = database.get_products(
            search_text=search_text,
            discount_range=discount_range,
            sort_field=sort_field,
            sort_ascending=sort_ascending,
        )

        if not products:
            tk.Label(
                self.product_list.inner_frame,
                text="Товары не найдены.",
                font=("Segoe UI", 11),
            ).pack(pady=20)
            return

        for product in products:
            clickable = self.can_edit_products
            self.product_list.add_card(
                product,
                on_click=self.on_edit_product,
                clickable=clickable,
            )

    def on_add_product(self):
        ProductFormWindow(self, None, self.load_products)

    def on_edit_product(self, product):
        if not self.can_edit_products:
            return
        ProductFormWindow(self, product["id"], self.load_products)

    def on_open_orders(self):
        OrdersWindow(self, self.role, self.full_name)

    def on_logout(self):
        self.destroy()
        self.login_window.deiconify()
        self.login_window.login_entry.delete(0, tk.END)
        self.login_window.password_entry.delete(0, tk.END)
