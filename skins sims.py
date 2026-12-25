import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
import json
import os
import random
import math
from functools import partial

SAVE_FILE = "ascii_face/save_state.json"

RARITY_COLORS = {
    "Consumer": "#bfbfbf",
    "Industrial": "#66ccff",
    "Mil-Spec": "#1e90ff",
    "Restricted": "#a64dff",
    "Classified": "#ff8c00",
    "Covert": "#ff4444",
    "Contraband": "#ffd700"
}

RARITY_ORDER = ["Consumer","Industrial","Mil-Spec","Restricted","Classified","Covert","Contraband"]

ITEMS = [
    {"id":1, "name":"AK-47 | Redline",      "rarity":"Classified", "price":650},
    {"id":2, "name":"AWP | Dragon Lore",    "rarity":"Covert",     "price":15000},
    {"id":3, "name":"M4A1-S | Printstream", "rarity":"Covert",     "price":6300},
    {"id":4, "name":"Glock-18 | Moonrise",  "rarity":"Mil-Spec",   "price":120},
    {"id":5, "name":"AK-47 | Neon Rider",   "rarity":"Covert",     "price":5100},
    {"id":6, "name":"P250 | Asiimov",       "rarity":"Restricted", "price":380},
    {"id":7, "name":"USP-S | Orion",        "rarity":"Restricted", "price":420},
    {"id":8, "name":"Desert Eagle | Blaze", "rarity":"Classified", "price":720},
    {"id":9, "name":"FAMAS | Roll Cage",    "rarity":"Industrial", "price":45},
    {"id":10,"name":"P90 | Shapewood",      "rarity":"Consumer",   "price":12},
    {"id":11,"name":"Nova | Antique",       "rarity":"Mil-Spec",   "price":80},
    {"id":12,"name":"MP9 | Ruby Poison Dart","rarity":"Restricted", "price":450},
    {"id":13,"name":"SG 553 | Integrale",   "rarity":"Mil-Spec",   "price":200},
    {"id":14,"name":"SSG 08 | Bloodshot",   "rarity":"Industrial", "price":30},
    {"id":15,"name":"CZ75-Auto | Tigris",   "rarity":"Mil-Spec",   "price":90},
    {"id":16,"name":"MAC-10 | Neon Rider",  "rarity":"Restricted", "price":340},
    {"id":17,"name":"MAG-7 | Hard Water",   "rarity":"Consumer",   "price":8},
    {"id":18,"name":"Negev | Power Loader", "rarity":"Classified", "price":560},
    {"id":19,"name":"SSG 08 | Big Iron",    "rarity":"Industrial", "price":25},
    {"id":20,"name":"P2000 | Meteorite",    "rarity":"Consumer",   "price":6}
]

CASES = [
    {"name":"Revolution Case", "price":250, "weights":{"Consumer":50,"Industrial":25,"Mil-Spec":15,"Restricted":7,"Classified":2,"Covert":0.5,"Contraband":0.5},"chance": 5},
    {"name":"Kilowatt Case",   "price":320, "weights":{"Consumer":40,"Industrial":30,"Mil-Spec":18,"Restricted":8,"Classified":3,"Covert":0.7,"Contraband":0.3},"chance": 10},
    {"name":"Dreams Case",     "price":280, "weights":{"Consumer":45,"Industrial":28,"Mil-Spec":17,"Restricted":7,"Classified":2,"Covert":0.8,"Contraband":0.2},"chance": 8},
    {"name":"Snakebite Case",  "price":260, "weights":{"Consumer":55,"Industrial":25,"Mil-Spec":12,"Restricted":6,"Classified":1.5,"Covert":0.3,"Contraband":0.2},"chance": 9},
    {"name":"Prisma Case",     "price":240, "weights":{"Consumer":48,"Industrial":27,"Mil-Spec":16,"Restricted":6.5,"Classified":1.8,"Covert":0.5,"Contraband":0.2},"chance": 6},
    {"name":"Spectrum Case",   "price":310, "weights":{"Consumer":42,"Industrial":29,"Mil-Spec":17,"Restricted":7,"Classified":3,"Covert":0.7,"Contraband":0.3},"chance": 7},
    {"name":"Glove Case",      "price":400, "weights":{"Consumer":30,"Industrial":25,"Mil-Spec":20,"Restricted":12,"Classified":8,"Covert":4,"Contraband":1},"chance": 5},
    {"name":"Chroma Case",     "price":260, "weights":{"Consumer":50,"Industrial":28,"Mil-Spec":14,"Restricted":6,"Classified":1.5,"Covert":0.4,"Contraband":0.1},"chance": 2},
    {"name":"Shadow Case",     "price":330, "weights":{"Consumer":38,"Industrial":29,"Mil-Spec":18,"Restricted":9,"Classified":4,"Covert":1.5,"Contraband":0.5},"chance": 1},
    {"name":"Wildfire Case",   "price":450, "weights":{"Consumer":28,"Industrial":22,"Mil-Spec":20,"Restricted":14,"Classified":9,"Covert":4,"Contraband":3},"chance": 11},
    ]

