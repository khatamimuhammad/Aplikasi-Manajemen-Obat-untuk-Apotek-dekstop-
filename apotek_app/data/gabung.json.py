import json
import os

# Pastikan folder data/ ada
os.makedirs("data", exist_ok=True)

# File path
file_log_lama = "data/stock_log.json"
file_log_baru = "data/stok_masuk.json"

# Baca file log lama (stock_log.json)
try:
    with open(file_log_lama, "r") as f:
        log_lama = json.load(f)
except FileNotFoundError:
    log_lama = []

# Baca file log baru (stok_masuk.json)
try:
    with open(file_log_baru, "r") as f:
        log_baru = json.load(f)
except FileNotFoundError:
    log_baru = []

# Gabungkan dan hindari duplikat berdasarkan (tanggal, kode, qty, tipe)
def entry_key(entry):
    return (entry["tanggal"], entry["kode"], entry["qty"], entry["tipe"])

gabungan = log_baru.copy()
log_baru_keys = set(entry_key(e) for e in log_baru)

for entry in log_lama:
    if entry_key(entry) not in log_baru_keys:
        gabungan.append(entry)

# Simpan ke stok_masuk.json
with open(file_log_baru, "w") as f:
    json.dump(gabungan, f, indent=2)

#Optional: hapus stock_log.json kalau sudah tidak dipakai
os.remove(file_log_lama)

print(f"✅ Berhasil digabung! Total entri sekarang: {len(gabungan)}")
