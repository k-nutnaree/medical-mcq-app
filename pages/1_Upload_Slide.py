import streamlit as st
import pdfplumber

st.title("📤 Upload Lecture Slides")

uploaded_file = st.file_uploader(
    "Upload PDF slide",
    type=["pdf"]
)

if uploaded_file is not None:
    st.success(f"Uploaded: {uploaded_file.name}")

    slides = []

    with pdfplumber.open(uploaded_file) as pdf:
        for i, page in enumerate(pdf.pages):
            text = page.extract_text()
            if text:
                slides.append({
                    "page": i + 1,
                    "text": text
                })

    # ✅ บรรทัดนี้คือจุดที่พลาดก่อนหน้า (ตอนนี้ถูกแล้ว)
    st.info(f"Extracted text from {len(slides)} pages")

    # เก็บไว้ใช้ต่อหน้าอื่น
    st.session_state["slides"] = slides

    # แสดงตัวอย่างข้อความ
    st.subheader("📄 Preview extracted text (first 2 pages)")
    for s in slides[:2]:
        st.markdown(f"**Page {s['page']}**")
        st.text(s["text"][:800])
