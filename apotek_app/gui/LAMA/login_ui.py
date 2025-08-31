import tkinter as tk

from tkinter import ttk

def apply_theme(widget):
    style = ttk.Style(widget)
    style.theme_use("clam")
    style.configure("TButton", font=("Segoe UI", 10, "bold"), background="#008069", foreground="white", padding=6, relief="flat")
    style.map("TButton", background=[("active", "#006655")])
    style.configure("TLabel", font=("Segoe UI", 10), background="white")
    style.configure("TEntry", font=("Segoe UI", 10), padding=4)
    style.configure("TCombobox", font=("Segoe UI", 10), fieldbackground="white", background="white")
    style.map("TCombobox", fieldbackground=[('readonly', 'white')], background=[('readonly', 'white')])

def styled_button(master, text, command, bg="#008069", fg="white", **kwargs):
    return tk.Button(master, text=text, command=command, bg=bg, fg=fg, font=("Segoe UI", 10, "bold"), relief="flat",
                     activebackground="#006655", activeforeground="white", cursor="hand2", padx=10, pady=6, **kwargs)

from tkinter import messagebox, ttk
from PIL import Image, ImageTk
import os

from gui.admin_ui import show_admin_ui
from gui.kasir_ui import show_kasir_ui
from utils.io_handler import load_data, load_file

# ========= Warna Tema ========== #
PRIMARY_COLOR = "#008069"  # Hijau Toska Gelap
ACCENT_COLOR = "#4CAF50"
BG_COLOR = "white"

# ========= Path Logo ========== #
logo_path = os.path.join(os.path.dirname(__file__), '..', 'assets', 'APOTRACK.png')


def show_login_ui():
    root = tk.Tk()
    apply_theme(root)
    root.title("Login")
    root.configure(bg=BG_COLOR)
    root.overrideredirect(False)

    def restore_window(event=None):
        try:
            root.deiconify()
            root.lift()
            root.focus_force()
        except:
            pass

    root.bind("<Map>", restore_window)

    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()
    custom_width = 1600
    custom_height = 1000
    fullscreen_mode = True
    root.geometry(f"{screen_width}x{screen_height}+0+0")

    # ========== TITLE BAR  ========== #

    def minimize_window():
        root.overrideredirect(False)
        root.iconify()

    def toggle_fullscreen():
        nonlocal fullscreen_mode
        if fullscreen_mode:
            root.geometry(f"{custom_width}x{custom_height}+0+0")
            fullscreen_mode = False
        else:
            root.geometry(f"{screen_width}x{screen_height}+0+0")
            fullscreen_mode = True




# === Logo dan Judul Aplikasi === #
    logo_title = tk.Frame(root, bg=BG_COLOR)
    logo_title.pack(pady=(25, 30))  # jarak atas–bawah blok logo + teks diperlebar

    # Logo tampil duluan (ukuran diperbesar)
    try:
        logo_large = Image.open(logo_path).resize((200, 200))  # dari 170x170 → 200x200
        logo_large_tk = ImageTk.PhotoImage(logo_large)
        tk.Label(logo_title, image=logo_large_tk, bg=BG_COLOR).pack(pady=(0, 10))  # jarak ke teks sambutan
    except:
        pass

    # Teks sambutan berada di bawah logo, tapi masih dalam satu blok logo_title
    tk.Label(logo_title, text="Kelola Obat & Transaksi Apotek Anda dengan Mudah",
            font=("Segoe UI", 12, "bold"), bg=BG_COLOR, fg="#444").pack(pady=(0, 10))

    # === Form Login === #
    card = tk.Frame(root, bg="white", bd=1, relief="solid")
    card.pack(pady=(0, 30))  # jarak bawah diperlebar sedikit

    # Form frame di dalam kartu login
    form_frame = tk.Frame(card, bg=BG_COLOR, padx=60, pady=40)
    form_frame.pack()

    def make_label_entry(text, row, show=None):
        tk.Label(form_frame, text=text, font=("Segoe UI", 12), bg=BG_COLOR)\
            .grid(row=row, column=0, sticky="w", pady=10)
        ent = tk.Entry(form_frame, font=("Segoe UI", 12), show=show,
                       relief="solid", bd=1, bg="white", width=30)
        ent.grid(row=row, column=1, pady=10, padx=10)
        return ent

    entry_user = make_label_entry("Username", 0)
    entry_pass = make_label_entry("Password", 1, show="*")
    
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

    # Terapkan placeholder ke username dan password
    set_placeholder(entry_user, "Masukkan username")
    set_placeholder(entry_pass, "Masukkan password")

    tk.Label(form_frame, text="Login sebagai", font=("Segoe UI", 12), bg=BG_COLOR)\
        .grid(row=2, column=0, sticky="w", pady=10)

    role_var = tk.StringVar()

    # Ganti style Combobox jadi putih (tidak biru Windows)
    style = ttk.Style()
    style.theme_use("default")
    style.configure("TCombobox", fieldbackground="white", background="white")

    ttk.Combobox(form_frame, textvariable=role_var, font=("Segoe UI", 12),
                 values=["admin", "kasir"], state="readonly", width=28)\
        .grid(row=2, column=1, padx=10, pady=10)

    def login():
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


    tk.Button(
        card, text="Login", command=login,
        bg=ACCENT_COLOR, fg="white", font=("Segoe UI", 12, "bold"),
        relief="flat", width=28, height=2, cursor="hand2"
    ).pack(pady=(20, 15))
    
    root.mainloop()


# ======================= SPLASH SCREEN ======================= #
def show_splash_screen():
    splash = tk.Tk()
    splash.overrideredirect(True)
    splash.geometry("500x300+450+250")
    splash.configure(bg=BG_COLOR)

    try:
        splash_logo = Image.open(logo_path).resize((100, 100))
        splash_logo_tk = ImageTk.PhotoImage(splash_logo)
        tk.Label(splash, image=splash_logo_tk, bg=BG_COLOR).pack(pady=(40, 10))
    except:
        pass
    tk.Label(splash, text="Memuat sistem...",
             font=("Segoe UI", 12), bg=BG_COLOR, fg="#666").pack(pady=10)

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
