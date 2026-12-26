import tkinter as tk
from tkinter import messagebox, scrolledtext
import wikipedia

def get_biography():
    name = entry_name.get().strip()
    if not name:
        messagebox.showwarning("Ошибка", "Введите имя и фамилию!")
        return
    try:
        summary = wikipedia.summary(name, sentences=10, auto_suggest=True, redirect=True)
        text_area.delete(1.0, tk.END)
        text_area.insert(tk.END, summary)
    except wikipedia.exceptions.DisambiguationError as e:
        messagebox.showerror("Ошибка", f"Несколько результатов найдено: {e.options[:5]}")
    except wikipedia.exceptions.PageError:
        messagebox.showerror("Ошибка", "Страница не найдена!")
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))

root = tk.Tk()
root.title("Биография")
root.geometry("600x400")

label_name = tk.Label(root, text="Введите имя и фамилию:")
label_name.pack(pady=5)

entry_name = tk.Entry(root, width=50)
entry_name.pack(pady=5)

btn_search = tk.Button(root, text="Показать биографию", command=get_biography)
btn_search.pack(pady=5)

text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=20)
text_area.pack(pady=10)

root.mainloop()