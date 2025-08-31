import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
import os

from gui.admin_ui import show_admin_ui
from gui.kasir_ui import show_kasir_ui
from utils.io_handler import load_data

# ========= Warna Tema ========== #
PRIMARY_COLOR = "#008069"
ACCENT_COLOR = "#4CAF50"
BG_COLOR = "white"

# ========= Path Logo ========== #
logo_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'APOTRACK.png')

# ========= Styling Theme ========= #
def apply_theme(widget):
    style = ttk.Style(widget)
    style.theme_use("clam")
    style.configure("TButton", font=("Segoe UI", 10, "bold"), background=PRIMARY_COLOR,
                    foreground="white", padding=6, relief="flat")
    style.map("TButton", background=[("active", "#006655")])
    style.configure("TLabel", font=("Segoe UI", 10), background="white")
    style.configure("TEntry", font=("Segoe UI", 10), padding=4)
    style.configure("TCombobox", font=("Segoe UI", 10), fieldbackground="white", background="white")
    style.map("TCombobox", fieldbackground=[('readonly', 'white')], background=[('readonly', 'white')])

def styled_button(master, text, command, bg=PRIMARY_COLOR, fg="white", **kwargs):
    return tk.Button(master, text=text, command=command, bg=bg, fg=fg,
                     font=("Segoe UI", 10, "bold"), relief="flat",
                     activebackground="#006655", activeforeground="white",
                     cursor="hand2", padx=10, pady=6, **kwargs)

def show_login_ui():
    root = tk.Tk()
    root.iconphoto(False, tk.PhotoImage(file="assets/MPC.png"))
    apply_theme(root)
    root.title("MPC - Management Pharmacy Control")
    root.configure(bg=BG_COLOR)
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    root.state('zoomed')  
    # root.geometry(f"{screen_width}x{screen_height}+0+0")

    logo_title = tk.Frame(root, bg=BG_COLOR)
    logo_title.pack(pady=(50, 30))

    try:
        logo_img = Image.open(logo_path).resize((180, 180))
        logo_tk = ImageTk.PhotoImage(logo_img)
        tk.Label(logo_title, image=logo_tk, bg=BG_COLOR).pack(pady=(0, 10))
        logo_title.image = logo_tk
    except:
        pass

    tk.Label(logo_title, text="Management Pharmacy Control", font=("Segoe UI", 16, "bold"),
             bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=(0, 5))

    tk.Label(logo_title, text="Kelola Obat & Transaksi Apotek Anda dengan Mudah",
             font=("Segoe UI", 13), bg=BG_COLOR, fg="#222").pack(pady=(0, 20))

    # ===== Drop Shadow Palsu ===== #
    shadow_frame = tk.Frame(root, bg="#006655")
    shadow_frame.place(relx=0.5, rely=0.62, anchor="center", width=540, height=330)

    card_frame = tk.Frame(root, bg="white")
    card_frame.place(relx=0.5, rely=0.62, anchor="center", width=530, height=320)

    form_frame = tk.Frame(card_frame, bg="white", padx=40, pady=30)
    form_frame.pack(expand=True)

    def make_label_entry(text, row, show=None):
        tk.Label(form_frame, text=text, font=("Segoe UI", 11), bg="white", anchor="w")\
            .grid(row=row, column=0, sticky="w", pady=10)
        ent = tk.Entry(form_frame, font=("Segoe UI", 11), show=show,
                       relief="solid", bd=1, bg="#f9f9f9", width=30)
        ent.grid(row=row, column=1, pady=10, padx=10)
        return ent

    entry_user = make_label_entry("Username", 0)
    entry_pass = make_label_entry("Password", 1, show="*")

    tk.Label(form_frame, text="Login sebagai", font=("Segoe UI", 11),
             bg="white", anchor="w").grid(row=2, column=0, sticky="w", pady=10)
    role_var = tk.StringVar()
    combo = ttk.Combobox(form_frame, textvariable=role_var, font=("Segoe UI", 11),
                         values=["admin", "kasir"], state="readonly", width=28)
    combo.grid(row=2, column=1, pady=10, padx=10)

    def set_placeholder(entry, text):
        entry.insert(0, text)
        entry.config(fg="gray")
        def on_focus_in(e):
            if entry.get() == text:
                entry.delete(0, tk.END)
                entry.config(fg="black")
        def on_focus_out(e):
            if entry.get() == "":
                entry.insert(0, text)
                entry.config(fg="gray")
        entry.bind("<FocusIn>", on_focus_in)
        entry.bind("<FocusOut>", on_focus_out)

    set_placeholder(entry_user, "Masukkan username")
    set_placeholder(entry_pass, "Masukkan password")

    tk.Button(
        card_frame,
        text="Login",
        command=lambda: login(root, entry_user, entry_pass, role_var),
        font=("Segoe UI", 11, "bold"),
        bg=PRIMARY_COLOR,
        fg="white",
        relief="flat",
        activebackground="#006655",
        cursor="hand2",
        width=20,     # <- Lebar tombol
        height=2      # <- Tinggi tombol
    ).pack(pady=(0, 40))  # Atur jarak atas & bawah tombol

    root.mainloop()

def login(root, entry_user, entry_pass, role_var):
    user, pw, role = entry_user.get().strip(), entry_pass.get().strip(), role_var.get().strip()
    if not all([user, pw, role]):
        messagebox.showerror("Error", "Lengkapi semua kolom.")
        return
    try:
        root.withdraw()
        if role == "admin" and user == "admin" and pw == "admin123":
            show_admin_ui(load_data(), root)
        elif role == "kasir" and user == "kasir" and pw == "kasir123":
            show_kasir_ui(load_data(), root, kasir_name=user)
        else:
            raise ValueError("Username atau password salah.")
    except Exception as e:
        messagebox.showerror("Login Gagal", str(e))
        root.deiconify()

def show_splash_screen():
    splash = tk.Tk()
    splash.overrideredirect(True)

    # Posisi tengah otomatis berdasarkan layar
    screen_width = splash.winfo_screenwidth()
    screen_height = splash.winfo_screenheight()
    splash_width, splash_height = 500, 300
    pos_x = (screen_width - splash_width) // 2
    pos_y = (screen_height - splash_height) // 2
    splash.geometry(f"{splash_width}x{splash_height}+{pos_x}+{pos_y}")

    splash.configure(bg=BG_COLOR)

    try:
        splash_logo = Image.open(logo_path).resize((100, 100))
        splash_logo_tk = ImageTk.PhotoImage(splash_logo)
        tk.Label(splash, image=splash_logo_tk, bg=BG_COLOR).pack(pady=(40, 10))
        splash.image = splash_logo_tk
    except:
        pass

    tk.Label(splash, text="MPC - Management Pharmacy Control", font=("Segoe UI", 14, "bold"), bg=BG_COLOR, fg=PRIMARY_COLOR).pack(pady=(0, 5))
    tk.Label(splash, text="Loading...", font=("Segoe UI", 12), bg=BG_COLOR, fg="#666").pack(pady=10)

    progress = ttk.Progressbar(splash, orient="horizontal", length=250, mode="determinate")
    progress.pack(pady=(20, 30))
    progress.start(10)

    def transition():
        splash.destroy()
        show_login_ui()

    splash.after(1500, transition)
    splash.mainloop()

# === Alias untuk Main === #
start_login = show_splash_screen
