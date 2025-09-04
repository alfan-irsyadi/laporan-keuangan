import streamlit as st
import pandas as pd
from datetime import datetime
from db import init_db, add_transaction, get_transactions

# Inisialisasi DB
init_db()

# Inisialisasi kategori default (disimpan di session_state agar dinamis)
if "categories" not in st.session_state:
    st.session_state.categories = {
        "Pengeluaran": ["Makanan", "Transportasi", "Tagihan", "Hiburan", "Belanja"],
        "Pemasukan": ["Gaji", "Bonus", "Pendapatan Sampingan"]
    }

st.title("💰 Pencatat Keuangan")
st.write("Halaman ini untuk menambah transaksi baru. Cek ringkasan di menu Dashboard.")

# --- Tambah Kategori Baru ---
with st.expander("➕ Tambah Kategori Baru"):
    with st.form("new_category_form", clear_on_submit=True):
        jenis_kategori_baru = st.selectbox("Jenis Kategori", ["Pengeluaran", "Pemasukan"], key="jenis_kategori")
        nama_kategori_baru = st.text_input("Nama Kategori Baru")
        
        submitted_kategori = st.form_submit_button("Tambah Kategori")
        
        if submitted_kategori and nama_kategori_baru:
            st.session_state.categories[jenis_kategori_baru].append(nama_kategori_baru)
            st.success(f"Kategori '{nama_kategori_baru}' berhasil ditambahkan!")

# --- Form Tambah Transaksi ---
st.header("📝 Tambah Transaksi Baru")

# SOLUSI 1: Pindahkan jenis transaksi keluar dari form
jenis = st.selectbox("Jenis Transaksi", ["Pengeluaran", "Pemasukan"], key="jenis_transaksi_main")

with st.form("transaction_form", clear_on_submit=True):
    tgl_transaksi = st.date_input("Tanggal Transaksi", datetime.now())
    
    # Dropdown kategori dinamis berdasarkan jenis transaksi
    kategori = st.selectbox("Kategori", st.session_state.categories[jenis], key="kategori_form")
        
    jumlah = st.number_input("Jumlah (Rp)", min_value=0.0, format="%.2f", key="jumlah_form")
    deskripsi = st.text_area("Deskripsi (Opsional)", key="deskripsi_form")
    
    submitted_transaksi = st.form_submit_button("Simpan Transaksi")

if submitted_transaksi:
    if kategori and jumlah > 0:
        add_transaction(tgl_transaksi, jenis, kategori, jumlah, deskripsi)
        st.success("Transaksi berhasil disimpan!")
    else:
        st.error("Mohon pilih Kategori dan isi Jumlah dengan benar.")

# --- Riwayat Transaksi ---
st.header("📜 Riwayat Transaksi Terakhir")
df = get_transactions()
if not df.empty:
    st.dataframe(df.tail())
else:
    st.info("Belum ada transaksi yang tercatat.")