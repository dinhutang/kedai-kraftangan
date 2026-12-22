import streamlit as st

# ========== TETAPAN HALAMAN ==========
st.set_page_config(
    page_title="Kedai Kraftangan Kita",
    page_icon="🏪",
    layout="wide"
)

# ========== TAJUK & PENGENALAN ==========
st.title("🏪 Kedai Kraftangan Kita")
st.subheader("Selamat Datang ke Pusat Kraftangan Buatan Tangan")

st.write("---")

# ========== GAMBAR ==========
st.image(
    "https://upload.wikimedia.org/wikipedia/commons/thumb/1/15/Kerajinan_tangan_dari_kayu.JPG/640px-Kerajinan_tangan_dari_kayu.JPG",
    caption="Kraftangan unik buatan tangan",
    use_container_width=True
)

st.write("---")

# ========== RUANG KIRA HARGA ==========
st.header("🧮 Kira Harga Akhir")

col1, col2 = st.columns(2)

with col1:
    harga_barang = st.number_input("Masukkan harga barang (RM)", min_value=0, value=0)

with col2:
    kuantiti = st.number_input("Masukkan jumlah belian", min_value=1, value=1)

if st.button("✨ Kira Sekarang!", type="primary"):
    jumlah = harga_barang * kuantiti
    st.success(f"✅ Jumlah Keseluruhan: *RM {jumlah:.2f}*")

st.write("---")

# ========== TENTANG KAMI ==========
st.header("📜 Tentang Kami")
st.info("Kami menghasilkan pelbagai jenis kraftangan buatan tangan yang unik untuk dipasarkan ke dalam dan luar negara.")
