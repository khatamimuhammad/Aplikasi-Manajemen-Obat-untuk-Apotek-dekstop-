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

from tkinter import ttk, messagebox, simpledialog
import pandas as pd
import json, os
from openpyxl import Workbook
from datetime import datetime, date
from PIL import Image, ImageTk
import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
import json
from datetime import datetime, timedelta
from collections import defaultdict
from tkinter import filedialog
import os
try:
    from idlelib.tooltip import Hovertip
except:
    Hovertip = None



# === modul internalnakem dima tampilkan antar halamana ===
from gui.table_view import create_table     
from utils.io_handler import save_data, load_data
from utils.stock_handler import record_stock_in, summary


def show_admin_ui(obat_list, root_login):
    obat_list[:] = load_data()

    root = tk.Toplevel(root_login)
    apply_theme(root)
    root.title("Admin")
    root.configure(bg="white")

    # ruuu Nonaktifkan override fullscreen loakaina tetap ada kontrol window
    root.overrideredirect(False)

    def restore_window(event=None):
        try:
            root.deiconify()
            root.lift()
            root.focus_force()
        except:
            pass

    root.bind("<Map>", restore_window)

    # === SETTING FULLSCREEN AMAN (tanpa menutupi taskbar) ===
    screen_width = root.winfo_screenwidth()
    screen_height = root.winfo_screenheight()

    custom_width = screen_width
    custom_height = screen_height - 40  # Hindari taskbar (bisa disesuaikan lagi jika masih tertutup)

    root.geometry(f"{custom_width}x{custom_height}+0+0")
    # Alternatif Windows fullscreen (optional):
    # root.state('zoomed')

    root.update_idletasks()
    root_login.withdraw()

    # === HEADER HALAMAN =====================================================
    title_section = tk.Frame(root, bg="#BABABA", height=60)
    title_section.pack(fill="x")
    title_section.pack_propagate(False)  # agar tinggi tetap 60px

    # Label Judul
    tk.Label(
        title_section,
        text="ADMIN",
        font=("Segoe UI", 16, "bold"),
        fg="black",
        bg="#BABABA"
    ).pack(side="left", padx=20)

    # Fungsi Logout
    def logout():
        root.withdraw()
        root_login.deiconify()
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
        text=" Logout",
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


    # ---------- Tabel + Filter ----------
    tree, filters = create_table(root)
    update_table(tree, filters, obat_list)

    # live refresh saat filter berubah
    def refresh_table(*_):
        update_table(tree, filters, obat_list)

    filters["search"].trace_add("write", refresh_table)
    filters["rak"].trace_add("write", refresh_table)
    filters["expired_only"].trace_add("write", refresh_table)

