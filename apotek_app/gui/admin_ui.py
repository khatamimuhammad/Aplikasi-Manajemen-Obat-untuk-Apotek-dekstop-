import tkinter as tk
from collections import defaultdict
from datetime import datetime, timedelta
import json, os, re
from tkcalendar import DateEntry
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
import tkinter as tk
from PIL import Image, ImageTk
import os
try:
    from idlelib.tooltip import Hovertip
except:
    Hovertip = None



# === modul internalnakem dima tampilkan antar halamana ===
from gui.table_view import create_table     
from utils.io_handler import save_data, load_data
from utils.io_handler import save_file, save_data, save_purchase_history, save_history
from utils.stock_handler import summary
import darkdetect

def show_admin_ui(obat_list, root_login):
    obat_list[:] = load_data()

    root = tk.Toplevel(root_login)
    root.iconphoto(False, tk.PhotoImage(file="assets/MPC.png"))
    apply_theme(root)
    root.title("MPC - Management Pharmacy Control")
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

    # root.geometry(f"{custom_width}x{custom_height}+0+0")
    # Alternatif Windows fullscreen (optional):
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
        text="ADMIN",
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
        text=" 🚪 Logout",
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
        root.configure(bg="#f4f4f4"),
        text="Tambah / Edit Obat",
        padx=10,
        pady=10,
        bg="white",
        font=("Segoe UI", 10, "bold"),
        fg="#333"
    )
    frame_form.pack(pady=15, fill="x", padx=15)

    entries, selected_index = {}, [None]

    # Buat 8 kolom
    for i in range(8):
        frame_form.grid_columnconfigure(i, weight=1)

    # Fungsi Entry dengan Placeholder
    def make_entry(key, label, row, col, width=20, span=1, placeholder=""):
        tk.Label(frame_form, text=label, bg="white", font=("Segoe UI", 10)).grid(
            row=row, column=col, columnspan=span, padx=5, pady=(5, 2), sticky="w"
        )
        ent = tk.Entry(frame_form, width=width, relief="solid", borderwidth=1, fg="#666", bg="white")
        ent.insert(0, placeholder)

        def on_focus_in(event, entry=ent, ph=placeholder):
            if entry.get() == ph:
                entry.delete(0, "end")
                entry.config(fg="black")

        def on_focus_out(event, entry=ent, ph=placeholder):
            if not entry.get():
                entry.insert(0, ph)
                entry.config(fg="#666")

        ent.bind("<FocusIn>", on_focus_in)
        ent.bind("<FocusOut>", on_focus_out)

        ent.grid(row=row + 1, column=col, columnspan=span, padx=5, pady=(0, 8), sticky="we")
        entries[key] = ent

    # ===== BARIS 1 =====
    make_entry("kode", "Kode", 0, 0, placeholder="Masukkan kode obat")
    make_entry("nama", "Nama", 0, 1, placeholder="Masukkan nama obat")

    # Harga Satuan
    tk.Label(frame_form, text="Harga Satuan", bg="white", font=("Segoe UI", 10)).grid(
        row=0, column=2, padx=5, sticky="w"
    )

    frame_harga = tk.Frame(frame_form, bg="white")
    frame_harga.grid(row=1, column=2, padx=5, pady=(0, 8), sticky="we")

    harga_entry = tk.Entry(frame_harga, width=18, relief="solid", borderwidth=1, fg="#666", bg="white")
    harga_entry.insert(0, "Masukkan harga satuan")
    harga_entry.bind("<FocusIn>", lambda e: harga_entry.delete(0, "end") if harga_entry.get() == "Masukkan harga satuan" else None)
    harga_entry.bind("<FocusOut>", lambda e: harga_entry.insert(0, "Masukkan harga satuan") if not harga_entry.get() else None)
    harga_entry.pack(side="left", padx=(0, 5), fill="x", expand=True)

    harga_unit_var = tk.StringVar()
    cb_harga = ttk.Combobox(
        frame_harga,
        textvariable=harga_unit_var,
        values=["strip", "botol", "pcs", "tube", "unit"],
        state="readonly",
        width=8
    )
    cb_harga.pack(side="left")
    entries["harga_satuan"] = harga_entry

    make_entry("harga_box", "Harga Per Box", 0, 3, placeholder="Masukkan harga per box")

    # Tanggal Expired
    tk.Label(frame_form, text="Tanggal Expired", bg="white", font=("Segoe UI", 10)).grid(row=0, column=4, padx=5, sticky="w")
    expired_entry = DateEntry(frame_form, date_pattern="yyyy-mm-dd", width=18)
    expired_entry.grid(row=1, column=4, padx=5, pady=(0, 8), sticky="we")
    entries["expired"] = expired_entry

    make_entry("stok_jumlah", "Jumlah Stok Satuan", 0, 5, placeholder="Masukkan jumlah satuan")

    # Stok (Satuan)
    tk.Label(frame_form, text="Stok (Satuan)", bg="white", font=("Segoe UI", 10)).grid(row=0, column=6, padx=5, sticky="w")

    stok_unit_var = tk.StringVar()
    cb_stok = ttk.Combobox(
        frame_form,
        textvariable=stok_unit_var,
        values=["strip", "botol", "pcs", "tube", "unit"],
        state="readonly",
        width=20
    )
    cb_stok.grid(row=1, column=6, padx=5, pady=(0, 8), sticky="we")
    entries["stok_unit"] = cb_stok

    # ===== BARIS 2 =====
    make_entry("stok_box", "Stok Per Box", 2, 0, placeholder="Masukkan jumlah box")
    make_entry("strip_per_box", "Isi Satuan per Box", 2, 1, placeholder="Masukkan isi per box")
    make_entry("rak", "Rak", 2, 2, placeholder="Contoh: A1")
    make_entry("pt", "Nama PT / Agen", 2, 3, placeholder="Masukkan nama PT / agen")
    make_entry("sales", "Nama Sales", 2, 4, placeholder="Masukkan nama sales")

    # Tombol Import Excel
    btn_import = tk.Button(
        frame_form,
        text="📤 Import File ➝ Excel",
        width=18,
        height=1,
        bg="#f0f0f0",
        fg="#000",
        font=("Segoe UI", 10, "normal"),
        relief="groove",
        cursor="hand2",
        padx=10,
        pady=5
    )
    btn_import.grid(row=3, column=5, padx=5, pady=5, sticky="w")

