import streamlit as st
from google import genai
from google.genai import types

# ===================== KONFIGURASI =====================
# Ganti dengan API Key BARU Anda (format AQ.xxxx)
GGEMINI_API_KEY=YOUR_GEMINI_API_KEY

client = genai.Client(api_key=GEMINI_API_KEY)

# ===================== KONFIGURASI STREAMLIT =====================
st.set_page_config(
    page_title="EduGuide AI - Asisten Belajar",
    page_icon="📚",
    layout="centered"
)

# ===================== INISIALISASI SESSION STATE =====================
if "history" not in st.session_state:
    st.session_state.history = []  # list of {"role": "user"/"model", "content": text}

if "temperature" not in st.session_state:
    st.session_state.temperature = 0.7

# ===================== SIDEBAR =====================
with st.sidebar:
    st.title("⚙️ Pengaturan AI")

    temp = st.slider(
        "Temperature",
        min_value=0.0,
        max_value=1.0,
        value=st.session_state.temperature,
        step=0.05,
        help="Nilai rendah = faktual & konsisten, tinggi = kreatif & bervariasi."
    )
    st.session_state.temperature = temp

    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.history = []
        st.rerun()

    st.divider()
    st.caption("📌 **Tips:**")
    st.caption("- Tanyakan materi pelajaran SMA/SMK")
    st.caption("- Minta penjelasan dengan lengkap dan sederhana")
    st.caption("- Minta rekomendasi video atau latihan soal")

# ===================== MAIN UI =====================
st.title("📚 EduGuide AI")
st.caption("Belajar Lebih Mudah Bersama AI")

# Tampilkan pesan selamat datang jika belum ada history
if not st.session_state.history:
    with st.chat_message("assistant"):
        st.markdown("Halo! 👋 Saya **EduGuide AI**, asisten belajar untuk siswa SMA/SMK.")
        st.markdown("Silakan tanyakan materi pelajaran yang ingin kamu pelajari!")
        st.markdown("Contoh: *'Jelaskan apa itu fotosintesis?'*")

# Tampilkan seluruh riwayat percakapan
for msg in st.session_state.history:
    role = msg["role"]
    content = msg["content"]
    with st.chat_message(role):
        st.markdown(content)

# ===================== INPUT PENGGUNA =====================
prompt = st.chat_input("Tulis pertanyaan di sini...")

if prompt:
    # 1. Tambahkan pertanyaan user ke history dan tampilkan
    st.session_state.history.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    # 2. Buat konten chat untuk dikirim ke model
    contents = []
    for msg in st.session_state.history:
        role = "user" if msg["role"] == "user" else "model"
        contents.append(types.Content(
            role=role,
            parts=[types.Part(text=msg["content"])]
        ))

    # 3. Konfigurasi generation
    generate_config = types.GenerateContentConfig(
        temperature=st.session_state.temperature,
        top_p=0.95,
        top_k=40,
        max_output_tokens=8192,
    )

    # 4. Kirim ke Gemini
    with st.chat_message("assistant"):
        with st.spinner("Sedang berpikir..."):
            try:
                response = client.models.generate_content(
                    model="gemini-3.5-flash",  # <-- Ubah ke versi 3.5 terbaru
                    contents=contents,
                    config=generate_config
                )
                full_response = response.text
                st.markdown(full_response)
                st.session_state.history.append({"role": "model", "content": full_response})
            except Exception as e:
                error_msg = f"❌ Terjadi kesalahan: {str(e)}"
                st.error(error_msg)