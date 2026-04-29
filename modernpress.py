import time
import os
import json
import platform
import subprocess
import threading
import tkinter as tk
from tkinter import simpledialog, messagebox

# =====================
# 🔐 НАСТРОЙКИ
# =====================

APP_PASSWORD = "10121492"   # <-- пароль входа

WATCH_FOLDER = "/Users/" + os.getlogin() + "/Desktop/input"
SETTINGS_FILE = "settings.json"

running = False
processed_count = 0
known_files = set()

# =====================
# 📦 НАСТРОЙКИ
# =====================

def load_settings():
    if os.path.exists(SETTINGS_FILE):
        with open(SETTINGS_FILE, "r") as f:
            return json.load(f)
    return {"x": 100, "y": 100, "printer": ""}

def save_settings(data):
    with open(SETTINGS_FILE, "w") as f:
        json.dump(data, f)

settings = load_settings()

# =====================
# 🖨 ПРИНТЕРЫ
# =====================

def get_printers():
    try:
        result = subprocess.check_output(["lpstat", "-p"]).decode()
        printers = []
        for line in result.split("\n"):
            if line.startswith("printer"):
                printers.append(line.split()[1])
        return printers
    except:
        return []

# =====================
# 🖨 ПЕЧАТЬ
# =====================

def print_file(file_path):
    global processed_count
    processed_count += 1

    print("🖨 Печать:", file_path)
    print("📐 X:", settings["x"], "Y:", settings["y"])

    if platform.system() == "Darwin":
        if settings.get("printer"):
            subprocess.run(["lp", "-d", settings["printer"], file_path])
        else:
            subprocess.run(["lp", file_path])

# =====================
# 🔄 СЛЕЖЕНИЕ
# =====================

def watch_folder():
    global known_files, running

    while True:
        if running:
            files = set(os.listdir(WATCH_FOLDER))
            new_files = files - known_files

            for file in new_files:
                if file.lower().endswith((".jpg", ".png", ".jpeg")):
                    full_path = os.path.join(WATCH_FOLDER, file)
                    print_file(full_path)

            known_files = files

        time.sleep(2)

# =====================
# 🖥 UI
# =====================

def start_app():
    global running, settings

    def start():
        global running
        running = True
        print("▶ START")

    def stop():
        global running
        running = False
        result_label.config(
            text=f"Всего обработано файлов: {processed_count}"
        )
        print("⛔ STOP")

    def save():
        settings["x"] = int(entry_x.get())
        settings["y"] = int(entry_y.get())
        settings["printer"] = printer_var.get()
        save_settings(settings)
        print("💾 Сохранено:", settings)

    root = tk.Tk()
    root.title("ModernPress")

    tk.Label(root, text="ModernPress").pack()

    tk.Label(root, text="X").pack()
    entry_x = tk.Entry(root)
    entry_x.insert(0, settings["x"])
    entry_x.pack()

    tk.Label(root, text="Y").pack()
    entry_y = tk.Entry(root)
    entry_y.insert(0, settings["y"])
    entry_y.pack()

    tk.Label(root, text="Printer").pack()

    printer_var = tk.StringVar()
    printer_menu = tk.OptionMenu(root, printer_var, "")
    printer_menu.pack()

    def refresh_printers():
        menu = printer_menu["menu"]
        menu.delete(0, "end")

        printers = get_printers()
        for p in printers:
            menu.add_command(label=p, command=lambda v=p: printer_var.set(v))

        if printers:
            printer_var.set(printers[0])

    tk.Button(root, text="Refresh printers", command=refresh_printers).pack()
    tk.Button(root, text="Save", command=save).pack()
    tk.Button(root, text="START", command=start).pack()
    tk.Button(root, text="STOP", command=stop).pack()

    result_label = tk.Label(root, text="Всего обработано файлов: 0")
    result_label.pack()

    tk.Label(root, text="Property of ModernPress").pack(side="bottom")

    refresh_printers()
    root.mainloop()

# =====================
# 🔐 ПАРОЛЬ ПЕРЕД ЗАПУСКОМ
# =====================

def login():
    root = tk.Tk()
    root.withdraw()

    pwd = simpledialog.askstring("ModernPress", "Введите пароль:", show="*")

    if pwd != APP_PASSWORD:
        messagebox.showerror("ModernPress", "Неверный пароль")
        exit()

    root.destroy()

# =====================
# 🚀 ЗАПУСК
# =====================

login()

threading.Thread(target=watch_folder, daemon=True).start()
start_app()