import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

import config
import database
import image_utils


class ProductFormWindow(tk.Toplevel):
    _open_instance = None

    def __init__(self, parent, product_id, on_saved):
        if ProductFormWindow._open_instance is not None:
            messagebox.showwarning(
                "Внимание",
                "Уже открыто окно редактирования.\nЗакройте его перед открытием нового.",
                parent=parent,
            )
            ProductFormWindow._open_instance.lift()
            return

        super().__init__(parent)
        ProductFormWindow._open_instance = self
        self.parent_window = parent
        self.product_id = product_id
        self.on_saved = on_saved
        self.is_edit = product_id is not None
        self.selected_image_source = None
        self.current_image_path = None

        title = "Редактирование товара" if self.is_edit else "Добавление товара"
        self.title(f"{title} — Книжный магазин")
        self.geometry("640x620")
        self.resizable(False, False)
        self.protocol("WM_DELETE_WINDOW", self.on_close)

        self.categories = database.get_categories()
        self.suppliers = database.get_suppliers()

        self._build_form()
        if self.is_edit:
            self._load_product()
        else:
            self.next_id = database.get_next_product_id()

        self.transient(parent)
        self.grab_set()

    def _build_form(self):
        main = tk.Frame(self, padx=12, pady=12)
        main.pack(fill=tk.BOTH, expand=True)

        photo_frame = tk.Frame(main)
        photo_frame.grid(row=0, column=0, rowspan=4, padx=(0, 16))
        self.photo_label = tk.Label(photo_frame, width=30, height=10, relief=tk.GROOVE, bg="#EEEEEE")
        self.photo_label.pack()
        tk.Button(photo_frame, text="Выбрать фото", command=self.on_choose_image).pack(pady=6)
        self._show_photo(None)

        row = 0
        if self.is_edit:
            tk.Label(main, text="ID товара:").grid(row=row, column=1, sticky="w")
            self.id_var = tk.StringVar()
            id_entry = tk.Entry(main, textvariable=self.id_var, state="readonly", width=40)
            id_entry.grid(row=row, column=2, sticky="w", pady=4)
            row += 1

        tk.Label(main, text="Наименование:").grid(row=row, column=1, sticky="w")
        self.name_var = tk.StringVar()
        tk.Entry(main, textvariable=self.name_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Категория:").grid(row=row, column=1, sticky="w")
        self.category_var = tk.StringVar()
        category_names = [item[1] for item in self.categories]
        self.category_combo = ttk.Combobox(
            main, textvariable=self.category_var, values=category_names, state="readonly", width=39
        )
        self.category_combo.grid(row=row, column=2, sticky="w", pady=4)
        if category_names:
            self.category_combo.current(0)
        row += 1

        tk.Label(main, text="Описание:").grid(row=row, column=1, sticky="nw")
        self.description_text = tk.Text(main, width=32, height=4)
        self.description_text.grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Производитель:").grid(row=row, column=1, sticky="w")
        self.manufacturer_var = tk.StringVar()
        tk.Entry(main, textvariable=self.manufacturer_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Поставщик:").grid(row=row, column=1, sticky="w")
        self.supplier_var = tk.StringVar()
        supplier_names = [item[1] for item in self.suppliers]
        self.supplier_combo = ttk.Combobox(
            main, textvariable=self.supplier_var, values=supplier_names, state="readonly", width=39
        )
        self.supplier_combo.grid(row=row, column=2, sticky="w", pady=4)
        if supplier_names:
            self.supplier_combo.current(0)
        row += 1

        tk.Label(main, text="Цена:").grid(row=row, column=1, sticky="w")
        self.price_var = tk.StringVar()
        tk.Entry(main, textvariable=self.price_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Единица измерения:").grid(row=row, column=1, sticky="w")
        self.unit_var = tk.StringVar(value="шт.")
        tk.Entry(main, textvariable=self.unit_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Количество на складе:").grid(row=row, column=1, sticky="w")
        self.quantity_var = tk.StringVar()
        tk.Entry(main, textvariable=self.quantity_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        tk.Label(main, text="Действующая скидка (%):").grid(row=row, column=1, sticky="w")
        self.discount_var = tk.StringVar(value="0")
        tk.Entry(main, textvariable=self.discount_var, width=42).grid(row=row, column=2, sticky="w", pady=4)
        row += 1

        button_frame = tk.Frame(main)
        button_frame.grid(row=row, column=1, columnspan=2, pady=16)
        tk.Button(button_frame, text="Сохранить", width=12, command=self.on_save).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Отмена", width=12, command=self.on_close).pack(side=tk.LEFT, padx=5)

        if self.is_edit:
            tk.Button(button_frame, text="Удалить", width=12, command=self.on_delete).pack(side=tk.LEFT, padx=5)

    def _load_product(self):
        product = database.get_product_by_id(self.product_id)
        if product is None:
            messagebox.showerror("Ошибка", "Товар не найден.", parent=self)
            self.on_close()
            return
        self.id_var.set(str(product["id"]))
        self.name_var.set(product["name"])
        self.description_text.insert("1.0", product["description"])
        self.manufacturer_var.set(product["manufacturer"])
        self.price_var.set(str(product["price"]))
        self.unit_var.set(product["unit"])
        self.quantity_var.set(str(product["quantity"]))
        self.discount_var.set(str(product["discount"]))
        self.current_image_path = product.get("image_path")
        self._show_photo(self.current_image_path)

        category_name = self._name_by_id(self.categories, product["category_id"])
        if category_name:
            self.category_var.set(category_name)
        supplier_name = self._name_by_id(self.suppliers, product["supplier_id"])
        if supplier_name:
            self.supplier_var.set(supplier_name)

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

    def _show_photo(self, path):
        image_path = image_utils.get_image_path(path)
        if image_path is None:
            self.photo_label.configure(image="", text="Нет фото")
            return
        try:
            from PIL import Image, ImageTk

            image = Image.open(image_path)
            image.thumbnail((config.LIST_IMAGE_WIDTH, config.LIST_IMAGE_HEIGHT), Image.Resampling.LANCZOS)
            self.form_photo = ImageTk.PhotoImage(image)
            self.photo_label.configure(image=self.form_photo, text="")
        except Exception:
            self.photo_label.configure(image="", text="Нет фото")

    def on_choose_image(self):
        file_path = filedialog.askopenfilename(
            parent=self,
            title="Выберите изображение",
            filetypes=[("Изображения", "*.png;*.jpg;*.jpeg;*.bmp;*.gif"), ("Все файлы", "*.*")],
        )
        if not file_path:
            return
        self.selected_image_source = file_path
        self._show_photo(file_path)

    def _validate(self):
        name = self.name_var.get().strip()
        if not name:
            messagebox.showwarning(
                "Внимание",
                "Заполните наименование товара.",
                parent=self,
            )
            return None

        try:
            price = float(self.price_var.get().replace(",", "."))
            if price < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Ошибка",
                "Цена должна быть неотрицательным числом (допускаются копейки).",
                parent=self,
            )
            return None

        try:
            quantity = int(self.quantity_var.get())
            if quantity < 0:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Ошибка",
                "Количество на складе должно быть целым неотрицательным числом.",
                parent=self,
            )
            return None

        try:
            discount = float(self.discount_var.get().replace(",", "."))
            if discount < 0 or discount > 100:
                raise ValueError
        except ValueError:
            messagebox.showerror(
                "Ошибка",
                "Скидка должна быть числом от 0 до 100.",
                parent=self,
            )
            return None

        category_id = self._id_by_name(self.categories, self.category_var.get())
        supplier_id = self._id_by_name(self.suppliers, self.supplier_var.get())
        if category_id is None or supplier_id is None:
            messagebox.showwarning(
                "Внимание",
                "Выберите категорию и поставщика из списка.",
                parent=self,
            )
            return None

        return {
            "name": name,
            "category_id": category_id,
            "description": self.description_text.get("1.0", tk.END).strip(),
            "manufacturer": self.manufacturer_var.get().strip(),
            "supplier_id": supplier_id,
            "price": price,
            "unit": self.unit_var.get().strip() or "шт.",
            "quantity": quantity,
            "discount": discount,
            "image_path": self.current_image_path,
        }

    def on_save(self):
        data = self._validate()
        if data is None:
            return

        if self.is_edit:
            product_id = self.product_id
            if self.selected_image_source:
                image_utils.delete_image_file(self.current_image_path)
                data["image_path"] = image_utils.save_product_image(
                    self.selected_image_source, product_id
                )
            database.update_product(product_id, data)
            messagebox.showinfo("Информация", "Товар успешно обновлён.", parent=self)
        else:
            product_id = database.insert_product(data)
            if self.selected_image_source:
                data["image_path"] = image_utils.save_product_image(
                    self.selected_image_source, product_id
                )
                database.update_product(product_id, data)

            messagebox.showinfo("Информация", "Товар успешно добавлен.", parent=self)

        self.on_saved()
        self.on_close()

    def on_delete(self):
        confirmed = messagebox.askyesno(
            "Подтверждение",
            "Удалить выбранный товар?\nЭто действие нельзя отменить.",
            parent=self,
        )
        if not confirmed:
            return
        success, error_text = database.delete_product(self.product_id)
        if not success:
            messagebox.showerror("Ошибка", error_text, parent=self)
            return
        image_utils.delete_image_file(self.current_image_path)
        messagebox.showinfo("Информация", "Товар удалён.", parent=self)
        self.on_saved()
        self.on_close()

    def on_close(self):
        ProductFormWindow._open_instance = None
        self.grab_release()
        self.destroy()