BATTLE_PASS_TIERS = 20
BP_XP_PER_LEVEL = 100
BP_REWARDS = {i: ("Case Voucher", 1) if i % 5 == 0 else ("Coins", 200 + i*10) for i in range(1, BATTLE_PASS_TIERS+1)}

state = {
    "balance": 2500,
    "inventory": [],
    "bp_xp": 0,
    "bp_level": 0,
    "claimed_bp": [],
    "owned_cases": {},
}

def load_state():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, "r", encoding="utf-8") as f:
                data = json.load(f)
                state.update(data)
        except Exception as e:
            print("Ошибка загрузки:", e)

def save_state():
    try:
        with open(SAVE_FILE, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False, indent=2)
        messagebox.showinfo("Сохранение", "Прогресс сохранён.")
    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось сохранить: {e}")

def choose_rarity(weights):
    rarities = list(weights.keys())
    w = [weights[r] for r in rarities]
    total = sum(w)
    rnd = random.uniform(0, total)
    upto = 0
    for r, weight in zip(rarities, w):
        if upto + weight >= rnd:
            return r
        upto += weight
    return rarities[-1]

def get_random_item_by_rarity(rarity):
    pool = [it for it in ITEMS if it["rarity"] == rarity]
    if not pool:
        return random.choice(ITEMS).copy()
    return random.choice(pool).copy()

def get_next_rarity(rarity):
    try:
        idx = RARITY_ORDER.index(rarity)
        if idx + 1 < len(RARITY_ORDER):
            return RARITY_ORDER[idx+1]
    except ValueError:
        pass
    return rarity

def add_to_inventory(item):
    state["inventory"].append(item)
    xp_gain = 25 + RARITY_ORDER.index(item["rarity"]) * 10
    gain_bp_xp(xp_gain)

def gain_bp_xp(amount):
    state["bp_xp"] += amount
    while state["bp_xp"] >= BP_XP_PER_LEVEL:
        state["bp_xp"] -= BP_XP_PER_LEVEL
        state["bp_level"] += 1
        messagebox.showinfo("Battle Pass", f"Ты достиг уровня батл-паса {state['bp_level']}! Забери награду.")
    refresh_ui()

root = tk.Tk()
root.title("CS2 CASE SIMULATOR")
root.geometry("1000x700")
root.minsize(900,650)
style = ttk.Style()
style.theme_use('clam')

top_frame = ttk.Frame(root, padding=8)
top_frame.pack(fill="x")

balance_label = ttk.Label(top_frame, text=f"Баланс: {state['balance']}$", font=("Arial",14,"bold"))
balance_label.pack(side="left", padx=6)

save_btn = ttk.Button(top_frame, text="Сохранить прогресс", command=save_state)
save_btn.pack(side="right", padx=6)

load_btn = ttk.Button(top_frame, text="Загрузить", command=lambda: (load_state(), refresh_ui()))
load_btn.pack(side="right", padx=6)

left_frame = ttk.Frame(root, padding=8)
left_frame.pack(side="left", fill="y", padx=6, pady=6)

