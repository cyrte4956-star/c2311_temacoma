import tkinter as tk
import string
import secrets

BG_COLOR = "#F7F7F2"
CARD_COLOR = "#E4E6C3"
ACCENT_COLOR = "#899878"
TEXT_COLOR = "#222725"
MUTED_TEXT = "#121113"
INPUT_BG = "#4E5B3F"

class SimplePasswordGenerator:
    def __init__(self, root:tk.Tk):
        self.root = root
        self.root.title("Password Generator")
        self.root.configure(bg=BG_COLOR)

        self.length_var = tk.IntVar(value=12)
        self.use_upper = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_symbols = tk.BooleanVar(value=True)

        self._build_ui_()
        self.generate()

    def _build_ui_(self):
        tk.Label(
            self.root,
            text="Password length:",
            bg=BG_COLOR,
            fg=MUTED_TEXT,
            font=("Comic Sans MS", 10, "bold"),
            ).pack(pady=(10,4 ))

        tk.Spinbox(
            self.root,
            from_=0,
            to=32,
            textvariable=self.length_var,
            width=10,
            justify = "center",
            bg = INPUT_BG,
            fg = TEXT_COLOR,
            buttonbackground=CARD_COLOR,
            insertbackground=ACCENT_COLOR,
            relief=tk.FLAT,
            font=("Comic Sans MS", 10),
        ).pack()


        options = [
            ("Великі літери (A-Z)", self.use_upper),
            ("Цифри (0-9)", self.use_digits),
            ("Спецсимволи (!@#$%^&*)", self.use_symbols)
        ]

        for label_text, var in options:
            tk.Checkbutton(
                self.root,
                text=label_text,
                variable=var,
                bg=BG_COLOR,
                fg=TEXT_COLOR,
                selectcolor=CARD_COLOR,
                activebackground=BG_COLOR,
                activeforeground=ACCENT_COLOR,
                font=("Comic Sans MS", 10, "bold"),
            ).pack(anchor="w",padx=22, pady=2)

        tk.Button(
            self.root,
            text="Generate Password",
            command=self.generate,
            bg=ACCENT_COLOR,
            fg=TEXT_COLOR,
            activebackground="#48513F",
            activeforeground=TEXT_COLOR,
            relief=tk.FLAT,
            font = ("Comic Sans MS", 10, "bold"),
            padx=12,
            pady=5
        ).pack(pady=10)

        self.entry = tk.Entry(
            self.root,
            width=32,
            bg=BG_COLOR,
            fg=TEXT_COLOR,
            justify="center",
            insertbackground = ACCENT_COLOR,
            relief=tk.FLAT,
            font=("Consolas", 11, "bold"),
        )
        self.entry.pack(padx=16, pady=(0, 8), ipady=5)

        tk.Button(
            self.root,
            text="Copy",
            command=self.copy_to_clipboard,
            bg=CARD_COLOR,
            fg=TEXT_COLOR,
            activebackground = "#48513F",
            activeforeground = TEXT_COLOR,
            relief=tk.FLAT,
            font=("Comic Sans MS", 10),
            padx=12,
            pady=5
        ).pack(pady=(0, 14))

    def generate(self):
        pool = string.ascii_lowercase
        if self.use_upper.get():
            pool += string.ascii_uppercase
        if self.use_digits.get():
            pool += string.ascii_letters
        if self.use_symbols.get():
            pool += "!@#$%^&*()-_+="

        length = max(1, self.length_var.get())
        password = ''.join(secrets.choice(pool) for _ in range(length))

        self.entry.delete(0, tk.END)
        self.entry.insert(0, password)

    def copy_to_clipboard(self):
       password = self.entry.get()
       if password:
            self.root.clipboard_clear()
            self.root.clipboard_append(password)

root = tk.Tk()
SimplePasswordGenerator(root)
root.mainloop()