#  # ============ Form paling bawahnakem ========================

    # ---------- Util ----------
    def clear_form():
        for ent in entries.values():
            ent.delete(0, tk.END)
        harga_unit_var.set("")
        stok_unit_var.set("")
        selected_index[0] = None
        btn_save.config(text="Simpan", bg="#4d4d4d")

    # ---------- Fungsi Catat Stok Masuk ----------
    def catat_stok_masuk(kode, nama, qty):
        log = {
            "tanggal": datetime.now().strftime("%Y-%m-%d"),
            "kode": kode,
            "nama": nama,
            "qty": qty,
            "tipe": "masuk"
        }

        try:
            with open("data/stok_masuk.json", "r") as f:
                data = json.load(f)
        except:
            data = []

        data.append(log)

        with open("data/stok_masuk.json", "w") as f:
            json.dump(data, f, indent=2)

    # ---------- Tambah / Update ----------
    def save_obat():
        try:
            kode = entries["kode"].get().strip()
            nama = entries["nama"].get().strip()
            harga_unit = harga_unit_var.get()
            stok_unit = stok_unit_var.get()

            harga_str = entries["harga_satuan"].get().strip()
            harga_box_str = entries["harga_box"].get().strip()
            stok_jml_str = entries["stok_jumlah"].get().strip()
            stok_box_str = entries["stok_box"].get().strip()
            strip_per_box_str = entries["strip_per_box"].get().strip()
            expired = entries["expired"].get().strip()
            rak = entries["rak"].get().strip()
            pt = entries["pt"].get().strip()
            sales = entries["sales"].get().strip()

            if not all([kode, nama, harga_unit, stok_unit, harga_str, harga_box_str, stok_jml_str,
                        stok_box_str, strip_per_box_str, expired, rak]):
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
            "harga_strip": harga if harga_unit == "strip" else 0,
            "harga_botol": harga if harga_unit == "botol" else 0,
            "harga_pcs": harga if harga_unit == "pcs" else 0,
            "harga_tube": harga if harga_unit == "tube" else 0,
            "harga_unit": harga if harga_unit == "unit" else 0,
            "harga_box": harga_box,
            "stok": stok_dict,
            "expired": expired,
            "lokasi": rak,
            "strip_per_box": strip_per_box,
            "pt": pt,
            "sales": sales,
        }

        # Tambah vs Edit
        if selected_index[0] is None:
            # Tambah data baru
            obat_list.append(data)
            catat_stok_masuk(kode, nama, stok_box)
            messagebox.showinfo("Sukses", "Obat berhasil ditambahkan.")
        else:
            # Edit data lama
            old_box = obat_list[selected_index[0]]["stok"]["box"]
            diff = stok_box - old_box
            if diff > 0:
                catat_stok_masuk(kode, nama, diff)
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
    def summary_log(period="daily"):
        stok_log = []

        # 1. Ambil stok masuk
        try:
            with open("data/stok_masuk.json", "r") as f:
                stok_log += json.load(f)
        except:
            pass

        # 2. Ambil stok keluar dari riwayat penjualan
        try:
            with open("data/riwayat_pembelian.json", "r") as f:
                riwayat = json.load(f)
        except:
            riwayat = []

        for r in riwayat:
            kode = r.get("kode")
            nama = r.get("nama")
            jumlah_str = r.get("jumlah")
            tanggal = r.get("tanggal") or r.get("waktu", "")[:10]

            if not (kode and nama and jumlah_str and tanggal):
                continue

            match = re.match(r"(\d+)", str(jumlah_str))
            if not match:
                continue

            qty = int(match.group(1))

            stok_log.append({
                "tanggal": tanggal,
                "kode": kode,
                "nama": nama,
                "qty": qty,
                "tipe": "keluar"
            })

        # --- Rekap berdasarkan periode ---
        data = defaultdict(lambda: {"masuk": 0, "keluar": 0, "nama": ""})

        for s in stok_log:
            tanggal = s.get("tanggal")
            if not tanggal:
                continue

            try:
                dt = datetime.strptime(tanggal, "%Y-%m-%d")
            except:
                continue

            if period == "weekly":
                dt -= timedelta(days=dt.weekday())  # ke hari Senin
            elif period == "monthly":
                dt = dt.replace(day=1)

            key = (s["kode"], dt.strftime("%Y-%m-%d"))
            tipe = s.get("tipe")
            qty = s.get("qty", 0)
            data[key]["nama"] = s.get("nama", "")
            if tipe == "masuk":
                data[key]["masuk"] += qty
            elif tipe == "keluar":
                data[key]["keluar"] += qty

        # Gabungkan ke list hasil
        hasil = []
        for (kode, tanggal), val in data.items():
            hasil.append({
                "tanggal": tanggal,
                "kode": kode,
                "nama": val["nama"],
                "masuk": val["masuk"],
                "keluar": val["keluar"]
            })
        hasil.sort(key=lambda x: datetime.strptime(x["tanggal"], "%Y-%m-%d"))
        return hasil

    def laporan_stok():
        # Buat dialog custom untuk memilih periode
        dialog = tk.Toplevel(root)
        dialog.title("Pilih Periode")
        dialog.grab_set()  # Fokus ke dialog ini

        tk.Label(dialog, text="Pilih Periode Laporan:").pack(padx=10, pady=10)

        combo = ttk.Combobox(dialog, values=["daily", "weekly", "monthly"], state="readonly")
        combo.set("daily")  # default value
        combo.pack(padx=10, pady=5)

        def submit():
            period = combo.get()
            dialog.destroy()
            tampilkan_laporan_stok(period)

        tk.Button(dialog, text="Lihat Laporan", command=submit).pack(pady=10)

    def tampilkan_laporan_stok(period):
        data = summary_log(period)
        if not data:
            messagebox.showinfo("Info", "Belum ada data stok.")
            return

        win = tk.Toplevel(root)
        win.title(f"Laporan Stok ({period.capitalize()})")
        cols = ("Tanggal", "Kode", "Nama", "Masuk", "Keluar")
        tv = ttk.Treeview(win, columns=cols, show="headings")
        for c in cols:
            tv.heading(c, text=c)
            tv.column(c, anchor="center")
        for row in data:
            tv.insert("", tk.END, values=(
                row["tanggal"], row["kode"], row["nama"],
                row["masuk"], row["keluar"]
            ))
        tv.pack(expand=1, fill="both")


    # ---------- Tombol ----------
    frame_btn = tk.Frame(root)
    frame_btn.pack(pady=15)



    btn_save = tk.Button(
        frame_btn, text="💾 Simpan", command=save_obat,
        width=14, bg="#0606A9", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_save.pack(side="left", padx=10, pady=5)

    btn_delete = tk.Button(
        frame_btn, text="🗑️ Hapus", command=delete_obat,
        width=14, bg="#dc0f00", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_delete.pack(side="left", padx=10, pady=5)

    btn_laporan = tk.Button(
        frame_btn, text="📦 Laporan Stok", command=laporan_stok,
        width=14, bg="#CF6700", fg="white", font=("Segoe UI", 10, "bold")
    )
    
    btn_dashboard = tk.Button(
        frame_btn, text="📊 Dashboard Laporan", command=lambda: show_dashboard_laporan(obat_list),
        width=18, bg="#9E0084", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_dashboard.pack(side="left", padx=10, pady=5)

    btn_laporan.pack(side="left", padx=10, pady=5)

    btn_laporan_penjualan = tk.Button(
        frame_btn, text="💰 Laporan Penjualan",
        command=lambda: show_laporan_penjualan(root),
        width=18, bg="#1B9A2E", fg="white", font=("Segoe UI", 10, "bold")
    )
    btn_laporan_penjualan.pack(side="left", padx=10, pady=5)



#========================== Penjualan ============================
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

    # Buat dialog pilihan periode
    dialog = tk.Toplevel(root_window)
    dialog.title("Pilih Jenis Laporan")
    dialog.grab_set()
    dialog.geometry("300x150")

    tk.Label(dialog, text="Pilih periode laporan:").pack(pady=10)

    combo = ttk.Combobox(dialog, values=["harian", "mingguan", "bulanan"], state="readonly")
    combo.set("harian")
    combo.pack(pady=5)

    def submit():
        mode = combo.get()
        dialog.destroy()
        tampilkan_laporan_penjualan(root_window, data, mode)

    tk.Button(dialog, text="Lihat Laporan", command=submit).pack(pady=10)

def tampilkan_laporan_penjualan(root_window, data, mode):
    from collections import defaultdict

    summary = defaultdict(lambda: {"jumlah_transaksi": 0, "total_pendapatan": 0})

    for entry in data:
        tanggal = entry.get("tanggal")
        total = entry.get("total", 0)

        if not tanggal:
            continue

        try:
            tgl = datetime.strptime(tanggal, "%Y-%m-%d")
        except:
            continue

        if mode == "mingguan":
            awal_minggu = tgl - timedelta(days=tgl.weekday())
            key = awal_minggu.strftime("Minggu %Y-%m-%d")
        elif mode == "bulanan":
            key = tgl.strftime("Bulan %Y-%m")
        else:
            key = tanggal

        summary[key]["jumlah_transaksi"] += 1
        summary[key]["total_pendapatan"] += total

    # ==== Tampilkan Laporan ====
    win = tk.Toplevel(root_window)
    win.title(f"Laporan Penjualan ({mode.title()})")
    win.geometry("750x550")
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

    # Total keseluruhan
    total_label = tk.Label(
        win,
        text=f"Total Seluruh Pendapatan ({mode.title()}): Rp{total_all:,}",
        font=("Segoe UI", 12, "bold"),
        fg="green",
        bg="white"
    )
    total_label.pack(pady=10)

    tk.Button(win, text="Tutup", command=win.destroy, bg="gray", fg="white", width=12).pack(pady=5)


def show_dashboard_laporan(obat_list):
    import tkinter as tk
    from datetime import datetime, timedelta
    import json, collections, os, re
    from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
    import matplotlib.pyplot as plt
    import matplotlib.ticker as mtick
    import seaborn as sns
    from gui.admin_ui import show_admin_ui

    sns.set_theme(style="whitegrid")

    win = tk.Toplevel()
    win.iconphoto(False, tk.PhotoImage(file="assets/MPC.png"))
    win.title("MPC - Management Pharmacy Control")
    win.state('zoomed')  # fullscreen
    win.configure(bg="white")

    top_frame = tk.Frame(win, bg="white")
    top_frame.pack(pady=10, fill="x")

    tk.Label(top_frame, text="\U0001F4CA Dashboard Laporan Penjualan & Stok", font=("Segoe UI", 24, "bold"), bg="white", fg="#0D47A1").pack(side="left", padx=20)
    tk.Button(top_frame, text="⏪ Kembali ke Admin", font=("Segoe UI", 10), bg="#ECEFF1", command=lambda: (win.destroy(), show_admin_ui())).pack(side="right", padx=20)

    periode_var = tk.StringVar(value="Harian")

    def refresh_chart():
        chart_frame.destroy()
        tampilkan_chart()

    # === Filter Periode ===
    filter_frame = tk.Frame(win, bg="white")
    filter_frame.pack()
    for p in ["Harian", "Mingguan", "Bulanan"]:
        tk.Radiobutton(filter_frame, text=p, variable=periode_var, value=p, bg="white", command=refresh_chart).pack(side="left", padx=10)

    try:
        with open("data/riwayat_pembelian.json", "r") as f:
            riwayat = json.load(f)
    except:
        riwayat = []

    stok_log = []
    try:
        with open("data/stok_masuk.json", "r") as f:
            stok_log += json.load(f)
    except:
        pass

    for r in riwayat:
        kode = r.get("kode")
        nama = r.get("nama")
        jumlah_str = r.get("jumlah")
        tanggal = r.get("tanggal") or r.get("waktu", "")[:10]
        match = re.match(r"(\d+)", str(jumlah_str or ""))
        if not (match and tanggal):
            continue
        qty = int(match.group(1))
        stok_log.append({
            "tanggal": tanggal,
            "kode": kode,
            "nama": nama,
            "qty": qty,
            "tipe": "keluar"
        })

    for s in stok_log:
        if "tanggal" in s:
            s["waktu"] = s["tanggal"]
        if "qty" in s:
            s["jumlah"] = s["qty"]
        if "tipe" in s:
            s["jenis"] = s["tipe"]

    def get_data(data, key_tanggal, key_nilai, filter_jenis=None, mode='Harian'):
        rekap = collections.defaultdict(int)
        now = datetime.now()
        for item in data:
            tanggal = item.get(key_tanggal)
            nilai = item.get(key_nilai, 0)
            if not tanggal:
                continue
            if filter_jenis and item.get("jenis") != filter_jenis:
                continue
            try:
                dt = datetime.strptime(tanggal, "%Y-%m-%d")
            except:
                continue

            if mode == 'Harian':
                label = dt.strftime("%a (%d-%m)")
                if now - dt <= timedelta(days=6):
                    rekap[label] += nilai
            elif mode == 'Mingguan':
                week = dt.strftime("%Y-W%W")
                rekap[week] += nilai
            elif mode == 'Bulanan':
                bulan = dt.strftime("%b %Y")
                rekap[bulan] += nilai

        return sorted(rekap.items())

    def get_barang_terlaris(data, top_n=1, terbanyak=True):
        counter = collections.Counter()
        for item in data:
            if item.get("jenis") == "keluar":
                nama = item.get("nama")
                jumlah = item.get("jumlah", 0)
                counter[nama] += jumlah
        return counter.most_common(top_n) if terbanyak else counter.most_common()[-top_n:]

    def tampilkan_chart():
        nonlocal chart_frame
        chart_frame = tk.Frame(win, bg="white")
        chart_frame.pack(fill="both", expand=True, padx=20, pady=10)

        fig, axs = plt.subplots(2, 3, figsize=(16, 8), dpi=100)
        fig.subplots_adjust(hspace=0.5, wspace=0.3)
        fig.patch.set_facecolor('#f9f9f9')
        mode = periode_var.get()

        # Pendapatan
        income_data = get_data(riwayat, "tanggal", "total", mode=mode)
        label = [x[0] for x in income_data]
        nilai = [x[1] for x in income_data]
        axs[0, 0].plot(label, nilai, marker="o", color="#2E7D32")
        axs[0, 0].fill_between(label, nilai, color="#A5D6A7", alpha=0.5)
        axs[0, 0].set_title(f"Pendapatan ({mode})")
        axs[0, 0].tick_params(axis='x', rotation=30)
        axs[0, 0].yaxis.set_major_formatter(mtick.FuncFormatter(lambda x, _: f"Rp{x:,.0f}"))

        # Barang Keluar
        keluar_data = get_data(stok_log, "waktu", "jumlah", filter_jenis="keluar", mode=mode)
        label = [x[0] for x in keluar_data]
        jumlah = [x[1] for x in keluar_data]
        bars = axs[0, 1].bar(label, jumlah, color="#EF6C00")
        axs[0, 1].set_title(f"Barang Keluar ({mode})")
        axs[0, 1].tick_params(axis='x', rotation=30)

        # Barang Masuk Bulanan Saja
        masuk_data = get_data(stok_log, "waktu", "jumlah", filter_jenis="masuk", mode="Bulanan")
        label = [x[0] for x in masuk_data]
        jumlah = [x[1] for x in masuk_data]
        axs[0, 2].plot(label, jumlah, marker="o", color="#1E88E5")
        axs[0, 2].fill_between(label, jumlah, color="#BBDEFB", alpha=0.5)
        axs[0, 2].set_title("Barang Masuk per Bulan")
        axs[0, 2].tick_params(axis='x', rotation=30)

        # Barang Paling Laku (Pie)
        paling_laku = get_barang_terlaris(stok_log, top_n=5, terbanyak=True)
        if paling_laku:
            nama, qty = zip(*paling_laku)
            axs[1, 0].pie(qty, labels=nama, autopct='%1.1f%%', startangle=140)
            axs[1, 0].set_title("Barang Paling Laku")

        # Barang Paling Sedikit
        paling_dikit = get_barang_terlaris(stok_log, top_n=5, terbanyak=False)
        if paling_dikit:
            nama, qty = zip(*paling_dikit)
            bars = axs[1, 1].barh(nama, qty, color="#C62828")
            axs[1, 1].set_title("Barang Paling Sedikit Dibeli")
            axs[1, 1].invert_yaxis()

        # Area untuk detail klik
        axs[1, 2].axis("off")
        axs[1, 2].set_title("Detail")

        def on_click(event):
            if hasattr(event, 'artist'):
                try:
                    info = f"Klik: Label = {event.artist.get_label()}, Nilai = {event.artist.get_height()}"
                except:
                    info = "Klik di grafik."
                axs[1, 2].clear()
                axs[1, 2].text(0.1, 0.5, info, fontsize=10, va="center")
                canvas.draw()

        canvas = FigureCanvasTkAgg(fig, master=chart_frame)
        canvas.draw()
        canvas.get_tk_widget().pack(fill='both', expand=True)
        fig.canvas.mpl_connect('pick_event', on_click)

    chart_frame = tk.Frame(win, bg="white")
    chart_frame.pack()
    tampilkan_chart()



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