left_frame = ttk.Frame(root, padding=20)
left_frame.pack(side="left", fill="y", padx=6, pady=6)
ttk.Label(left_frame, text="Кейс-магазин", font=("Arial",12,"bold")).pack(pady=4)
cases_canvas = tk.Canvas(left_frame, width=360, height=520)
cases_canvas.pack(side="left", fill="y")
cases_frame = ttk.Frame(cases_canvas)
cases_scroll = ttk.Scrollbar(left_frame, orient="vertical", command=cases_canvas.yview)
cases_scroll.pack(side="right", fill="y")
cases_canvas.configure(yscrollcommand=cases_scroll.set)
cases_canvas.create_window((0,0), window=cases_frame, anchor='nw')
def on_cases_config(event):
    cases_canvas.configure(scrollregion=cases_canvas.bbox("all"))
cases_frame.bind("<Configure>", on_cases_config)

for case in CASES:
    frame = ttk.Frame(left_frame, padding=8)
    frame.pack(fill="x", pady=5)

    row = ttk.Frame(frame)
    row.pack(fill="x")

    name_btn = ttk.Button(
        row,
        text=case["name"],
        command=lambda c=case: open_case_with_animation(c)
    )
    name_btn.pack(side="left")

    spin_btn = ttk.Button(row, text="◐")
    spin_btn.pack(side="left", padx=8)

    spin_frames = ["◐", "◓", "◑", "◒"]
    def animate_spin(btn=spin_btn, idx=0):
        btn.config(text=spin_frames[idx])
        root.after(120, animate_spin, btn, (idx + 1) % 4)

    animate_spin()

    chance_lbl = ttk.Label(
        frame,
        text=f"Приблизний шанс: {case['chance']}%",
        foreground="gray"
    )
    chance_lbl.pack(anchor="w")

cases_frame = ttk.Frame(cases_canvas)
cases_scroll = ttk.Scrollbar(left_frame, orient="vertical", command=cases_canvas.yview)
cases_scroll.pack(side="right", fill="y")
cases_canvas.configure(yscrollcommand=cases_scroll.set)
cases_canvas.create_window((0,0), window=cases_frame, anchor='nw')

def on_cases_config(event):
    cases_canvas.configure(scrollregion=cases_canvas.bbox("all"))
cases_frame.bind("<Configure>", on_cases_config)

open_anim_windows = []

def open_case_with_animation(case):
    price = case["price"]
    if state["balance"] < price:
        messagebox.showerror("Недостаточно денег", "У тебя недостаточно средств для открытия этого кейса.")
        return

    state["balance"] -= price
    refresh_ui()

    items_for_anim = []
    for _ in range(40):  # длинная лента
        rarity = choose_rarity(case["weights"])
        itm = get_random_item_by_rarity(rarity)
        items_for_anim.append(itm)

    final_item = get_random_item_by_rarity(choose_rarity(case["weights"]))
    pos_insert = random.randint(28, 35)
    items_for_anim[pos_insert] = final_item

    win = tk.Toplevel(root)
    win.title(f"Открытие: {case['name']}")
    win.geometry("700x220")
    win.resizable(False, False)

    canvas = tk.Canvas(win, width=680, height=140, bg="#111")
    canvas.pack(pady=10)

    CARD_W = 180
    CARD_H = 100
    spacing = 10
    start_x = 20
    y = 20

    widgets = []
    x = start_x
    for itm in items_for_anim:
        rect = canvas.create_rectangle(x, y, x+CARD_W, y+CARD_H, fill="#222", outline="#333")
        text = canvas.create_text(x+CARD_W/2, y+CARD_H/2, text=f"{itm['name']}\n[{itm['rarity']}]", width=CARD_W-10, font=("Arial",10,"bold"))
        widgets.append((rect, text, itm))
        x += CARD_W + spacing

    center_x = 340
    canvas.create_polygon(center_x-10, y+CARD_H+5, center_x+10, y+CARD_H+5, center_x, y+CARD_H+25, fill="#0f0")
    center_frame = canvas.create_rectangle(center_x-90, y-2, center_x+90, y+CARD_H+2, outline="#FFD700", width=2)

    total_shift = (len(items_for_anim) * (CARD_W + spacing)) - 680

    final_item_x = start_x + pos_insert * (CARD_W + spacing) + CARD_W/2
    desired_shift = final_item_x - center_x

    duration_ms = 4200
    fps = 120
    steps = int(duration_ms / (1000/fps))
    start_shift = 0
    end_shift = desired_shift

    def ease_out_quad(t):
        return 1 - (1 - t)*(1 - t)

    current_step = 0
    def animate_step():
        nonlocal current_step
        t = current_step / steps
        t_eased = ease_out_quad(t)
        shift = start_shift + (end_shift - start_shift) * t_eased

        for i, (rect, text, itm) in enumerate(widgets):
            base_x = start_x + i*(CARD_W+spacing)
            new_x = base_x - shift
            canvas.coords(rect, new_x, y, new_x+CARD_W, y+CARD_H)
            canvas.coords(text, new_x+CARD_W/2, y+CARD_H/2)
        current_step += 1
        if current_step <= steps:
            win.after(int(1000/fps), animate_step)
        else:
            add_to_inventory(final_item)
            messagebox.showinfo("Дроп", f"Ты получил: {final_item['name']} ({final_item['rarity']})")
            win.destroy()
            refresh_ui()

    animate_step()
    open_anim_windows.append(win)

