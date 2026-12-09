#Макаревич Никонов
import tkinter as tk
from tkinter import ttk, messagebox
import logging
import repository
import services
from utils import validate_phone_digits, format_phone, hash_password
from exceptions import InvalidCredentialsError

logger = logging.getLogger("dorm.auth")


class LoginWindow(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Авторизация")
        self.geometry("350x300")
        self.resizable(False, False)
        self.failed_attempts = 0
        self._build_ui()

    def _build_ui(self):
        tk.Label(self, text="Вход в систему", font=("Arial", 14, "bold")).pack(pady=15)
        tk.Label(self, text="Логин:").pack()
        self.entry_login = tk.Entry(self, width=30)
        self.entry_login.pack(pady=5)
        tk.Label(self, text="Пароль:").pack()
        self.entry_pass = tk.Entry(self, width=30, show="*")
        self.entry_pass.pack(pady=5)

        self.btn_login = tk.Button(self, text="Войти", width=15, command=self.do_login, bg="#2c5aa0", fg="white")
        self.btn_login.pack(pady=5)
        tk.Button(self, text="Регистрация", width=15, command=self.open_register).pack()

    def do_login(self):
        login = self.entry_login.get().strip()
        password = self.entry_pass.get().strip()

        try:
            user = repository.get_user_by_login(login)
            if not user or user.пароль != hash_password(password):
                raise InvalidCredentialsError("Неверный логин или пароль")

            logger.info("Успешный вход: %s (роль %s)", login, user.роль)
            self.failed_attempts = 0
            self.withdraw()
            from ui import DormApp
            app = DormApp(user)
            app.wait_visibility()
            app.grab_set()

        except InvalidCredentialsError as e:
            self.failed_attempts += 1
            logger.warning("Неудачная попытка входа: %s (попытка %d)", login, self.failed_attempts)
            if self.failed_attempts >= 3:
                logger.error("Блокировка входа для %s после 3 попыток", login)
                messagebox.showerror("Блокировка", "3 неудачные попытки. Вход заблокирован на 5 секунд.")
                self.btn_login.config(state="disabled")
                self.failed_attempts = 0
                self.after(5000, lambda: self.btn_login.config(state="normal"))
            else:
                messagebox.showerror("Ошибка", str(e))
        except Exception as e:
            logger.exception("Непредвиденная ошибка при входе: %s", e)
            messagebox.showerror("Ошибка", "Внутренняя ошибка. Подробности в dorm.log")

    def open_register(self):
        RegisterWindow(self)


class RegisterWindow(tk.Toplevel):
    def __init__(self, master):
        super().__init__(master)
        self.title("Регистрация")
        self.geometry("400x450")
        self.transient(master)
        self.grab_set()
        self._build_ui()

    def _build_ui(self):
        pad = {"padx": 10, "pady": 5}
        tk.Label(self, text="ФИО:").grid(row=0, column=0, sticky="e", **pad)
        self.entry_fio = tk.Entry(self, width=30)
        self.entry_fio.grid(row=0, column=1, **pad)

        tk.Label(self, text="E-mail:").grid(row=1, column=0, sticky="e", **pad)
        self.entry_email = tk.Entry(self, width=30)
        self.entry_email.grid(row=1, column=1, **pad)

        tk.Label(self, text="Телефон:").grid(row=2, column=0, sticky="e", **pad)
        vcmd = (self.register(validate_phone_digits), "%P")
        self.entry_phone = tk.Entry(self, width=30, validate="key", validatecommand=vcmd)
        self.entry_phone.grid(row=2, column=1, **pad)
        self.entry_phone.bind("<FocusOut>", self._on_phone_blur)

        tk.Label(self, text="Логин:").grid(row=3, column=0, sticky="e", **pad)
        self.entry_login = tk.Entry(self, width=30)
        self.entry_login.grid(row=3, column=1, **pad)

        tk.Label(self, text="Пароль:").grid(row=4, column=0, sticky="e", **pad)
        self.entry_pass = tk.Entry(self, width=30, show="*")
        self.entry_pass.grid(row=4, column=1, **pad)

        tk.Button(self, text="Зарегистрироваться", command=self.do_register, bg="green", fg="white").grid(row=5,
                                                                                                          column=0,
                                                                                                          columnspan=2,
                                                                                                          pady=15)

    def _on_phone_blur(self, event):
        digits = self.entry_phone.get()
        if digits:
            self.entry_phone.delete(0, tk.END)
            self.entry_phone.insert(0, format_phone(digits))

    def do_register(self):
        data = {
            "фио": self.entry_fio.get().strip(),
            "email": self.entry_email.get().strip(),
            "телефон": self.entry_phone.get().strip(),
            "логин": self.entry_login.get().strip(),
            "пароль": self.entry_pass.get().strip(),
        }
        try:
            services.register_user(data)
            messagebox.showinfo("Успех", "Вы успешно зарегистрированы!")
            self.destroy()
        except Exception as e:
            messagebox.showerror("Ошибка", str(e))