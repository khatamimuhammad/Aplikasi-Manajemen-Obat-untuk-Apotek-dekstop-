import json
import os
from datetime import datetime

DATA_FILE = "data/data_obat.json"
HISTORY_FILE = "data/riwayat_pembelian.json"
STOCK_LOG_FILE = "data/stok_masuk.json"


def load_file(path):
    if os.path.exists(path):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []


def save_file(data, path):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_data():
    return load_file(DATA_FILE)


def save_data(data):
    save_file(data, DATA_FILE)


def load_purchase_history():
    return load_file(HISTORY_FILE)


def save_purchase_history(history_entry):
    data = load_file(HISTORY_FILE)
    data.append(history_entry)
    save_file(data, HISTORY_FILE)


# Alias backward compatibility jika ada yang masih pakai nama ini
save_history = save_purchase_history


def record_stock_in(kode: str, nama: str, qty: int, jenis="masuk"):
    """Catat barang masuk atau keluar ke file stok_masuk.json"""
    log = load_file(STOCK_LOG_FILE)
    log.append({
        "tanggal": datetime.now().strftime("%Y-%m-%d"),
        "kode": kode,
        "nama": nama,
        "qty": qty,
        "tipe": jenis
    })
    save_file(log, STOCK_LOG_FILE)