def populate_cases():
    for widget in cases_frame.winfo_children():
        widget.destroy()
    for idx, case in enumerate(CASES):
        frame = ttk.Frame(cases_frame, relief="ridge", padding=6)
        frame.pack(fill="x", pady=4, padx=4)

        title = ttk.Label(frame, text=f"{case['name']} — {case['price']}$", font=("Arial",11,"bold"))
        title.pack(anchor="w")

        probs = ", ".join([f"{r}:{int(w)}" for r,w in case["weights"].items()])
        lbl = ttk.Label(frame, text=f"Шанс (примерно): {probs}", font=("Arial",9))
        lbl.pack(anchor="w")

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(anchor="e", pady=4)
        open_btn = ttk.Button(btn_frame, text="Открыть", command=partial(open_case_with_animation, case))
        open_btn.pack(side="right", padx=4)
        buy_btn = ttk.Button(btn_frame, text="Купить (и открыть)", command=partial(open_case_with_animation, case))
        buy_btn.pack(side="right", padx=4)

def open_inventory():
    win = tk.Toplevel(root)
    win.title("Инвентарь")
    win.geometry("640x480")
    win.minsize(540, 380)

    inv = state["inventory"]

    left = ttk.Frame(win, padding=6)
    left.pack(side="left", fill="y", padx=6, pady=6)
    right = ttk.Frame(win, padding=6)
    right.pack(side="right", fill="both", expand=True, padx=6, pady=6)

    ttk.Label(left, text=f"Баланс: {state['balance']}$", font=("Arial",12,"bold")).pack(pady=4)
    ttk.Button(left, text="Торг с ПК", command=trade_with_pc).pack(fill="x", pady=4)
    ttk.Button(left, text="Контракты", command=open_contracts_window).pack(fill="x", pady=4)
    ttk.Button(left, text="Рулетка обновления", command=open_upgrade_roulette).pack(fill="x", pady=4)
    ttk.Button(left, text="Закрыть", command=win.destroy).pack(fill="x", pady=10)

    tree = ttk.Treeview(right, columns=("rarity", "price"), show="headings", selectmode="extended")
    tree.heading("rarity", text="Редкость")
    tree.heading("price", text="Цена")
    tree.column("rarity", width=120)
    tree.column("price", width=80, anchor="e")
    tree.pack(fill="both", expand=True)

    for i, itm in enumerate(inv):
        tree.insert("", "end", iid=str(i), values=(itm["rarity"], f"{itm['price']}$"), text=itm["name"])

    def sell_selected():
        sel = tree.selection()
        if not sel:
            messagebox.showerror("Ошибка", "Выберите предметы для продажи.")
            return
        total = 0
        for s in sel:
            idx = int(s)
            total += state["inventory"][idx]["price"]
        for s in sorted(sel, key=lambda x:int(x), reverse=True):
            idx = int(s)
            state["inventory"].pop(idx)
        state["balance"] += int(total*0.7)  # 70% от цены
        messagebox.showinfo("Продажа", f"Продал предметы за {int(total*0.7)}$.")
        refresh_ui()
        win.destroy()
        open_inventory()

    sell_btn = ttk.Button(left, text="Продать выбранные (70%)", command=sell_selected)
    sell_btn.pack(fill="x", pady=6)
