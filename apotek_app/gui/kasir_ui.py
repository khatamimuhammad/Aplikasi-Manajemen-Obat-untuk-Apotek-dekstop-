import tkinter as tk

from tkinter import ttk

from tkinter import ttk, messagebox, simpledialog
from datetime import datetime, timedelta
from uuid import uuid4
from collections import defaultdict
import json, os, pathlib
from PIL import Image, ImageTk

from utils.io_handler import save_file, save_data, save_history
from utils.io_handler import record_stock_in
from utils.pdf_generator import cetak_nota
from gui.table_view import create_table
from gui.kasir_history import show_kasir_history
from utils.io_handler import save_file, save_data
from utils.io_handler import (
    load_data, save_data,
    load_file, save_file,
    save_purchase_history, save_history,
    load_purchase_history
)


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


PRIMARY_COLOR = "#601313"  # Hijau Toska Gelap
ACCENT_COLOR = "#4CAF50"
BG_COLOR = "white"


def show_kasir_ui(obat_list, root_login, kasir_name="kasir"):
    root = tk.Toplevel(root_login)
    apply_theme(root)
    root.iconphoto(False, tk.PhotoImage(file="assets/MPC.png"))
    root.title("MPC - Management Pharmacy Control")
    root.configure(bg="white")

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
    # root.geometry(f"{screen_width}x{screen_height}+0+0")
    root.state('zoomed')

    root.update_idletasks()
    root_login.withdraw()


    # === HEADER HALAMAN =====================================================

    title_section = tk.Frame(root, bg="#BABABA", height=60)
    title_section.pack(fill="x")
    title_section.pack_propagate(False)  # agar tinggi tetap 60px

    # Label Judul
    tk.Label(
        title_section,
        text="KASIR",
        font=("Segoe UI", 16, "bold"),
        fg="black",
        bg="#BABABA"
    ).pack(side="left", padx=20)

    # Fungsi Logout
    def logout():
        root.withdraw()
        root_login.deiconify()
        root_login.state("zoomed")
        root_login.focus_force()

    # Load ikon logout
    try:
        img_logout = Image.open("assets/logout.png").resize((16, 16))
        icon_logout = ImageTk.PhotoImage(img_logout)
    except:
        icon_logout = None

    # Tombol Logout yang dirapikan
    btn_logout = tk.Button(
        title_section,
        text="🚪 Logout",
        image=icon_logout,
        compound="left",
        command=logout,
        bg="#5A5A5A",
        fg="white",
        font=("Segoe UI", 9, "bold"),
        relief="flat",
        bd=0,
        padx=8,
        pady=2,
        cursor="hand2"
    )
    btn_logout.image = icon_logout
    btn_logout.pack(side="right", padx=16, pady=14)


    # == TABEL OBAT ============================================================
    tree, _ = create_table(root)
    update_table(tree, obat_list)

    # == FORM PEMBELIAN ========================================================
    frame_beli = tk.LabelFrame(root, text="Belanja Obat",
                               padx=10, pady=10, bg= "#dcd6d6",
                               font=("Segoe UI", 10,"bold"))
    frame_beli.pack(pady=10, fill="x", padx=20)

    # === HEADER KOMPONEN FRAME BELI ===
    for i, txt in enumerate(("Search Obat", "Jumlah", "Tipe")):
        tk.Label(frame_beli, text=txt, bg="white",
                font=("Segoe UI", 10)).grid(row=0, column=i, padx=5, pady=5)

    # === KELAS AUTOCOMPLETE COMBOBOX ===
    class AutocompleteCombobox(ttk.Combobox):
        def set_completion_list(self, completion_list):
            self._completion_list = sorted(completion_list, key=str.lower)
            self.configure(values=self._completion_list)
            self.bind('<KeyRelease>', self._on_keyrelease)
            self.bind('<Return>', self._on_enter)
            self.bind('<<ComboboxSelected>>', self._on_select)

        def _on_keyrelease(self, event):
            typed = self.get().lower()
            if not typed:
                self.configure(values=self._completion_list)
            else:
                filtered = [item for item in self._completion_list if typed in item.lower()]
                self.configure(values=filtered)
            self.event_generate('<Down>')  # munculkan dropdown otomatis

        def _on_enter(self, event):
            typed = self.get().lower()
            matches = [item for item in self._completion_list if typed in item.lower()]
            if matches:
                self.set(matches[0])  # auto isi yang pertama cocok
                self.icursor(tk.END)
                self.event_generate("<<ComboboxSelected>>")  # trigger proses pemilihan

        def _on_select(self, event):
            self.icursor(tk.END)
            selected_value = self.get()
            print(f"Obat dipilih: {selected_value}")
            # Tambahkan logika pemrosesan lain di sini jika ingin tampilkan stok/harga

    # === INISIALISASI PILIHAN OBAT ===
    kode_var = tk.StringVar()
    kode_options = [f"{o['kode']} - {o['nama']}" for o in obat_list]

    acb = AutocompleteCombobox(frame_beli, textvariable=kode_var, width=35)
    acb.set_completion_list(kode_options)
    acb.grid(row=1, column=0, padx=5, pady=5)

    # === ENTRY JUMLAH OBAT ===
    jumlah_entry = tk.Entry(frame_beli, width=12)
    jumlah_entry.grid(row=1, column=1, padx=5, pady=5)

    # === COMBOBOX TIPE OBAT ===
    tipe_var = tk.StringVar(value="strip")
    ttk.Combobox(frame_beli, textvariable=tipe_var, width=12,
                values=["strip", "botol", "pcs", "tube", "unit", "box"]
                ).grid(row=1, column=2, padx=5, pady=5)


    # — tombol sejajar ---------------------------------------------------------
    button_frame = tk.Frame(frame_beli, bg="#BABABA")
    button_frame.grid(row=1, column=3, columnspan=2, padx=10, pady=5)

    tk.Button(button_frame, text="🛒 Tambah ke Keranjang",
              bg="#4CAF50", fg="white", width=22,
              command=lambda: tambah_ke_keranjang()
              ).pack(side="left", padx=5)

    # Tombol hapus belanja (kosongkan keranjang)
    def hapus_semua_keranjang():
        if not cart:
            messagebox.showinfo("Kosong", "Keranjang sudah kosong.")
            return
        if messagebox.askyesno("Konfirmasi", "Hapus semua item di keranjang?"):
            keranjang_tree.delete(*keranjang_tree.get_children())
            cart.clear()
            update_total_keranjang()

    tk.Button(button_frame, text="🗑️ Hapus Belanja",
              bg="#f44336", fg="white", width=18,
              command=hapus_semua_keranjang
              ).pack(side="left", padx=5)

    tk.Button(button_frame, text="📁 Riwayat",
              bg="#2196F3", fg="white", width=18,
              command=lambda: show_kasir_history(nama_kasir=kasir_name,
                                                 parent_window=root)
              ).pack(side="left", padx=5)
    
    tk.Button(button_frame, text="❌ Hapus Item",
              command=lambda: hapus_dari_keranjang(),
              bg="red", fg="white", width=18,
              ).pack(side="left", padx=5)

    tk.Button(button_frame, text="💵 Bayar & Cetak Nota",
              command=lambda: bayar(),
              bg="#FF9800", fg="white", width=22,
              ).pack(side="left", padx=5)



    # == TOTAL BELANJA =========================================================
    total_frame = tk.Frame(root, bg="white")
    total_frame.pack(pady=(10, 5))

    # Label teks deskriptif (hitam tebal)
    tk.Label(total_frame,
        text="Total Pembelian Terakhir:",
        font=("Segoe UI", 12, "bold"), bg="white", fg="black").pack(side="left")

    # Label nilai pembelian terakhir (hijau saja)
    total_last_var = tk.StringVar(value="Rp0")
    total_label = tk.Label(total_frame,
        textvariable=total_last_var,
        font=("Segoe UI", 12, "bold"), bg="white", fg="green")
    total_label.pack(side="left", padx=(5, 20))

    # Total Belanja
    tk.Label(total_frame, text="Total Belanja:", bg="white",
            font=("Segoe UI", 12, "bold"), fg="black").pack(side="left", padx=(40, 5))
    total_keranjang_var = tk.StringVar(value="Rp0")
    tk.Label(total_frame, textvariable=total_keranjang_var,
            font=("Segoe UI", 13, "bold"),
            fg="blue", bg="white").pack(side="left")


    # == KERANJANG =============================================================
    cart = []
    keranjang_tree = ttk.Treeview(root,
        columns=("Nama", "Jumlah", "Harga", "Subtotal"),
        show="headings", height=6, selectmode="extended")
    for col in keranjang_tree["columns"]:
        keranjang_tree.heading(col, text=col)
        keranjang_tree.column(col, width=220, anchor="center")
    keranjang_tree.pack(pady=10, padx=20, fill="x")


    # == FUNGSI PEMBANTU =======================================================
    def update_total_keranjang():
        total = sum(i["subtotal"] for i in cart)
        total_keranjang_var.set(f"Rp{total:,}")

    def tambah_ke_keranjang():
        kode_nama = kode_var.get().strip()
        jml_txt = jumlah_entry.get().strip()
        tipe = tipe_var.get().strip()

        if not kode_nama or not jml_txt:
            messagebox.showerror("Error", "Lengkapi data pembelian.")
            return

        try:
            jumlah = int(jml_txt)
            if jumlah <= 0:
                raise ValueError
        except ValueError:
            messagebox.showerror("Error", "Jumlah harus bilangan positif.")
            return

        kode = kode_nama.split(" - ")[0]

        for obat in obat_list:
            if obat["kode"] != kode:
                continue

            stok = obat.get("stok", {})
            harga = obat.get(f"harga_{tipe}", 0)
            stok_tersedia = stok.get(tipe, 0)

            # Jika stok tersedia langsung cukup
            if jumlah <= stok_tersedia:
                subtotal = jumlah * harga
                cart.append({
                    "kode": kode, "nama": obat["nama"],
                    "jumlah": jumlah, "tipe": tipe,
                    "harga": harga, "subtotal": subtotal
                })
                keranjang_tree.insert('', tk.END,
                    values=(obat["nama"], f"{jumlah} {tipe}",
                            f"Rp{harga:,}", f"Rp{subtotal:,}"))
                jumlah_entry.delete(0, tk.END)
                update_total_keranjang()
                return

            # ==== Coba konversi dari box ====
            strip_per_box = obat.get("strip_per_box", 0)
            box_stok = stok.get("box", 0)

            if tipe in ("strip", "unit", "pcs", "tube") and strip_per_box > 0 and box_stok > 0:
                total_dari_box = box_stok * strip_per_box
                if jumlah <= total_dari_box:
                    # Kurangi box yang akan dikonversi
                    box_dipakai = jumlah // strip_per_box
                    sisa_satuan = jumlah % strip_per_box

                    if box_dipakai > 0:
                        obat["stok"]["box"] -= box_dipakai
                        obat["stok"][tipe] = obat["stok"].get(tipe, 0) + (box_dipakai * strip_per_box)

                    # Cek ulang stok setelah konversi
                    stok_tersedia = stok.get(tipe, 0)
                    if jumlah <= stok_tersedia:
                        subtotal = jumlah * harga
                        cart.append({
                            "kode": kode, "nama": obat["nama"],
                            "jumlah": jumlah, "tipe": tipe,
                            "harga": harga, "subtotal": subtotal
                        })
                        keranjang_tree.insert('', tk.END,
                            values=(obat["nama"], f"{jumlah} {tipe}",
                                    f"Rp{harga:,}", f"Rp{subtotal:,}"))
                        jumlah_entry.delete(0, tk.END)
                        update_total_keranjang()
                        update_table(tree, obat_list)
                        return

            # Gagal beli
            messagebox.showerror("Stok Tidak Cukup",
                                f"Stok {tipe} tersedia: {stok_tersedia}")
            return

        # Obat tidak ditemukan
        messagebox.showerror("Gagal", "Obat tidak ditemukan.")

    def hapus_dari_keranjang():
        sel = keranjang_tree.selection()
        if not sel:
            messagebox.showwarning("Pilih Item", "Pilih item yang ingin dihapus.")
            return
        for iid in sorted(sel, key=keranjang_tree.index, reverse=True):
            idx = keranjang_tree.index(iid)
            keranjang_tree.delete(iid)
            if idx < len(cart): cart.pop(idx)
        update_total_keranjang()

    #Bayar

    def bayar():
        if not cart:
            messagebox.showwarning("Kosong", "Keranjang masih kosong.")
            return

        transaksi_id = str(uuid4())
        waktu = datetime.now()
        waktu_str = waktu.strftime("%Y-%m-%d %H:%M:%S")
        tanggal_str = waktu.strftime("%Y-%m-%d")
        total_trans = sum(i["subtotal"] for i in cart)

        # Kurangi stok & simpan riwayat pembelian dan log stok keluar
        for item in cart:
            for obat in obat_list:
                if obat["kode"] == item["kode"]:
                    obat["stok"][item["tipe"]] -= item["jumlah"]
                    record_stock_in(item["kode"], item["nama"], item["jumlah"], jenis="keluar")
                    save_history({
                        "id_transaksi": transaksi_id,
                        "kode": item["kode"],
                        "nama": item["nama"],
                        "jumlah": f"{item['jumlah']} {item['tipe']}",
                        "total": item["subtotal"],
                        "kasir": kasir_name,
                        "waktu": waktu_str,
                        "tanggal": tanggal_str
                    })

        save_file(obat_list, "data/data_obat.json")
        save_data(obat_list)
        update_table(tree, obat_list)

        # Cetak nota lengkap
        transaksi = {
            "id_transaksi": transaksi_id,
            "kasir": kasir_name,
            "waktu": waktu_str,
            "total": total_trans,
            "items": [
                {
                    "nama": f"{i['nama']} ({i['tipe']})",
                    "jumlah": i["jumlah"],
                    "harga": i["harga"]
                } for i in cart
            ]
        }

        pdf_path = cetak_nota(transaksi)
        total_label.config(text=f"Total Pembelian Terakhir: Rp{total_trans:,}")
        messagebox.showinfo("Sukses", f"Total: Rp{total_trans:,} berhasil dibayar dan dicetak.")

        try:
            os.startfile(pdf_path)
        except Exception:
            print("Gagal membuka nota:", pdf_path)

        cart.clear()
        keranjang_tree.delete(*keranjang_tree.get_children())
        update_total_keranjang()
        
    def record_stock_in(kode, nama, jumlah, jenis="masuk"):
        file_path = "data/stok_masuk.json"

        try:
            with open(file_path, "r") as f:
                data = json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            data = []

        # Tambahkan entri baru
        data.append({
            "tanggal": datetime.now().strftime("%Y-%m-%d"),
            "kode": kode,
            "nama": nama,
            "qty": jumlah,
            "tipe": jenis  # "masuk" atau "keluar"
        })

        # Simpan kembali ke file
        with open(file_path, "w") as f:
            json.dump(data, f, indent=2)



            
        


    # == FUNGSI LOGOUT =========================================================
    def logout():
        cart.clear()
        keranjang_tree.delete(*keranjang_tree.get_children())
        update_total_keranjang()
        total_label.config(text="Total Pembelian Terakhir: Rp0")
        kode_var.set("")
        jumlah_entry.delete(0, tk.END)
        tipe_var.set("strip")

        root.withdraw()
        root_login.deiconify()
        root_login.focus_force()