# ===================fungsi import excel

    def import_excel():
        path = filedialog.askopenfilename(
            title="Pilih File Excel",
            filetypes=[("Excel files", "*.xlsx *.xls")]
        )
        if not path:
            return

        try:
            df = pd.read_excel(path)
        except Exception as e:
            messagebox.showerror("Gagal", f"Gagal membaca file:\n{e}")
            return

        required_cols = {
            "kode", "nama", "harga_strip", "harga_botol", "harga_box",
            "stok_strip", "stok_botol", "stok_box",
            "strip_per_box", "expired", "lokasi",
            "pt", "sales"     # <-- tambahkan ini
        }


        if not required_cols.issubset(df.columns):
            messagebox.showerror("Format Salah", f"Kolom wajib belum lengkap:\n{required_cols}")
            return

        baru = []

        for _, row in df.iterrows():
            try:
                data = {
                    "kode": str(row["kode"]),
                    "nama": str(row["nama"]),
                    "harga_strip": int(row.get("harga_strip", 0)),
                    "harga_botol": int(row.get("harga_botol", 0)),
                    "harga_pcs": int(row.get("harga_pcs", 0)),
                    "harga_tube": int(row.get("harga_tube", 0)),
                    "harga_unit": int(row.get("harga_unit", 0)),
                    "harga_box": int(row.get("harga_box", 0)),
                    "strip_per_box": int(row.get("strip_per_box", 0)),
                    "expired": str(row["expired"]),
                    "lokasi": str(row["lokasi"]),
                    "pt": str(row.get("pt", "")),
                    "sales": str(row.get("sales", "")),
                    "stok": {
                        "strip": int(row.get("stok_strip", 0)),
                        "botol": int(row.get("stok_botol", 0)),
                        "pcs": int(row.get("stok_pcs", 0)),
                        "tube": int(row.get("stok_tube", 0)),
                        "unit": int(row.get("stok_unit", 0)),
                        "box": int(row.get("stok_box", 0)),
                    }
                }
                baru.append(data)
            except Exception as e:
                messagebox.showwarning("Lewatkan Baris", f"Data tidak valid:\n{row.to_dict()}\n\nError: {e}")
                continue

        if not baru:
            messagebox.showinfo("Kosong", "Tidak ada data valid yang berhasil diimpor.")
            return

        # Konfirmasi tumpuk atau gabung
        if messagebox.askyesno("Konfirmasi", "Ganti semua data lama dengan data dari file? (Pilih No untuk menambahkan saja)"):
            obat_list.clear()

        obat_list.extend(baru)
        save_data(obat_list)
        update_table(tree, filters, obat_list)
        messagebox.showinfo("Berhasil", f"Berhasil mengimpor {len(baru)} data obat.")


    # ---------- Form  bagian input obatnakem ----------

    frame_form = tk.LabelFrame(
        root,
        text="Tambah / Edit Obat",
        padx=10,
        pady=10,
        bg="white",
        font=("Segoe UI", 10, "bold"),
    )
    frame_form.pack(pady=15, fill="x", padx=15)

    entries, selected_index = {}, [None]

    for i in range(7):  # total 7 kolom per baris
        frame_form.grid_columnconfigure(i, weight=1)

    def make_entry(key, label, row, col, width=18, span=1):
        tk.Label(frame_form, text=label, bg="white", font=("Segoe UI", 10)).grid(
            row=row, column=col, columnspan=span, padx=5, pady=3, sticky="w"
        )
        ent = tk.Entry(frame_form, width=width, relief="solid", borderwidth=1)
        ent.grid(row=row + 1, column=col, columnspan=span, padx=5, pady=3, sticky="we")
        entries[key] = ent

    # ===== BARIS 1 =====
    make_entry("kode", "Kode", 0, 0)
    make_entry("nama", "Nama", 0, 1)

    # Harga Satuan (Combo + Entry dalam 1 kolom)
    tk.Label(frame_form, text="Harga Satuan", bg="white", font=("Segoe UI", 10)).grid(row=0, column=2, padx=5, sticky="w")
    harga_unit_var = tk.StringVar()
    cb_harga = ttk.Combobox(frame_form, textvariable=harga_unit_var,
                        values=["strip", "botol", "pcs", "tube", "unit"],
                        state="readonly", width=10)
    cb_harga.grid(row=1, column=2, padx=5, pady=3, sticky="w")

    harga_entry = tk.Entry(frame_form, width=10, relief="solid", borderwidth=1)
    harga_entry.grid(row=1, column=2, padx=(85, 5), sticky="w")
    entries["harga_satuan"] = harga_entry

    make_entry("harga_box", "Harga Per Box", 0, 3)

    tk.Label(frame_form, text="Tanggal Expired", bg="white", font=("Segoe UI", 10)).grid(row=0, column=4, padx=5, sticky="w")
    from tkcalendar import DateEntry
    expired_entry = DateEntry(frame_form, date_pattern="yyyy-mm-dd", width=18)
    expired_entry.grid(row=1, column=4, padx=5, pady=3, sticky="we")
    entries["expired"] = expired_entry

    make_entry("stok_jumlah", "Jumlah Stok Satuan", 0, 5)

    tk.Label(frame_form, text="Stok (Satuan)", bg="white", font=("Segoe UI", 10)).grid(row=0, column=6, padx=5, sticky="w")
    stok_unit_var = tk.StringVar()
    cb_stok = ttk.Combobox(frame_form, textvariable=stok_unit_var,
                       values=["strip", "botol", "pcs", "tube", "unit"],
                       state="readonly", width=15)
    cb_stok.grid(row=1, column=6, padx=5, pady=3, sticky="we")

    # ===== BARIS 2 =====
    make_entry("stok_box", "Stok Per Box", 2, 0)
    make_entry("strip_per_box", "Isi Satuan per Box", 2, 1)
    make_entry("rak", "Rak", 2, 2)
    make_entry("pt", "Nama PT / Agen", 2, 3)
    make_entry("sales", "Nama Sales", 2, 4)

    # Tombol Import Excel sejajar
    btn_import = tk.Button(
        frame_form,
        text="Import File ➝ Excel",
        command=import_excel,
        bg="white",
        fg="black",
        font=("Segoe UI", 10, "normal"),
        relief="raised",
        cursor="hand2",
        anchor="center",
        padx=10,
        pady=2
    )
    btn_import.grid(row=3, column=5, padx=5, pady=3, sticky="w")



