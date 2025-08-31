from fpdf import FPDF
from datetime import datetime
import os

# Direktori output PDF
OUTPUT_DIR = "nota_pdf"

def rupiah_format(angka):
    """Mengubah angka menjadi format mata uang Rupiah"""
    return f"Rp{angka:,.0f}".replace(",", ".")

def cetak_struk(nama_obat, jumlah, harga_satuan, total_harga):
    """
    Cetak struk PDF untuk satu item pembelian.
    """
    if not os.path.exists(OUTPUT_DIR):
        os.makedirs(OUTPUT_DIR)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Header
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "APOTEK KAMILA FARMA", ln=True, align='C')
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, "Jl. Gajah Mada No.10, Penatoi, Kec. Mpunda", ln=True, align='C')
    pdf.cell(0, 8, "Kab. Bima, Nusa Tenggara Bar. 84116", ln=True, align='C')
    pdf.ln(5)

    # Tanggal
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, f"Tanggal: {waktu}", ln=True)
    pdf.cell(0, 8, "-"*45, ln=True)

    # Detail Item
    pdf.cell(0, 8, f"{nama_obat} x{jumlah} @ {rupiah_format(harga_satuan)} = {rupiah_format(total_harga)}", ln=True)

    pdf.cell(0, 8, "-"*45, ln=True)
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"Total: {rupiah_format(total_harga)}", ln=True)

    # Footer
    pdf.set_font("Arial", '', 10)
    pdf.cell(0, 10, "Terima kasih telah berbelanja di Apotek Kamila Farma.", ln=True, align='C')

    # Simpan file
    filename = f"struk_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = os.path.join(OUTPUT_DIR, filename)
    pdf.output(path)

    return path

def cetak_nota(transaksi, output_dir=OUTPUT_DIR):
    """
    Cetak nota PDF untuk transaksi berisi banyak item.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)

    # Header
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "APOTEK KAMILA FARMA", ln=True, align='C')
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, "Jl. Gajah Mada No.10, Penatoi, Kec. Mpunda", ln=True, align='C')
    pdf.cell(0, 8, "Kab. Bima, Nusa Tenggara Bar. 84116", ln=True, align='C')
    pdf.ln(5)

    # Tanggal
    waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, f"Tanggal: {waktu}", ln=True)
    pdf.cell(0, 8, "-"*45, ln=True)

    # Detail Item
    total = 0
    for item in transaksi.get("items", []):
        nama = item.get("nama", "-")
        jumlah = item.get("jumlah", 0)
        harga = item.get("harga", 0)
        subtotal = jumlah * harga
        total += subtotal
        pdf.cell(0, 8, f"{nama} x{jumlah} @ {rupiah_format(harga)} = {rupiah_format(subtotal)}", ln=True)

    pdf.cell(0, 8, "-"*45, ln=True)

    # Total
    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"Total: {rupiah_format(total)}", ln=True)

    # Footer
    pdf.set_font("Arial", '', 10)
    pdf.cell(0, 10, "Terima kasih telah berbelanja di Apotek Kamila Farma.", ln=True, align='C')

    filename = f"nota_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = os.path.join(output_dir, filename)
    pdf.output(path)

    return path

def cetak_nota_massal(daftar_transaksi, nama_penjaga, output_dir=OUTPUT_DIR):
    """
    Cetak nota PDF untuk banyak transaksi hari ini.
    """
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)

    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=11)

    # Header
    pdf.set_font("Arial", 'B', 14)
    pdf.cell(0, 10, "LAPORAN TRANSAKSI HARI INI", ln=True, align='C')
    pdf.set_font("Arial", '', 11)
    pdf.cell(0, 8, "APOTEK KAMILA FARMA", ln=True, align='C')
    pdf.cell(0, 8, "Jl. Gajah Mada No.10, Penatoi, Kec. Mpunda", ln=True, align='C')
    pdf.cell(0, 8, "Kab. Bima, Nusa Tenggara Bar. 84116", ln=True, align='C')
    pdf.ln(5)

    waktu = datetime.now().strftime("%d-%m-%Y %H:%M:%S")
    pdf.cell(0, 8, f"Tanggal Cetak: {waktu}", ln=True)
    pdf.cell(0, 8, f"Penjaga Kasir: {nama_penjaga}", ln=True)
    pdf.cell(0, 8, "-"*60, ln=True)

    total_harian = 0
    for idx, transaksi in enumerate(daftar_transaksi, 1):
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(0, 8, f"Transaksi #{idx}", ln=True)
        pdf.set_font("Arial", '', 11)

        total_transaksi = 0
        for item in transaksi.get("items", []):
            nama = item.get("nama", "-")
            jumlah = item.get("jumlah", 0)
            harga = item.get("harga", 0)
            subtotal = jumlah * harga
            total_transaksi += subtotal
            pdf.cell(0, 8, f"{nama} x{jumlah} @ {rupiah_format(harga)} = {rupiah_format(subtotal)}", ln=True)

        total_harian += total_transaksi
        pdf.set_font("Arial", 'I', 11)
        pdf.cell(0, 8, f"Subtotal: {rupiah_format(total_transaksi)}", ln=True)
        pdf.cell(0, 8, "-"*60, ln=True)

    pdf.set_font("Arial", 'B', 12)
    pdf.cell(0, 10, f"Total Pendapatan Hari Ini: {rupiah_format(total_harian)}", ln=True)

    pdf.set_font("Arial", '', 10)
    pdf.ln(4)
    pdf.cell(0, 10, "Dicetak otomatis oleh sistem Apotek Kamila Farma", ln=True, align='C')

    filename = f"laporan_harian_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"
    path = os.path.join(output_dir, filename)
    pdf.output(path)

    return path
