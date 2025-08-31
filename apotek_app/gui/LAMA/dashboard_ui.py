
import tkinter as tk
from tkinter import ttk, messagebox
import json, os
from datetime import datetime
import matplotlib.pyplot as plt
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from collections import defaultdict

def show_dashboard(root_window):
    win = tk.Toplevel(root_window)
    win.title("Dashboard Apotek")
    win.geometry("900x600")
    win.configure(bg="white")

    title = tk.Label(win, text="DASHBOARD INTERAKTIF", font=("Segoe UI", 16, "bold"), bg="white", fg="#333")
    title.pack(pady=10)

    tab = ttk.Notebook(win)
    tab.pack(expand=1, fill="both")

    # ========== Tab Grafik Penjualan ==========
    frame_sales = tk.Frame(tab, bg="white")
    tab.add(frame_sales, text="📈 Penjualan Mingguan")

    penjualan_data = defaultdict(lambda: {"transaksi": 0, "pendapatan": 0})
    if os.path.exists("data/riwayat_pembelian.json"):
        with open("data/riwayat_pembelian.json", "r") as f:
            try:
                data = json.load(f)
                for d in data:
                    tgl = d.get("tanggal", "")
                    if not tgl: continue
                    dt = datetime.strptime(tgl, "%Y-%m-%d")
                    minggu = dt.strftime("Minggu %Y-%m-%d")
                    penjualan_data[minggu]["transaksi"] += 1
                    penjualan_data[minggu]["pendapatan"] += d.get("total", 0)
            except:
                pass

    weeks = list(sorted(penjualan_data.keys()))
    total = [penjualan_data[w]["pendapatan"] for w in weeks]

    fig1, ax1 = plt.subplots(figsize=(7, 4))
    ax1.bar(weeks, total, color="#42A5F5")
    ax1.set_title("Total Pendapatan per Minggu")
    ax1.set_ylabel("Rp")
    ax1.set_xticklabels(weeks, rotation=30, ha="right")

    canvas1 = FigureCanvasTkAgg(fig1, master=frame_sales)
    canvas1.draw()
    canvas1.get_tk_widget().pack(fill="both", expand=True)

    # ========== Tab Grafik Stok ==========
    frame_stock = tk.Frame(tab, bg="white")
    tab.add(frame_stock, text="📊 Komposisi Stok Obat")

    stok_data = {"strip": 0, "botol": 0, "box": 0}
    if os.path.exists("data/obat.json"):
        with open("data/obat.json", "r") as f:
            try:
                data = json.load(f)
                for ob in data:
                    stok = ob.get("stok", {})
                    for k in stok_data:
                        stok_data[k] += stok.get(k, 0)
            except:
                pass

    fig2, ax2 = plt.subplots(figsize=(5, 5))
    labels = list(stok_data.keys())
    values = list(stok_data.values())
    colors = ["#66BB6A", "#FFA726", "#AB47BC"]
    ax2.pie(values, labels=labels, autopct="%1.1f%%", startangle=90, colors=colors)
    ax2.set_title("Distribusi Stok Obat")

    canvas2 = FigureCanvasTkAgg(fig2, master=frame_stock)
    canvas2.draw()
    canvas2.get_tk_widget().pack(fill="both", expand=True)

    # ========== Footer ==========
    tk.Button(win, text="Tutup", command=win.destroy, bg="gray", fg="white", width=12).pack(pady=10)