#  # ============ Form paling bawahnakem ========================

    # ---------- Util ----------
    def clear_form():
        for ent in entries.values():
            ent.delete(0, tk.END)
        harga_unit_var.set("")
        stok_unit_var.set("")
        selected_index[0] = None
        btn_save.config(text="Simpan", bg="#4d4d4d")

    # ---------- Tambah / Update ----------
    def save_obat():
        try:
            kode  = entries["kode"].get().strip()
            nama  = entries["nama"].get().strip()
            harga_unit = harga_unit_var.get()
            stok_unit  = stok_unit_var.get()
            
            harga_str = entries["harga_satuan"].get().strip()
            harga_box_str = entries["harga_box"].get().strip()
            stok_jml_str = entries["stok_jumlah"].get().strip()
            stok_box_str = entries["stok_box"].get().strip()
            strip_per_box_str = entries["strip_per_box"].get().strip()
            expired = entries["expired"].get().strip()
            rak     = entries["rak"].get().strip()
            pt    = entries["pt"].get().strip()
            sales = entries["sales"].get().strip()


            if not all([kode, nama, harga_unit, stok_unit, harga_str, harga_box_str, stok_jml_str, stok_box_str, strip_per_box_str, expired, rak]):
                raise ValueError("Semua field harus diisi.")

            harga = int(harga_str)
            harga_box = int(harga_box_str)
            stok_jml = int(stok_jml_str)
            stok_box = int(stok_box_str)
            strip_per_box = int(strip_per_box_str)

        except ValueError as e:
            messagebox.showerror("Error", f"{e}")
            return


        stok_dict = {
            "strip": stok_jml if stok_unit == "strip" else 0,
            "botol": stok_jml if stok_unit == "botol" else 0,
            "pcs": stok_jml if stok_unit == "pcs" else 0,
            "tube": stok_jml if stok_unit == "tube" else 0,
            "unit": stok_jml if stok_unit == "unit" else 0,
            "box": stok_box
        }

        
        # Validasi duplikat kode dan nama
        if selected_index[0] is None:
            for ob in obat_list:
                if ob["kode"].lower() == kode.lower():
                    messagebox.showerror("Duplikat", f"Kode '{kode}' sudah terdaftar.")
                    return
                if ob["nama"].lower() == nama.lower():
                    messagebox.showerror("Duplikat", f"Nama obat '{nama}' sudah terdaftar.")
                    return
        else:
            for i, ob in enumerate(obat_list):
                if i == selected_index[0]:
                    continue
                if ob["kode"].lower() == kode.lower():
                    messagebox.showerror("Duplikat", f"Kode '{kode}' sudah digunakan oleh obat lain.")
                    return
                if ob["nama"].lower() == nama.lower():
                    messagebox.showerror("Duplikat", f"Nama obat '{nama}' sudah digunakan oleh obat lain.")
                    return


        data = {
            "kode": kode,
            "nama": nama,
            "harga_strip" : harga if harga_unit == "strip" else 0,
            "harga_botol" : harga if harga_unit == "botol" else 0,
            "harga_pcs"   : harga if harga_unit == "pcs" else 0,
            "harga_tube"  : harga if harga_unit == "tube" else 0,
            "harga_unit"  : harga if harga_unit == "unit" else 0,
            "harga_box"   : harga_box,
            "stok"   : stok_dict,
            "expired": expired,
            "lokasi" : rak,
            "strip_per_box": strip_per_box,
            "pt": pt,
            "sales": sales,
        }


        # tambah vs edit
        if selected_index[0] is None:          # Tambah baru
            obat_list.append(data)
            record_stock_in(kode, nama, stok_box)
            messagebox.showinfo("Sukses", "Obat berhasil ditambahkan.")
        else:                                   # Edit
            old_box = obat_list[selected_index[0]]["stok"]["box"]
            diff = stok_box - old_box
            if diff > 0:
                record_stock_in(kode, nama, diff)
            obat_list[selected_index[0]] = data
            messagebox.showinfo("Sukses", "Obat berhasil diupdate.")

        save_data(obat_list)
        update_table(tree, filters, obat_list)
        clear_form()

    # ---------- Delete ----------
    def delete_obat():
        sel = tree.focus()
        if not sel:
            messagebox.showwarning("Pilih", "Pilih obat yang akan dihapus.")
            return
        kode = tree.item(sel)["values"][0]
        idx = next((i for i, o in enumerate(obat_list) if o["kode"] == kode), None)
        if idx is None:
            return
        if not messagebox.askyesno("Hapus", f"Hapus obat {kode}?"):
            return
        del obat_list[idx]
        save_data(obat_list)
        update_table(tree, filters, obat_list)
        clear_form()
        messagebox.showinfo("Terhapus", "Obat berhasil dihapus.")

    # ---------- Klik baris → isi form ----------
    def on_select(_):
        sel = tree.focus()
        if not sel:
            return
        val = tree.item(sel)["values"]
        if not val:
            return

        kode = val[0]
        idx = next((i for i, o in enumerate(obat_list) if o["kode"] == kode), None)
        if idx is None:
            return

        ob = obat_list[idx]
        selected_index[0] = idx

        # ==== Isi field dasar ====
        entries["kode"].delete(0, tk.END)
        entries["kode"].insert(0, ob.get("kode", ""))

        entries["nama"].delete(0, tk.END)
        entries["nama"].insert(0, ob.get("nama", ""))

        entries["harga_box"].delete(0, tk.END)
        entries["harga_box"].insert(0, ob.get("harga_box", ""))

        entries["expired"].delete(0, tk.END)
        entries["expired"].insert(0, ob.get("expired", ""))

        entries["rak"].delete(0, tk.END)
        entries["rak"].insert(0, ob.get("lokasi", ""))
        
        entries["pt"].delete(0, tk.END)
        entries["pt"].insert(0, ob.get("pt", ""))

        entries["sales"].delete(0, tk.END)
        entries["sales"].insert(0, ob.get("sales", ""))


        entries["strip_per_box"].delete(0, tk.END)
        entries["strip_per_box"].insert(0, ob.get("strip_per_box", ""))

        # ==== Isi harga satuan ====
        harga_satuan_map = {
            "strip": ob.get("harga_strip", 0),
            "botol": ob.get("harga_botol", 0),
            "pcs": ob.get("harga_pcs", 0),
            "tube": ob.get("harga_tube", 0),
            "unit": ob.get("harga_unit", 0),
        }
        for satuan, nilai in harga_satuan_map.items():
            if nilai > 0:
                harga_unit_var.set(satuan)
                entries["harga_satuan"].delete(0, tk.END)
                entries["harga_satuan"].insert(0, nilai)
                break
        else:
            harga_unit_var.set("")
            entries["harga_satuan"].delete(0, tk.END)

        # ==== Isi stok ====
        stok = ob.get("stok", {})
        for satuan in ["strip", "botol", "pcs", "tube", "unit"]:
            if stok.get(satuan, 0) > 0:
                stok_unit_var.set(satuan)
                entries["stok_jumlah"].delete(0, tk.END)
                entries["stok_jumlah"].insert(0, stok[satuan])
                break
        else:
            stok_unit_var.set("")
            entries["stok_jumlah"].delete(0, tk.END)

            

        entries["stok_box"].delete(0, tk.END)
        entries["stok_box"].insert(0, stok.get("box", 0))

        # ==== Perbarui tombol ====
        btn_save.config(text="Update", bg="#2196F3")


    tree.bind("<<TreeviewSelect>>", on_select)

    # ---------- Export----------
    def export_excel():
        if not obat_list:
            messagebox.showwarning("Kosong", "Data obat kosong")
            return

        # Persiapkan dataframe
        df = pd.DataFrame(obat_list)
        df["stok_strip"] = df["stok"].apply(lambda x: x.get("strip", 0))
        df["stok_botol"] = df["stok"].apply(lambda x: x.get("botol", 0))
        df["harga_pcs"] = df.get("harga_pcs", 0)
        df["harga_tube"] = df.get("harga_tube", 0)
        df["harga_unit"] = df.get("harga_unit", 0)
        df["stok_box"]   = df["stok"].apply(lambda x: x.get("box", 0))
        df["strip_per_box"] = df.get("strip_per_box", "")  # aman jika kosong
        df["pt"]    = df.get("pt", "")
        df["sales"] = df.get("sales", "")
        df.drop(columns=["stok"], inplace=True)

        # Dialog simpan file
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx")],
            title="Simpan Data Obat Sebagai..."
        )

        if not file_path:
            return  # Batal

        try:
            df.to_excel(file_path, index=False)
            messagebox.showinfo("Berhasil", f"Data berhasil disimpan di:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Gagal", f"Gagal menyimpan file:\n{e}")


    # ---------- Laporan Stok ----------
    def laporan_stok():
        period = simpledialog.askstring(
            "Periode", "Pilihan: daily | weekly | monthly", initialvalue="daily"
        )
        if not period:
            return
        data = summary(period)
        if not data:
            messagebox.showinfo("Info", "Belum ada data stok log.")
            return

        win = tk.Toplevel(root)
        win.title(f"Laporan Stok ({period})")
        cols = ("Kode", "Nama", "Masuk", "Keluar")
        tv = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center")
        for row in data:
            tv.insert("", tk.END, values=(row["kode"], row["nama"], row["masuk"], row["keluar"]))
        tv.pack(expand=1, fill="both")


    # ---------- Tombol ----------
    frame_btn = tk.Frame(root, bg="#BABABA")
    frame_btn.pack(pady=15)



    btn_save = tk.Button(
        frame_btn, text="Simpan", command=save_obat,
        width=14, bg="#2196F3", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_save.pack(side="left", padx=10, pady=5)

    btn_delete = tk.Button(
        frame_btn, text="Hapus", command=delete_obat,
        width=14, bg="#f44336", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_delete.pack(side="left", padx=10, pady=5)

    btn_laporan = tk.Button(
        frame_btn, text="Laporan Stok", command=laporan_stok,
        width=14, bg="#9C27B0", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_laporan.pack(side="left", padx=10, pady=5)

    btn_laporan_penjualan = tk.Button(
        frame_btn, text="Laporan Penjualan",
        command=lambda: show_laporan_penjualan(root),
        width=14, bg="#6A1B9A", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_laporan_penjualan.pack(side="left", padx=10, pady=5)

#======================================================

# ---------- Helper Tabel ----------
def update_table(tree, filters, obat_list):
    search = filters["search"].get().lower()
    rak_filter = filters["rak"].get()
    expired_only = filters["expired_only"].get()

    tree.delete(*tree.get_children())
    now = date.today()

    for ob in obat_list:
        kode = ob.get("kode", "")
        nama = ob.get("nama", "")
        lokasi = ob.get("lokasi", "")
        exp_str = ob.get("expired", "")

        if search and search not in kode.lower() and search not in nama.lower():
            continue
        if rak_filter != "Semua" and lokasi != rak_filter:
            continue

        try:
            exp_date = datetime.strptime(exp_str, "%Y-%m-%d").date()
        except:
            exp_date = None
        if expired_only and (not exp_date or exp_date >= now):
            continue

        stok = ob.get("stok", {})
        stok_str = " / ".join(
            f"{stok[t]} {t}" for t in ("strip", "botol", "pcs", "tube", "unit", "box") if stok.get(t)
        )


        row_id = tree.insert("", "end", values=(
            kode, nama,
            f"Rp{ob.get('harga_strip', 0)}",
            f"Rp{ob.get('harga_botol', 0)}",
            f"Rp{ob.get('harga_pcs', 0)}",
            f"Rp{ob.get('harga_tube', 0)}",
            f"Rp{ob.get('harga_unit', 0)}",
            f"Rp{ob.get('harga_box', 0)}",
            stok_str, exp_str, lokasi
        ))

        # pewarnaan
        if exp_date and exp_date < now:
            tree.item(row_id, tags=("expired",))
        elif all(v == 0 for v in stok.values()):
            tree.item(row_id, tags=("habis",))

    # definisi warna
    tree.tag_configure("expired", background="#FFCCCC")
    tree.tag_configure("habis", background="#E0E0E0")


def show_laporan_penjualan(root_window):
    # Cek file ada
    path = "data/riwayat_pembelian.json"
    if not os.path.exists(path):
        messagebox.showinfo("Info", "Belum ada data penjualan.")
        return

    with open(path, "r") as f:
        try:
            data = json.load(f)
        except:
            messagebox.showerror("Gagal", "Gagal membaca file riwayat.")
            return

    if not data:
        messagebox.showinfo("Info", "Data penjualan kosong.")
        return

    # Tanya user pilih harian/mingguan
    mode = simpledialog.askstring("Laporan", "Pilih: harian / mingguan", initialvalue="harian")
    if mode not in ["harian", "mingguan"]:
        messagebox.showinfo("Batal", "Pilihan tidak valid.")
        return

    # Proses rekap
    summary = defaultdict(lambda: {"jumlah_transaksi": 0, "total_pendapatan": 0})

    for entry in data:
        tanggal = entry.get("tanggal")
        total = entry.get("total", 0)

        if not tanggal:
            continue

        if mode == "mingguan":
            # Ubah tanggal ke awal minggu (Senin)
            tgl = datetime.strptime(tanggal, "%Y-%m-%d")
            awal_minggu = tgl - timedelta(days=tgl.weekday())
            key = awal_minggu.strftime("Minggu %Y-%m-%d")
        else:
            key = tanggal

        summary[key]["jumlah_transaksi"] += 1
        summary[key]["total_pendapatan"] += total

    # ==== Tampilkan Laporan ====
    win = tk.Toplevel(root_window)
    win.title(f"Laporan Penjualan ({mode.title()})")
    win.geometry("700x500")
    win.configure(bg="white")

    cols = ("Periode", "Jumlah Transaksi", "Total Pendapatan")
    tree = ttk.Treeview(win, columns=cols, show="headings")
    for col in cols:
        tree.heading(col, text=col)
        tree.column(col, anchor="center")
    tree.pack(expand=True, fill="both", padx=10, pady=10)

    total_all = 0
    for periode, item in sorted(summary.items()):
        total = item["total_pendapatan"]
        tree.insert("", "end", values=(periode, item["jumlah_transaksi"], f"Rp{total:,}"))
        total_all += total

    # Tampilkan total semua di bawah
    tk.Label(win, text=f"Total Seluruh Pendapatan: Rp{total_all:,}",
             font=("Segoe UI", 12, "bold"), fg="green", bg="white").pack(pady=10)

    tk.Button(win, text="Tutup", command=win.destroy, bg="gray", fg="white", width=12).pack(pady=5)
