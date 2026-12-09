#Макаревич Никонов
import tkinter as tk
from tkinter import ttk, messagebox
import services
import repository
from models import Заявка
from exceptions import ValidationError


class DormApp(tk.Toplevel):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.title(f"Общежитие — {user.фио} ({user.роль})")
        self.geometry("950x500")
        self._build_ui()
        self.refresh_table()

    def _build_ui(self):
        toolbar = tk.Frame(self, bg="#2c5aa0", pady=5)
        toolbar.pack(fill="x")
        btn_style = {"bg": "#2c5aa0", "fg": "white", "relief": "flat", "padx": 10}

        tk.Button(toolbar, text="Добавить заявку", command=self.open_add_window, **btn_style).pack(side="left", padx=5)
        tk.Button(toolbar, text="Обновить", command=self.refresh_table, **btn_style).pack(side="left", padx=5)
        tk.Button(toolbar, text="Выйти из аккаунта", command=self.on_logout, bg="#c0392b", fg="white",
                  relief="flat").pack(side="right", padx=5)

        state = "normal" if self.user.роль == "Администратор" else "disabled"
        tk.Button(toolbar, text="Удалить", command=self.delete_selected, bg="#c0392b", fg="white", relief="flat",
                  state=state).pack(side="right", padx=5)

        if self.user.роль == "Администратор":
            tk.Button(toolbar, text="Сменить пароль", command=self.open_change_password, **btn_style).pack(side="left",
                                                                                                           padx=5)

        columns = ("ID", "Студент", "Дата подачи", "Срок", "Статус", "Комната", "Телефон", "Email")
        self.tree = ttk.Treeview(self, columns=columns, show="headings")
        for col in columns:
            self.tree.heading(col, text=col)
            self.tree.column(col, width=100, anchor="center")
        self.tree.pack(fill="both", expand=True, padx=10, pady=10)

        if self.user.роль == "Администратор":
            self.tree.bind("<Double-1>", self.edit_selected)

    def refresh_table(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for z in repository.get_all_requests():
            self.tree.insert("", "end", values=(
                z.номер_заявки, z.номер_студента, z.дата_подачи,
                z.желаемый_срок, z.статус, z.номер_комнаты or "—",
                z.телефон or "—", z.email or "—"
            ))

    def open_add_window(self):
        AddWindow(self, on_success=self.refresh_table)

    def delete_selected(self):
        if self.user.роль != "Администратор":
            return
        selected = self.tree.selection()
        if not selected:
            return
        item_id = self.tree.item(selected[0])['values'][0]
        if messagebox.askyesno("Подтверждение", f"Удалить заявку {item_id}?"):
            repository.delete_request(int(item_id))
            self.refresh_table()

    def edit_selected(self, event):
        if self.user.роль != "Администратор":
            return
        selected = self.tree.selection()
        if not selected:
            return
        item_id = self.tree.item(selected[0])['values'][0]
        заявка = repository.get_request_by_id(int(item_id))
        if заявка:
            EditWindow(self, заявка, on_success=self.refresh_table)

    def open_change_password(self):
        ChangePasswordWindow(self, self.user.логин)

    def on_logout(self):
        if messagebox.askyesno("Выход", "Выйти из аккаунта?"):
            self.destroy()
            self.master.deiconify()


class AddWindow(tk.Toplevel):
    def __init__(self, master, on_success):
        super().__init__(master)
        self.title("Добавление заявки")
        self.geometry("350x550")
        self.transient(master)
        self.grab_set()
        self.on_success = on_success
        self._build_ui()

    def _build_ui(self):
        pad = {"pady": 5}
        tk.Label(self, text="Номер студента:").pack(**pad)
        self.entry_student = tk.Entry(self, width=30)
        self.entry_student.pack()

        tk.Label(self, text="Дата подачи (ГГГГ-ММ-ДД):").pack(**pad)
        self.entry_date_submit = tk.Entry(self, width=30)
        self.entry_date_submit.pack()

        tk.Label(self, text="Желаемый срок (ГГГГ-ММ-ДД):").pack(**pad)
        self.entry_date = tk.Entry(self, width=30)
        self.entry_date.pack()

        tk.Label(self, text="Телефон (11 цифр):").pack(**pad)
        self.entry_phone = tk.Entry(self, width=30)
        self.entry_phone.pack()

        tk.Label(self, text="Email:").pack(**pad)
        self.entry_email = tk.Entry(self, width=30)
        self.entry_email.pack()

        tk.Label(self, text="Номер комнаты (необязательно):").pack(**pad)
        self.entry_room = tk.Entry(self, width=30)
        self.entry_room.pack()

        tk.Button(self, text="Сохранить", command=self.save, bg="green", fg="white", width=15).pack(pady=15)

    def save(self):
        data = {
            "номер_студента": self.entry_student.get().strip(),
            "дата_подачи": self.entry_date_submit.get().strip(),
            "желаемый_срок": self.entry_date.get().strip(),
            "телефон": self.entry_phone.get().strip(),
            "email": self.entry_email.get().strip(),
            "номер_комнаты": self.entry_room.get().strip() or None,
        }
        try:
            services.create_request(data)
            self.on_success()
            self.destroy()
        except ValidationError as e:
            messagebox.showerror("Ошибка валидации", "\n".join(e.errors))
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")


class EditWindow(tk.Toplevel):
    def __init__(self, master, заявка, on_success):
        super().__init__(master)
        self.title("Редактирование")
        self.geometry("300x200")
        self.transient(master)
        self.grab_set()
        self.заявка = заявка
        self.on_success = on_success

        tk.Label(self, text="Статус:").pack(pady=5)
        self.combo_status = ttk.Combobox(self, values=Заявка.СТАТУСЫ, state="readonly")
        self.combo_status.set(self.заявка.статус)
        self.combo_status.pack()

        tk.Label(self, text="Комната:").pack(pady=5)
        self.entry_room = tk.Entry(self)
        self.entry_room.insert(0, self.заявка.номер_комнаты or "")
        self.entry_room.pack()

        tk.Button(self, text="Сохранить", command=self.save, bg="orange").pack(pady=15)

    def save(self):
        repository.update_request_field(self.заявка.номер_заявки, "статус", self.combo_status.get())
        repository.update_request_field(self.заявка.номер_заявки, "номер_комнаты",
                                        self.entry_room.get().strip() or None)
        self.on_success()
        self.destroy()


class ChangePasswordWindow(tk.Toplevel):
    def __init__(self, master, login):
        super().__init__(master)
        self.title("Смена пароля")
        self.geometry("300x250")
        self.transient(master)
        self.grab_set()
        self.login = login

        tk.Label(self, text="Старый пароль:").pack(pady=5)
        self.entry_old = tk.Entry(self, show="*")
        self.entry_old.pack()

        tk.Label(self, text="Новый пароль:").pack(pady=5)
        self.entry_new = tk.Entry(self, show="*")
        self.entry_new.pack()

        tk.Button(self, text="Сменить", command=self.save, bg="green", fg="white").pack(pady=15)

    def save(self):
        old_p = self.entry_old.get()
        new_p = self.entry_new.get()
        errors = services.change_password(self.login, old_p, new_p)
        if errors:
            messagebox.showerror("Ошибка", "\n".join(errors))
        else:
            messagebox.showinfo("Успех", "Пароль изменён")
            self.destroy()