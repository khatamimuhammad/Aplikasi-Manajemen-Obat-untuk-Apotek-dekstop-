import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from datetime import datetime
import pandas as pd
import os

# ----------------- RUUU KONVERSI NILAI SORTING -------------------
def convert_sortable(value):
    try:
        return float(value.replace("Rp", "").replace(",", "").strip())
    except:
        return value

def sort_column(tree, col, reverse):
    data = [(tree.set(k, col), k) for k in tree.get_children('')]
    data.sort(key=lambda t: convert_sortable(t[0]), reverse=reverse)
    for index, (_, k) in enumerate(data):
        tree.move(k, '', index)
    tree.heading(col, command=lambda: sort_column(tree, col, not reverse))


# ----------------- RUUU TABEL -------------------------------
def create_table(parent):
    wrapper = tk.Frame(parent)
    wrapper.pack(padx=15, pady=10, fill="both", expand=True)

    # === FILTER BARNA ===
    filter_frame = tk.Frame(wrapper)
    filter_frame.pack(anchor="w", fill="x")

    tk.Label(filter_frame, text="🔍 Cari:", font=("Segoe UI", 9)).pack(side="left")
    search_var = tk.StringVar()
    tk.Entry(filter_frame, textvariable=search_var, width=25).pack(side="left", padx=(3, 10))

    tk.Label(filter_frame, text="Rak:", font=("Segoe UI", 9)).pack(side="left", padx=(0, 3))
    rak_var = tk.StringVar(value="Semua")
    rak_combo = ttk.Combobox(filter_frame, textvariable=rak_var, state="readonly", width=12)
    rak_combo["values"] = ("Semua",)
    rak_combo.pack(side="left", padx=(0, 10))

    expired_var = tk.BooleanVar(value=False)
    tk.Checkbutton(filter_frame, text="Hanya Expired", variable=expired_var).pack(side="left")

    tk.Button(filter_frame, text="📤 Export View ➜ Excel", command=lambda: export_view(tree)).pack(side="right")

    # === TABEL LAO SCROLL ===
    table_frame = tk.Frame(wrapper)
    table_frame.pack(fill="both", expand=True, pady=(5, 0))

    columns = (
        "Kode", "Nama",
        "Harga Strip", "Harga Botol", "Harga PCS", "Harga Tube", "Harga Unit", "Harga Box",
        "Stok", "Expired", "Rak"
    )

    vsb = ttk.Scrollbar(table_frame, orient="vertical")
    hsb = ttk.Scrollbar(table_frame, orient="horizontal")

    tree = ttk.Treeview(table_frame, columns=columns, show="headings",
                        yscrollcommand=vsb.set, xscrollcommand=hsb.set, height=10)
    vsb.config(command=tree.yview)
    hsb.config(command=tree.xview)
    vsb.pack(side="right", fill="y")
    hsb.pack(side="bottom", fill="x")
    tree.pack(side="left", fill="both", expand=True)

    # === STYLE RUUU GRID LAO HEADINGNA ===
    style = ttk.Style()
    style.configure("Treeview", rowheight=24, borderwidth=1, relief="solid")
    style.layout("Treeview", [('Treeview.treearea', {'sticky': 'nswe'})])
    style.configure("Treeview.Heading", font=("Segoe UI", 10, "bold"))

    widths = [80, 180, 100, 100, 100, 100, 100, 100, 220, 100, 80]
    anchors = ["center", "w"] + ["center"] * 9
    for col, w, a in zip(columns, widths, anchors):
        tree.column(col, width=w, anchor=a)
        tree.heading(col, text=col, command=lambda c=col: sort_column(tree, c, False))

    filters = {
        "search": search_var,
        "rak": rak_var,
        "expired_only": expired_var,
        "rak_combo": rak_combo
    }

    return tree, filters


# ----------------- UPDATE TABEL DENGAN WARNANASIHKE  ------------------
def update_table(tree, filters_dict, raw_data):
    tree.raw_data = raw_data

    rak_values = sorted({d.get("lokasi", "") for d in raw_data if d.get("lokasi")})
    filters_dict["rak_combo"]["values"] = ("Semua",) + tuple(rak_values)

    key = filters_dict["search"].get().lower()
    rak_filter = filters_dict["rak"].get()
    expired_only = filters_dict["expired_only"].get()
    now = datetime.now().date()

    tree.delete(*tree.get_children())

    for ob in raw_data:
        kode = ob.get("kode", "")
        nama = ob.get("nama", "")
        lokasi = ob.get("lokasi", "")
        exp_str = ob.get("expired", "")

        if key and key not in kode.lower() and key not in nama.lower():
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
        strip = stok.get("strip", 0)
        botol = stok.get("botol", 0)
        pcs   = stok.get("pcs", 0)
        tube  = stok.get("tube", 0)
        unit  = stok.get("unit", 0)
        box   = stok.get("box", 0)

        # jenis satuan utama dei box
        jenis_box = ""
        if strip > 0: jenis_box = "strip"
        elif unit > 0: jenis_box = "unit"
        elif pcs > 0: jenis_box = "pcs"
        elif tube > 0: jenis_box = "tube"
        elif botol > 0: jenis_box = "botol"

        stok_str = " / ".join(filter(None, [
            f"{strip} strip" if strip else "",
            f"{botol} botol" if botol else "",
            f"{pcs} pcs" if pcs else "",
            f"{tube} tube" if tube else "",
            f"{unit} unit" if unit else "",
            f"{box} box ({jenis_box})" if box else ""
        ]))

        row = (
            kode, nama,
            f"Rp{ob.get('harga_strip', 0)}",
            f"Rp{ob.get('harga_botol', 0)}",
            f"Rp{ob.get('harga_pcs', 0)}",
            f"Rp{ob.get('harga_tube', 0)}",
            f"Rp{ob.get('harga_unit', 0)}",
            f"Rp{ob.get('harga_box', 0)}",
            stok_str, exp_str, lokasi
        )

        tags = []
        if exp_date and exp_date < now:
            tags.append("expired")
        if box < 20:
            tags.append("lowstock")

        tree.insert("", "end", values=row, tags=tuple(tags))

    tree.tag_configure("expired", background="#FFCCCC")    # Merah muda
    tree.tag_configure("lowstock", background="#E8D257")   # Kuning terang


# ----------------- EXPORT VIEW DATA INPUTANAKAEM  --------------------------------
def export_view(tree):
    rows = [tree.item(i)["values"] for i in tree.get_children("")]
    if not rows:
        messagebox.showwarning("Kosong", "Tidak ada data untuk diekspor.")
        return

    df = pd.DataFrame(rows, columns=[
        "Kode", "Nama", "Harga Strip", "Harga Botol", "Harga PCS",
        "Harga Tube", "Harga Unit", "Harga Box", "Stok", "Expired", "Rak"
    ])
    path = filedialog.asksaveasfilename(defaultextension=".xlsx",
                                        filetypes=[("Excel Files", "*.xlsx")],
                                        initialfile="tabel_filtered.xlsx")
    if not path:
        return
    try:
        df.to_excel(path, index=False)
        messagebox.showinfo("Sukses", f"Data berhasil disimpan di:\n{os.path.abspath(path)}")
    except Exception as e:
        messagebox.showerror("Gagal", f"Gagal menyimpan file:\n{e}")