# ───────────────────────────────Update tabel ─────────────────────────────────────────────────
def update_table(tree, obat_list):
    tree.delete(*tree.get_children())
    for obat in obat_list:
        stok = obat.get("stok", {})
        stok_str = " / ".join(
            f"{stok[t]} {t}" for t in ("strip", "botol", "pcs", "tube", "unit", "box") if stok.get(t)
        )
        tree.insert('', tk.END, values=(
            obat["kode"], obat["nama"],
            f"Rp{obat.get('harga_strip', 0):,}",
            f"Rp{obat.get('harga_botol', 0):,}",
            f"Rp{obat.get('harga_pcs', 0):,}",
            f"Rp{obat.get('harga_tube', 0):,}",
            f"Rp{obat.get('harga_unit', 0):,}",
            f"Rp{obat.get('harga_box', 0):,}",
            stok_str, obat.get("expired", ""), obat.get("lokasi", "")
        ))


# ──────────────────────────────Laporan Penjualan ──────────────────────────────────────────────────
def show_laporan_penjualan(root_window):
    path = "data/riwayat_pembelian.json"
    if not os.path.exists(path):
        messagebox.showinfo("Info", "Belum ada data penjualan.")
        return
    with open(path, "r") as f:
        try: data = json.load(f)
        except json.JSONDecodeError:
            messagebox.showerror("Gagal", "Gagal membaca file riwayat.")
            return
    if not data:
        messagebox.showinfo("Info", "Data penjualan kosong.")
        return
    mode = simpledialog.askstring("Laporan", "Pilih: harian / mingguan",
                                  initialvalue="harian")
    if mode not in ("harian", "mingguan"):
        messagebox.showinfo("Batal", "Pilihan tidak valid.")
        return
    summary = defaultdict(lambda: {"jumlah":0, "total":0})
    for ent in data:
        tanggal = ent.get("tanggal")
        total   = ent.get("total",0)
        if not tanggal: continue
        if mode == "mingguan":
            tgl = datetime.strptime(tanggal, "%Y-%m-%d")
            awal = tgl - timedelta(days=tgl.weekday())
            key  = awal.strftime("Minggu %Y-%m-%d")
        else:
            key = tanggal
        summary[key]["jumlah"] += 1
        summary[key]["total"]  += total
    win = tk.Toplevel(root_window)
    win.title(f"Laporan Penjualan ({mode.title()})")
    win.geometry("700x500")
    win.configure(bg="white")
    cols = ("Periode", "Jumlah Transaksi", "Total Pendapatan")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for c in cols:
        tree.heading(c, text=c)
        tree.column(c, anchor="center")
    tree.pack(expand=True, fill="both", padx=10, pady=10)
    total_all = 0
    for per, val in sorted(summary.items()):
        tree.insert("", "end", values=(per, val["jumlah"], f"Rp{val['total']:,}"))
        total_all += val["total"]
    tk.Label(win, text=f"Total Seluruh Pendapatan: Rp{total_all:,}",
             font=("Segoe UI", 12, "bold"), fg="green",
             bg="white").pack(pady=10)
    tk.Button(win, text="Tutup", command=win.destroy,
              bg="gray", fg="white", width=12).pack(pady=5)
