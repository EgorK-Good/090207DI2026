import tkinter as tk
from tkinter import messagebox

import config
import database
import image_utils
from products_window import ProductsWindow


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Авторизация — Книжный магазин")
        self.geometry("440x300")
        self.resizable(False, False)

        header = tk.Frame(self)
        header.pack(pady=(20, 10))
        tk.Label(
            header,
            text="📚 Книжный магазин",
            font=("Segoe UI", 16, "bold"),
            fg="#2C3E50",
        ).pack()
        tk.Label(header, text="Вход в систему", font=("Segoe UI", 10)).pack()

        form = tk.Frame(self)
        form.pack(pady=10)

        tk.Label(form, text="Логин:").grid(row=0, column=0, sticky="e", padx=5, pady=6)
        self.login_entry = tk.Entry(form, width=28)
        self.login_entry.grid(row=0, column=1, pady=6)

        tk.Label(form, text="Пароль:").grid(row=1, column=0, sticky="e", padx=5, pady=6)
        self.password_entry = tk.Entry(form, width=28, show="*")
        self.password_entry.grid(row=1, column=1, pady=6)

        button_frame = tk.Frame(self)
        button_frame.pack(pady=16)

        tk.Button(button_frame, text="Войти", width=14, command=self.on_login).pack(
            side=tk.LEFT, padx=6
        )
        tk.Button(button_frame, text="Войти как гость", width=18, command=self.on_guest).pack(
            side=tk.LEFT, padx=6
        )

        hint = tk.Label(
            self,
            text="client / manager / admin — пароль совпадает с логином",
            font=("Segoe UI", 8),
            fg="#666666",
        )
        hint.pack()

        self.password_entry.bind("<Return>", lambda event: self.on_login())

    def on_login(self):
        login = self.login_entry.get()
        password = self.password_entry.get()
        if not login.strip():
            messagebox.showwarning(
                "Внимание",
                "Введите логин для входа в систему.",
                parent=self,
            )
            return
        user = database.check_user(login, password)
        if user is None:
            messagebox.showerror(
                "Ошибка",
                "Неверный логин или пароль.\nПроверьте данные и попробуйте снова.",
                parent=self,
            )
            return
        user_id, full_name, role = user
        self.open_products(user_id, full_name, role, is_guest=False)

    def on_guest(self):
        self.open_products(None, None, "guest", is_guest=True)

    def open_products(self, user_id, full_name, role, is_guest):
        self.withdraw()
        ProductsWindow(self, user_id, full_name, role, is_guest)


def main():
    image_utils.ensure_placeholder()
    database.init_database()
    app = LoginWindow()
    app.mainloop()


if __name__ == "__main__":
    main()