def trade_with_pc():
    win = tk.Toplevel(root)
    win.title("Трейд с ПК")
    win.geometry("360x220")
    ttk.Label(win, text="ПК предлагает один из трёх вариантов выбери один:", font=("Arial",11)).pack(pady=6)

    def choose_offer(offer):
        if offer == "coins":
            state["balance"] += 300
            messagebox.showinfo("Трейд", "+300$")
        elif offer == "random_skin":
            itm = random.choice(ITEMS).copy()
            add_to_inventory(itm)
            messagebox.showinfo("Трейд", f"ПК дал скин: {itm['name']}")
        elif offer == "sticker":
            sticker = {"id": 1000 + random.randint(1,999), "name":"Sticker (random)", "rarity":"Consumer", "price":50}
            add_to_inventory(sticker)
            messagebox.showinfo("Трейд", "ПК дал 1 стікер.")
        win.destroy()
        refresh_ui()

    ttk.Button(win, text="1) ПК даёт 300$", command=lambda: choose_offer("coins")).pack(fill="x", padx=20, pady=6)
    ttk.Button(win, text="2) ПК даёт случайный скин", command=lambda: choose_offer("random_skin")).pack(fill="x", padx=20, pady=6)
    ttk.Button(win, text="3) ПК даёт 1 стикер", command=lambda: choose_offer("sticker")).pack(fill="x", padx=20, pady=6)
def open_upgrade_roulette():
    if not state["inventory"]:
        messagebox.showerror("Ошибка", "Инвентарь пуст.")
        return
    win = tk.Toplevel(root)
    win.title("Рулетка обновления скина")
    win.geometry("520x320")

    ttk.Label(win, text="Выбери предмет из инвентаря для попытки обновления:").pack(pady=6)
    listbox = tk.Listbox(win, height=8)
    listbox.pack(fill="x", padx=12)
    for i, itm in enumerate(state["inventory"]):
        chance = max(5, 60 - RARITY_ORDER.index(itm["rarity"])*8)  # примерное уменьшение шанса для редких
        listbox.insert("end", f"{i}: {itm['name']} [{itm['rarity']}] — шанс успеха {chance}%")

    def try_upgrade():
        sel = listbox.curselection()
        if not sel:
            messagebox.showerror("Ошибка", "Выберите предмет.")
            return
        idx = sel[0]
        itm = state["inventory"][idx]
        chance = max(5, 60 - RARITY_ORDER.index(itm["rarity"])*8)
        prog_win = tk.Toplevel(win)
        prog_win.title("Рулетка...")
        prog_win.geometry("480x150")
        ttk.Label(prog_win, text=f"Попытка улучшения {itm['name']} ({itm['rarity']}). Шанс: {chance}%").pack(pady=6)
        canvas = tk.Canvas(prog_win, width=420, height=40, bg="#222")
        canvas.pack(pady=6)
        green_w = 420 * (chance/100)
        canvas.create_rectangle(0,0,green_w,40, fill="#2ecc71", outline="")
        canvas.create_rectangle(green_w,0,420,40, fill="#c0392b", outline="")
        indicator = canvas.create_rectangle(0,0,10,40, fill="#fff", outline="#000")
        steps = 80
        current = 0
        direction = 1
        def move():
            nonlocal current, direction
            t = current / steps
            x = int( (420-10) * (0.5*(1-math.cos(math.pi * t))) )
            canvas.coords(indicator, x, 0, x+10, 40)
            current += 1
            if current <= steps:
                prog_win.after(12, move)
            else:
                final_x = (canvas.coords(indicator)[0] + canvas.coords(indicator)[2]) / 2
                success = final_x <= green_w
                if success:
                    next_r = get_next_rarity(itm["rarity"])
                    if next_r == itm["rarity"]:
                        state["balance"] += int(itm["price"]*0.5)
                        messagebox.showinfo("Успех", f"Улучшение прошло, но более высокой редкости нет получено {int(itm['price']*0.5)}$ компенсации.")
                    else:
                        new_item = get_random_item_by_rarity(next_r)
                        state["inventory"][idx] = new_item
                        messagebox.showinfo("Успех", f"Скин улучшен получено: {new_item['name']} ({new_item['rarity']})")
                else:
                    lost = state["inventory"].pop(idx)
                    messagebox.showinfo("Неудача", f"Промах — предмет {lost['name']} утерян")
                prog_win.destroy()
                win.destroy()
                refresh_ui()
        move()

    ttk.Button(win, text="Сделать попытку", command=try_upgrade).pack(pady=6)

