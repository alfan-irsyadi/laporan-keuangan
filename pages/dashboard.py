import streamlit as st
import pandas as pd
import plotly.express as px
from db import get_transactions

st.set_page_config(layout="wide")
st.title("📊 Dashboard Keuangan")

# Ambil data dari DB
df = get_transactions()

if df.empty:
    st.warning("Belum ada data transaksi. Silakan tambah transaksi di halaman utama.")
    st.stop()

# --- Proses Data ---
df['Tanggal'] = pd.to_datetime(df['tanggal'])
df['Bulan'] = df['Tanggal'].dt.to_period('M').astype(str)

# --- Filter ---
st.sidebar.header("Filter Data")
selected_month = st.sidebar.selectbox(
    "Pilih Bulan:",
    options=df['Bulan'].unique(),
    index=len(df['Bulan'].unique())-1
)
df_filtered = df[df['Bulan'] == selected_month]

# --- Ringkasan ---
total_pemasukan = df_filtered[df_filtered['jenis'] == 'Pemasukan']['jumlah'].sum()
total_pengeluaran = df_filtered[df_filtered['jenis'] == 'Pengeluaran']['jumlah'].sum()
saldo_akhir = total_pemasukan - total_pengeluaran

st.header(f"Ringkasan Bulan: {selected_month}")
col1, col2, col3 = st.columns(3)
col1.metric("Total Pemasukan", f"Rp {total_pemasukan:,.2f}")
col2.metric("Total Pengeluaran", f"Rp {total_pengeluaran:,.2f}")
col3.metric("Saldo Akhir", f"Rp {saldo_akhir:,.2f}")

st.markdown("---")

# --- Grafik ---
col_chart1, col_chart2 = st.columns(2)

with col_chart1:
    st.subheader("Pengeluaran per Kategori")
    df_pengeluaran = df_filtered[df_filtered['jenis'] == 'Pengeluaran']
    if not df_pengeluaran.empty:
        fig_pie = px.pie(df_pengeluaran, names='kategori', values='jumlah', hole=.3)
        st.plotly_chart(fig_pie, use_container_width=True)
    else:
        st.info("Tidak ada data pengeluaran untuk bulan ini.")

with col_chart2:
    st.subheader("Tren Pemasukan vs Pengeluaran")
    df_tren = df_filtered.groupby(['Tanggal', 'jenis'])['jumlah'].sum().reset_index()
    if not df_tren.empty:
        fig_line = px.line(df_tren, x='Tanggal', y='jumlah', color='jenis', markers=True)
        st.plotly_chart(fig_line, use_container_width=True)
    else:
        st.info("Tidak ada data tren untuk bulan ini.")

# --- Tabel Detail ---
st.subheader("Detail Transaksi Bulan Ini")
st.dataframe(df_filtered)
