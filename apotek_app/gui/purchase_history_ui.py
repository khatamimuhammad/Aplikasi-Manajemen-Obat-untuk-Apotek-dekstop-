import tkinter as tk
from tkinter import ttk, filedialog
import json
import os
from openpyxl import Workbook
from datetime import datetime

HISTORY_FILE = "data/riwayat_pembelian.json"

def show_history():
    root = tk.Toplevel()
    root.title("Riwayat Pembelian")
    root.geometry("800x500")
    root.resizable(False, False)

    tk.Label(root, text="Riwayat Pembelian Obat", font=("Segoe UI", 14, "bold")).pack(pady=10)

    columns = ("Waktu", "Kode", "Nama", "Jumlah", "Total")
    tree = ttk.Treeview(root, columns=columns, show="headings", height=15)
    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=140)
    tree.pack(fill="both", expand=True, padx=20, pady=10)

    scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
    scrollbar.place(in_=tree, relx=1.0, rely=0, relheight=1.0, anchor='ne')
    tree.configure(yscrollcommand=scrollbar.set)

    data = []
    if os.path.exists(HISTORY_FILE):
        with open(HISTORY_FILE, "r") as f:
            data = json.load(f)
            for entry in data:
                tree.insert('', tk.END, values=(
                    entry.get("waktu"),
                    entry.get("kode"),
                    entry.get("nama"),
                    entry.get("jumlah"),
                    f"Rp{entry.get('total'):,}"
                ))
    else:
        tk.Label(root, text="Belum ada data riwayat.", fg="red").pack()

    def export_to_excel():
        if not data:
            return
        file_path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not file_path:
            return
        wb = Workbook()
        ws = wb.active
        ws.title = "Riwayat Pembelian"
        ws.append(columns)
        for entry in data:
            ws.append([
                entry.get("waktu"),
                entry.get("kode"),
                entry.get("nama"),
                entry.get("jumlah"),
                entry.get("total")
            ])
        wb.save(file_path)

    tk.Button(root, text="Export ke Excel", command=export_to_excel, bg="#2196F3", fg="white").pack(pady=5)

    root.mainloop()