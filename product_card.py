import tkinter as tk

import config
import image_utils


class ProductCard(tk.Frame):
    def __init__(self, parent, product, on_click=None, clickable=False):
        super().__init__(parent, relief=tk.GROOVE, borderwidth=1, padx=6, pady=6)
        self.product = product
        self.on_click = on_click
        self.clickable = clickable

        discount = float(product["discount"] or 0)
        quantity = int(product["quantity"] or 0)

        if quantity == 0:
            background = config.COLOR_OUT_OF_STOCK
        elif discount > 25:
            background = config.COLOR_DISCOUNT_HIGH
        else:
            background = "#FFFFFF"

        self.configure(bg=background)

        photo_frame = tk.Frame(self, width=config.LIST_IMAGE_WIDTH, height=config.LIST_IMAGE_HEIGHT, bg=background)
        photo_frame.pack(side=tk.LEFT, padx=(0, 10))
        photo_frame.pack_propagate(False)

        self.photo_label = tk.Label(photo_frame, bg=background)
        self.photo_label.pack(expand=True)
        self._load_photo(product.get("image_path"))

        info_frame = tk.Frame(self, bg=background)
        info_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        title_text = f"{product['category_name']} | {product['name']}"
        tk.Label(
            info_frame,
            text=title_text,
            font=("Segoe UI", 10, "bold"),
            anchor="w",
            bg=background,
        ).pack(fill=tk.X)

        fields = [
            ("Описание", product["description"]),
            ("Производитель", product["manufacturer"]),
            ("Поставщик", product["supplier_name"]),
            ("Единица измерения", product["unit"]),
            ("Количество на складе", str(quantity)),
        ]
        for label, value in fields:
            line = f"{label}: {value}"
            tk.Label(info_frame, text=line, anchor="w", bg=background, wraplength=480, justify=tk.LEFT).pack(
                fill=tk.X
            )

        price_frame = tk.Frame(info_frame, bg=background)
        price_frame.pack(fill=tk.X, pady=(4, 0))
        self._build_price_labels(price_frame, product, background)

        discount_frame = tk.Frame(self, width=90, bg=background)
        discount_frame.pack(side=tk.RIGHT, padx=8)
        discount_frame.pack_propagate(False)
        tk.Label(
            discount_frame,
            text="Скидка",
            font=("Segoe UI", 9, "bold"),
            bg=background,
        ).pack()
        tk.Label(
            discount_frame,
            text=f"{discount:.0f} %",
            font=("Segoe UI", 11, "bold"),
            bg=background,
        ).pack(expand=True)

        if clickable and on_click is not None:
            self.bind_all_children(self, self._handle_click, background)

    def bind_all_children(self, widget, handler, background):
        widget.configure(bg=background, cursor="hand2")
        widget.bind("<Button-1>", handler)
        for child in widget.winfo_children():
            self.bind_all_children(child, handler, background)

    def _handle_click(self, event):
        if self.on_click is not None:
            self.on_click(self.product)

    def _load_photo(self, image_path):
        path = image_utils.get_image_path(image_path)
        if path is None:
            self.photo_label.configure(text="Нет фото")
            return
        try:
            from PIL import Image, ImageTk

            image = Image.open(path)
            image.thumbnail((config.LIST_IMAGE_WIDTH, config.LIST_IMAGE_HEIGHT), Image.Resampling.LANCZOS)
            self.photo_image = ImageTk.PhotoImage(image)
            self.photo_label.configure(image=self.photo_image, text="")
        except Exception:
            self.photo_label.configure(text="Нет фото")

    def _build_price_labels(self, parent, product, background):
        price = float(product["price"])
        discount = float(product["discount"] or 0)
        if discount > 0:
            final_price = price * (1 - discount / 100)
            old_label = tk.Label(
                parent,
                text=f"{price:.2f} ₽",
                fg=config.COLOR_PRICE_OLD,
                font=("Segoe UI", 10, "overstrike"),
                bg=background,
            )
            old_label.pack(side=tk.LEFT)
            new_label = tk.Label(
                parent,
                text=f"  {final_price:.2f} ₽",
                fg=config.COLOR_PRICE_NEW,
                font=("Segoe UI", 10, "bold"),
                bg=background,
            )
            new_label.pack(side=tk.LEFT)
        else:
            tk.Label(
                parent,
                text=f"Цена: {price:.2f} ₽",
                fg=config.COLOR_PRICE_NEW,
                font=("Segoe UI", 10),
                bg=background,
            ).pack(side=tk.LEFT)
