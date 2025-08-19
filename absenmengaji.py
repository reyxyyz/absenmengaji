import streamlit as st
import pandas as pd
from datetime import date, timedelta

# Contoh list nama peserta
NAMA_PESERTA = [
    "Ahmad", "Budi", "Cici", "Dedi", "Eka"
]

# Keterangan yang bisa dipilih
KETERANGAN = ["Hadir", "Tidak Hadir", "Sakit", "Pulang", "Izin"]

# Simulasi data absensi 15 hari disimpan di session_state
if "absensi" not in st.session_state:
    # Buat DataFrame kosong 15 hari x peserta
    tanggal_awal = date.today() - timedelta(days=14)
    dates = [tanggal_awal + timedelta(days=i) for i in range(15)]
    index = pd.MultiIndex.from_product([dates, NAMA_PESERTA], names=["Tanggal", "Nama"])
    st.session_state.absensi = pd.DataFrame(index=index, columns=["Keterangan"]).fillna("Tidak Hadir")

st.title("Absensi Mengaji Pondok")

# Pilih tanggal input absensi
tanggal_pilih = st.date_input("Pilih Tanggal Absensi:", value=date.today(),
                             min_value=date.today()-timedelta(days=14), max_value=date.today())

# Pilih nama peserta
nama_pilih = st.selectbox("Pilih Nama:", NAMA_PESERTA)

# Pilih keterangan hadir
ket_pilih = st.radio("Keterangan:", KETERANGAN)

# Tombol simpan absensi
if st.button("Simpan Absensi"):
    # Update dataframe session_state
    st.session_state.absensi.loc[(tanggal_pilih, nama_pilih), "Keterangan"] = ket_pilih
    st.success(f"Absensi {nama_pilih} pada {tanggal_pilih} tercatat: {ket_pilih}")

st.markdown("---")

st.subheader("Rekap Absensi dan Status IQOB")

# Ambil data absensi peserta terpilih selama 15 hari
data_peserta = st.session_state.absensi.xs(nama_pilih, level="Nama")

# Hitung jumlah alfa (tidak hadir tanpa keterangan selain sakit, pulang, izin)
alfa = data_peserta[~data_peserta["Keterangan"].isin(["Hadir", "Sakit", "Pulang", "Izin"])].shape[0]

# Tentukan iqob sesuai alfa
if alfa == 0:
    iqob = "Tidak Ada Alfa"
elif 1 <= alfa <= 3:
    iqob = "Bebas IQOB"
elif 4 <= alfa <= 7:
    iqob = "IQOB Ringan"
elif 8 <= alfa <= 10:
    iqob = "IQOB Sedang"
else:
    iqob = "IQOB Berat"

# Tampilkan tabel absensi peserta terpilih
st.write(f"Absensi {nama_pilih} selama 15 hari terakhir:")
st.dataframe(data_peserta)

st.write(f"Jumlah Alfa (absen tanpa keterangan): {alfa}")
st.write(f"Status IQOB: **{iqob}**")

# Opsi download absensi ke CSV
csv = st.session_state.absensi.reset_index().to_csv(index=False).encode('utf-8')
st.download_button(
    label="Download Semua Absensi (CSV)",
    data=csv,
    file_name='rekap_absensi_mengaji.csv',
    mime='text/csv',
)
