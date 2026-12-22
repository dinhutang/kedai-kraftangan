


import streamlit as st

st.title("🏪 Kedai Kraftangan Kita")
st.subheader("Selamat Datang!")

st.subheader("📊 Kira Harga Akhir")
harga = st.number_input("Masukkan harga barang:", min_value=0)
kuantiti = st.number_input("Masukkan jumlah belian:", min_value=1)

if st.button("Kira Sekarang"):
    jumlah = harga * kuantiti
    
    if jumlah >= 1000:
        diskaun = jumlah * 10 / 100
        jumlah = jumlah - diskaun
        st.success(f"🎉 Tahniah! Dapat diskaun 10% — Jimat RM{int(diskaun)}")
    
    st.info(f"**JUMLAH BAYAR: RM{int(jumlah)}**")

st.write("---")

st.subheader("💬 Tanya Pembantu")
tanya = st.text_input("Taip soalan anda:")

if tanya:
    tanya_kecil = tanya.lower()
    
    if "hai" in tanya_kecil:
        st.write("🤖 Hai! Apa khabar?")
    elif "harga" in tanya_kecil:
        st.write("🤖 Guna kotak di atas untuk kira harga barang!")
    elif "terima kasih" in tanya_kecil:
        st.write("🤖 Sama-sama! Semoga berjumpa lagi 😊")
    else:
        st.write("🤖 Maaf, saya masih belajar — cuba tanya tentang harga!")