def open_contracts_window():
    if len(state["inventory"]) < 3:
        messagebox.showerror("Ошибка", "Нужно как минимум 3 предмета в инвентаре")
        return
    win = tk.Toplevel(root)
    win.title("Контракты")
    win.geometry("520x420")

    ttk.Label(win, text="Выбери ровно 3 предмета одной редкости для контракта:").pack(pady=6)
    tree = ttk.Treeview(win, columns=("rarity","price"), show="headings", selectmode="extended")
    tree.heading("rarity", text="Редкость")
    tree.heading("price", text="Цена")
    tree.pack(fill="both", expand=True, padx=8, pady=6)

    for i,itm in enumerate(state["inventory"]):
        tree.insert("", "end", iid=str(i), values=(itm["rarity"], f"{itm['price']}$"), text=itm["name"])

    def do_contract():
        sel = tree.selection()
        if len(sel) != 3:
            messagebox.showerror("Ошибка", "Выберите ровно 3 предмета.")
            return
        rarities = [state["inventory"][int(s)]["rarity"] for s in sel]
        if not all(r == rarities[0] for r in rarities):
            messagebox.showerror("Ошибка", "Все 3 предмета должны быть одной редкости.")
            return
        base_r = rarities[0]
        next_r = get_next_rarity(base_r)
        for s in sorted(sel, key=lambda x:int(x), reverse=True):
            idx = int(s)
            state["inventory"].pop(idx)
        reward = get_random_item_by_rarity(next_r)
        add_to_inventory(reward)
        messagebox.showinfo("Контракт", f"Контракт выполнен получено: {reward['name']} ({reward['rarity']})")
        win.destroy()
        refresh_ui()

    ttk.Button(win, text="Обменять 3->1", command=do_contract).pack(pady=6)

def open_battle_pass_window():
    win = tk.Toplevel(root)
    win.title("Battle Pass")
    win.geometry("640x420")

    ttk.Label(win, text="Battle Pass", font=("Arial",14,"bold")).pack(pady=6)
    info = ttk.Label(win, text=f"Уровень: {state['bp_level']}  |  XP: {state['bp_xp']}/{BP_XP_PER_LEVEL}")
    info.pack(pady=4)

    p = ttk.Progressbar(win, maximum=BP_XP_PER_LEVEL, value=state['bp_xp'], length=500)
    p.pack(pady=6)

    frame = ttk.Frame(win)
    frame.pack(fill="both", expand=True, padx=10, pady=6)
    canvas = tk.Canvas(frame)
    scrollbar = ttk.Scrollbar(frame, orient="vertical", command=canvas.yview)
    scroll_frame = ttk.Frame(canvas)

    scroll_frame.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0,0), window=scroll_frame, anchor="nw")
    canvas.configure(yscrollcommand=scrollbar.set)

    canvas.pack(side="left", fill="both", expand=True)
    scrollbar.pack(side="right", fill="y")

    for lvl in range(1, BATTLE_PASS_TIERS+1):
        fr = ttk.Frame(scroll_frame, relief="ridge", padding=6)
        fr.pack(fill="x", padx=6, pady=4)
        reward = BP_REWARDS[lvl]
        text = f"Level {lvl}: {reward[0]} x{reward[1]}"
        ttk.Label(fr, text=text).pack(side="left")
        btn = ttk.Button(fr, text="Забрать", state="normal" if state["bp_level"]>=lvl and lvl not in state["claimed_bp"] else "disabled",
                         command=partial(claim_bp_reward, lvl))
        btn.pack(side="right")

