import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog
import json
import os
from openpyxl import Workbook
from datetime import datetime
from utils.pdf_generator import cetak_nota


HISTORY_FILE = "data/riwayat_pembelian.json"

def hapus_transaksi_by_id(id_transaksi):
    if not os.path.exists(HISTORY_FILE):
        return
    with open(HISTORY_FILE, "r") as f:
        try:
            data = json.load(f)
        except json.JSONDecodeError:
            return
    data_disimpan = [d for d in data if d.get("id_transaksi") != id_transaksi]
    with open(HISTORY_FILE, "w") as f:
        json.dump(data_disimpan, f, indent=2)

def show_kasir_history(nama_kasir="Kasir", parent_window=None):
    root = tk.Toplevel(parent_window)
    root.title(f"Riwayat Pembelian - {nama_kasir}")
    root.geometry("1250x700")
    root.configure(bg="white")
    root.transient(parent_window)
    root.grab_set()
    root.focus_set()

    # === Filter Atas ===
    filter_frame = tk.Frame(root, bg="white")
    filter_frame.pack(pady=(15, 5))

    tk.Label(filter_frame, text="Filter Tanggal (YYYY-MM-DD):", bg="white").grid(row=0, column=0, padx=5)
    date_var = tk.StringVar()
    tk.Entry(filter_frame, textvariable=date_var, width=15).grid(row=0, column=1, padx=5)

    tk.Label(filter_frame, text="Cari Nama Obat:", bg="white").grid(row=0, column=2, padx=5)
    search_var = tk.StringVar()
    tk.Entry(filter_frame, textvariable=search_var, width=20).grid(row=0, column=3, padx=5)

    tree = ttk.Treeview(root, columns=("ID", "Waktu", "Total", "Jumlah Item", "Aksi"), show="headings", height=18)
    for col in tree["columns"]:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=190 if col != "Aksi" else 100)
    tree.pack(fill="both", expand=True, padx=20, pady=(10, 10))

    scrollbar = ttk.Scrollbar(root, orient="vertical", command=tree.yview)
    scrollbar.place(in_=tree, relx=1.0, rely=0, relheight=1.0, anchor='ne')
    tree.configure(yscrollcommand=scrollbar.set)

    transaksi_map = {}

    def refresh_table():
        tree.delete(*tree.get_children())
        transaksi_map.clear()
        tanggal_filter = date_var.get().strip()
        search_filter = search_var.get().lower().strip()

        if os.path.exists(HISTORY_FILE):
            with open(HISTORY_FILE, "r") as f:
                try:
                    all_data = json.load(f)
                    for entry in all_data:
                        if entry.get("kasir") != nama_kasir:
                            continue
                        waktu = entry.get("waktu", "-")
                        nama_obat = entry.get("nama", "").lower()
                        if tanggal_filter and not waktu.startswith(tanggal_filter):
                            continue
                        if search_filter and search_filter not in nama_obat:
                            continue
                        trx_id = entry.get("id_transaksi", "-")
                        if trx_id not in transaksi_map:
                            transaksi_map[trx_id] = []
                        transaksi_map[trx_id].append(entry)

                    for trx_id, items in transaksi_map.items():
                        waktu = items[0].get("waktu", "-")
                        total = sum(i.get("total", 0) for i in items)
                        tree.insert('', tk.END, values=(
                            trx_id, waktu, f"Rp{total:,}", f"{len(items)} item", "Lihat"
                        ))
                except:
                    messagebox.showerror("Error", "Gagal membaca file riwayat.")

    tk.Button(filter_frame, text="Terapkan Filter", command=refresh_table,
              bg="#03A9F4", fg="white").grid(row=0, column=4, padx=10)

    refresh_table()

    def export_to_excel():
        if not transaksi_map:
            return
        path = filedialog.asksaveasfilename(defaultextension=".xlsx", filetypes=[("Excel files", "*.xlsx")])
        if not path:
            return
        wb = Workbook()
        ws = wb.active
        ws.title = "Riwayat Pembelian"
        ws.append(["ID Transaksi", "Waktu", "Kode", "Nama", "Jumlah", "Total", "Kasir"])
        for trx_id, items in transaksi_map.items():
            for d in items:
                ws.append([
                    d.get("id_transaksi"), d.get("waktu", "-"),
                    d.get("kode"), d.get("nama"), d.get("jumlah"),
                    d.get("total"), d.get("kasir")
                ])
        wb.save(path)
        messagebox.showinfo("Export", "Berhasil diekspor ke Excel.")

    def cetak_nota_per_transaksi():
        selected = tree.selection()
        if not selected:
            messagebox.showerror("Pilih Transaksi", "Pilih salah satu transaksi untuk dicetak.")
            return
        trx_id = tree.item(selected[0])["values"][0]
        items = transaksi_map.get(trx_id, [])
        if not items:
            messagebox.showwarning("Tidak Ditemukan", f"Transaksi ID {trx_id} tidak ditemukan.")
            return

        parsed_items = []
        for d in items:
            nama = d.get("nama", "-")
            jumlah_str = d.get("jumlah", "0")
            jumlah = int(jumlah_str.split()[0])
            satuan = jumlah_str.split()[1] if len(jumlah_str.split()) > 1 else ""
            total = int(d.get("total", 0))
            harga = total // jumlah if jumlah else total
            parsed_items.append({
                "nama": f"{nama} ({satuan})",
                "jumlah": jumlah,
                "harga": harga
            })

        path_pdf = cetak_nota({"items": parsed_items})
        messagebox.showinfo("Cetak Nota", f"Berhasil cetak transaksi ID: {trx_id}")
        try:
            os.startfile(path_pdf)
        except:
            print("Tidak bisa membuka file PDF otomatis")

    def hapus_transaksi():
        selected = tree.selection()
        if not selected:
            messagebox.showwarning("Pilih Transaksi", "Silakan pilih transaksi yang ingin dihapus.")
            return
        trx_id = tree.item(selected[0])["values"][0]
        if messagebox.askyesno("Konfirmasi", f"Hapus semua data transaksi ID: {trx_id}?"):
            hapus_transaksi_by_id(trx_id)
            messagebox.showinfo("Berhasil", f"Transaksi ID {trx_id} dihapus.")
            refresh_table()

    btn_frame = tk.Frame(root, bg="white")
    btn_frame.pack(pady=(10, 20))

    tk.Button(btn_frame, text="Export ke Excel", command=export_to_excel,
              bg="#2196F3", fg="white", width=20).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Cetak Nota", command=cetak_nota_per_transaksi,
              bg="#4CAF50", fg="white", width=20).pack(side="left", padx=10)
    tk.Button(btn_frame, text="Hapus Transaksi", command=hapus_transaksi,
              bg="red", fg="white", width=20).pack(side="left", padx=10)

    def on_close():
        root.grab_release()
        root.destroy()

    root.protocol("WM_DELETE_WINDOW", on_close)

    tk.Button(root, text="Kembali", command=on_close,
              bg="gray", fg="white", width=15).pack(pady=(0, 20))