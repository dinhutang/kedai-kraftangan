import streamlit as st

st.set_page_config(
    page_title="Kedai Kraftangan Kita",
    page_icon="🏪",
    layout="wide"
)

st.title("🏪 Kedai Kraftangan Kita")
st.subheader("Selamat Datang ke Pusat Kraftangan Buatan Tangan")
st.write("---")

# Guna gambar dari internet — tak perlu fail sendiri!
st.image(
    "https://images.unsplash.com/photo-1556911220-bff31c812dba?w=800",
    caption="Kraftangan unik buatan tangan",
    use_container_width=True
)

st.write("---")

st.header("🧮 Kira Harga Akhir")
col1, col2 = st.columns(2)
with col1:
    harga = st.number_input("Masukkan harga barang (RM)", min_value=0.0)
with col2:
    kuantiti = st.number_input("Masukkan jumlah belian", min_value=1)

if st.button("✨ Kira Sekarang!", type="primary"):
    jumlah = harga * kuantiti
    st.success(f"✅ Jumlah Keseluruhan: *RM {jumlah:.2f}*")

st.write("---")
st.header("📜 Tentang Kami")
st.info("Kami menghasilkan pelbagai jenis kraftangan buatan tangan yang unik.")
