from datetime import datetime
import json
import os
import uuid

# Lokasi file JSON
HISTORY_FILE = "data/riwayat_pembelian.json"
OBAT_FILE = "data/obat.json"

# Fungsi bantu simpan file JSON
def save_file(data, path):
    with open(path, "w") as f:
        json.dump(data, f, indent=2)

# Fungsi muat data file JSON
def load_file(path):
    if os.path.exists(path):
        with open(path, "r") as f:
            try:
                return json.load(f)
            except:
                return []
    return []

# Fungsi beli dan cetak langsung
def proses_transaksi_dan_cetak(kasir_name, keranjang):
    obat_list = load_file(OBAT_FILE)
    now = datetime.now()
    id_transaksi = str(uuid.uuid4())
    tanggal = now.strftime("%Y-%m-%d")
    waktu = now.strftime("%Y-%m-%d %H:%M:%S")

    history = load_file(HISTORY_FILE)
    items_for_pdf = []

    for item in keranjang:
        kode = item["kode"]
        jumlah = item["jumlah"]
        tipe = item["tipe"]

        # Temukan data obat
        for obat in obat_list:
            if obat["kode"] == kode:
                nama = obat["nama"]
                harga = obat.get(f"harga_{tipe}", 0)

                # Kurangi stok
                if obat["stok"][tipe] < jumlah:
                    raise ValueError(f"Stok {tipe} untuk {nama} tidak cukup.")
                obat["stok"][tipe] -= jumlah

                # Simpan ke riwayat
                entry = {
                    "id_transaksi": id_transaksi,
                    "tanggal": tanggal,
                    "waktu": waktu,
                    "kode": kode,
                    "nama": nama,
                    "jumlah": f"{jumlah} {tipe}",
                    "total": jumlah * harga,
                    "kasir": kasir_name
                }
                history.append(entry)

                # Data untuk cetak PDF
                items_for_pdf.append({
                    "nama": f"{nama} ({tipe})",
                    "jumlah": jumlah,
                    "harga": harga
                })

    # Simpan update
    save_file(obat_list, OBAT_FILE)
    save_file(history, HISTORY_FILE)

    # Cetak PDF
    from utils.pdf_generator import cetak_nota
    path = cetak_nota({"items": items_for_pdf})
    return path  # untuk dibuka otomatis di aplikasi kasir