def claim_bp_reward(lvl):
    if lvl in state["claimed_bp"]:
        messagebox.showerror("Ошибка", "Уже забрано.")
        return
    if state["bp_level"] < lvl:
        messagebox.showerror("Ошибка", "Требуется более высокий уровень.")
        return
    reward = BP_REWARDS.get(lvl)
    if reward:
        if reward[0] == "Coins":
            state["balance"] += reward[1]
        elif reward[0] == "Case Voucher":
            state["owned_cases"][f"voucher_{lvl}"] = state["owned_cases"].get(f"voucher_{lvl}", 0) + 1
        state["claimed_bp"].append(lvl)
        messagebox.showinfo("Награда", f"Получено: {reward[0]} x{reward[1]}")
    refresh_ui()

def open_shop_window():
    win = tk.Toplevel(root)
    win.title("Магазин")
    win.geometry("520x320")
    ttk.Label(win, text="Магазин", font=("Arial",12,"bold")).pack(pady=6)
    ttk.Button(win, text="Купить +500 XP (10$)", command=lambda: buy_xp(10, 500)).pack(pady=6)
    ttk.Button(win, text="Купить батл-пас (все уровни, 5000$)", command=buy_full_bp).pack(pady=6)
    ttk.Button(win, text="Закрыть", command=win.destroy).pack(pady=8)

def buy_xp(cost, xp):
    if state["balance"] < cost:
        messagebox.showerror("Ошибка", "Недостаточно средств.")
        return
    state["balance"] -= cost
    gain_bp_xp(xp)
    refresh_ui()

def buy_full_bp():
    cost = 5000
    if state["balance"] < cost:
        messagebox.showerror("Ошибка", "Недостаточно средств.")
        return
    state["balance"] -= cost
    while state["bp_level"] < BATTLE_PASS_TIERS:
        state["bp_level"] += 1
    messagebox.showinfo("Покупка", "Батл-пас активирован все уровни открыты (требуется забрать награды)")
    refresh_ui()

def refresh_ui():
    balance_label.config(text=f"Баланс: {state['balance']}$")

menubar = tk.Menu(root)
game_menu = tk.Menu(menubar, tearoff=0)
game_menu.add_command(label="Инвентарь", command=open_inventory)
game_menu.add_command(label="Battle Pass", command=open_battle_pass_window)
game_menu.add_command(label="Магазин", command=open_shop_window)
game_menu.add_separator()
game_menu.add_command(label="Сохранить", command=save_state)
game_menu.add_command(label="Выйти", command=root.quit)
menubar.add_cascade(label="Игра", menu=game_menu)
root.config(menu=menubar)

load_state()
populate_cases()
refresh_ui()

right_panel = ttk.Frame(root, padding=8)
right_panel.pack(side="right", fill="y", padx=6, pady=6)

ttk.Label(right_panel, text="Быстрые:", font=("Arial",11,"bold")).pack(pady=6)
ttk.Button(right_panel, text="Открыть инвентарь", command=open_inventory).pack(fill="x", pady=4)
ttk.Button(right_panel, text="Battle Pass", command=open_battle_pass_window).pack(fill="x", pady=4)
ttk.Button(right_panel, text="Магазин", command=open_shop_window).pack(fill="x", pady=4)

def on_closing():
    save_state()
    root.destroy()

root.protocol("WM_DELETE_WINDOW", on_closing)

root.mainloop()