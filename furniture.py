import tkinter as tk
from tkinter import messagebox, scrolledtext
import wikipedia

def get_furniture_info():
    furniture = entry_furniture.get().strip()
    if not furniture:
        messagebox.showwarning("Ошибка", "Введите название мебели!")
        return
    try:
        summary = wikipedia.summary(furniture, sentences=10, auto_suggest=True, redirect=True)
        text_area.delete(1.0, tk.END)
        text_area.insert(tk.END, summary)
    except wikipedia.exceptions.DisambiguationError as e:
        messagebox.showerror("Ошибка", f"Несколько вариантов найдено: {e.options[:5]}")
    except wikipedia.exceptions.PageError:
        messagebox.showerror("Ошибка", "Страница не найдена!")
    except Exception as e:
        messagebox.showerror("Ошибка", str(e))

root = tk.Tk()
root.title("Инфо о мебели")
root.geometry("600x400")

label_furniture = tk.Label(root, text="Введите название мебели:")
label_furniture.pack(pady=5)

entry_furniture = tk.Entry(root, width=50)
entry_furniture.pack(pady=5)

btn_search = tk.Button(root, text="Показать информацию", command=get_furniture_info)
btn_search.pack(pady=5)

text_area = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=70, height=20)
text_area.pack(pady=10)

root.mainloop()