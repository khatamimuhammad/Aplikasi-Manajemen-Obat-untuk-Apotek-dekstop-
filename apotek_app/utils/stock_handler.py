import json, os
from datetime import datetime, timedelta
from utils.io_handler import load_data, save_data

LOG_PATH = "data/stock_log.json"
os.makedirs("data", exist_ok=True)


def _load_log() -> list:
    if not os.path.exists(LOG_PATH):
        return []
    with open(LOG_PATH, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_log(data: list):
    with open(LOG_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


def record_stock_in(kode: str, nama: str, qty: int):
    """Catat barang masuk (qty positif)."""
    log = _load_log()
    log.append(
        {
            "tanggal": datetime.now().strftime("%Y-%m-%d"),
            "kode": kode,
            "nama": nama,
            "qty": qty,
            "tipe": "masuk",
        }
    )
    _save_log(log)


def record_stock_out(kode: str, nama: str, qty: int):
    """Catat barang keluar (qty positif)."""
    # Kurangi stok di file obat
    obat_list = load_data()
    for ob in obat_list:
        if ob["kode"] == kode:
            # kurangi total stok (strip/botol vs box dihitung sendiri; di sini contoh box)
            if ob["stok"]["box"] >= qty:
                ob["stok"]["box"] -= qty
            else:
                ob["stok"]["box"] = 0
            break
    save_data(obat_list)

    # Tulis log
    log = _load_log()
    log.append(
        {
            "tanggal": datetime.now().strftime("%Y-%m-%d"),
            "kode": kode,
            "nama": nama,
            "qty": qty,
            "tipe": "keluar",
        }
    )
    _save_log(log)


def summary(period: str = "daily") -> list[dict]:
    """
    Kembalikan ringkasan per periode:
    period = "daily" | "weekly" | "monthly"
    """
    log = _load_log()
    now = datetime.now().date()

    if period == "daily":
        start = now
    elif period == "weekly":
        start = now - timedelta(days=6)
    else:  # monthly
        start = now.replace(day=1)

    result = {}
    for row in log:
        tgl = datetime.strptime(row["tanggal"], "%Y-%m-%d").date()
        if tgl < start:
            continue
        key = row["kode"]
        if key not in result:
            result[key] = {
                "kode": row["kode"],
                "nama": row["nama"],
                "masuk": 0,
                "keluar": 0,
            }
        if row["tipe"] == "masuk":
            result[key]["masuk"] += row["qty"]
        else:
            result[key]["keluar"] += row["qty"]
    return list(result.values())
