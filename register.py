import tkinter as tk
import re
from tkinter import messagebox

login_pattern = re.compile(r"^\w{3,20}@[a-z]{2,10}\.[a-z]{2,6}$")
password_pattern = re.compile(r"^\w{8,16}$")

def register():
    login = login_entry.get()
    password = password_entry.get()
    repeat = repeat_entry.get()

    if not login_pattern.search(login):
        messagebox.showerror("Помилка", "Невірний формат логіну!")
        return

    if not password_pattern.search(password):
        messagebox.showerror("Помилка", "Пароль має бути 8–16 символів (лише букви/цифри)")
        return

    if password != repeat:
        messagebox.showerror("Помилка", "Паролі не співпадають!")
        return

    messagebox.showinfo("Успіх", "Реєстрація пройшла успішно!")
    login_entry.config(bg="green")
    password_entry.config(bg="green")
    repeat_entry.config(bg="green")

root = tk.Tk()
root.geometry("400x300")
root.resizable(False, False)
root.title("Register")

login_label = tk.Label(text="Email:", font=("Arial", 14))
password_label = tk.Label(text="Password:", font=("Arial", 14))
repeat_label = tk.Label(text="Repeat password:", font=("Arial", 14))

login_entry = tk.Entry(font=("Arial", 14), width=20)
password_entry = tk.Entry(font=("Arial", 14), width=20, show="*")
repeat_entry = tk.Entry(font=("Arial", 14), width=20, show="*")

register_button = tk.Button(text="Register", font=("Arial", 16), width=12, command=register)

login_label.place(x=30, y=60)
password_label.place(x=30, y=120)
repeat_label.place(x=30, y=180)

login_entry.place(x=180, y=60)
password_entry.place(x=180, y=120)
repeat_entry.place(x=180, y=180)

register_button.place(x=140, y=230)

root.mainloop()