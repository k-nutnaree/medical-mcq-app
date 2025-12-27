import streamlit as st
import re
import pandas as pd

st.title("🎯 CLO Overview & Mapping")

st.markdown("""
กรอก Course Learning Outcomes (CLOs) ของรายวิชานี้  
ระบบจะ **ช่วยแนะนำ** ความสอดคล้องจาก slide  
แต่ **ผู้เขียนเป็นคนเลือกเอง**
""")

# ---------------------------
# 1) Input CLOs
# ---------------------------
st.subheader("1️⃣ Enter CLOs")

clo_text = st.text_area(
    "One CLO per line",
    height=200,
    placeholder="Example:\nExplain autonomic nervous system physiology\nIdentify sympathetic vs parasympathetic effects"
)

if clo_text:
    clo_list = [c.strip() for c in clo_text.split("\n") if c.strip()]
    st.session_state["clo_list"] = clo_list

    st.success(f"Loaded {len(clo_list)} CLOs")

    clo_df = pd.DataFrame({"CLO": clo_list})
    st.dataframe(clo_df)

# ---------------------------
# 2) Auto-suggest mapping (keyword overlap)
# ---------------------------
st.subheader("2️⃣ Slide–CLO Alignment (Suggestion only)")

if "slides" not in st.session_state:
    st.warning("Please upload slides first (Upload Slide page)")
elif "clo_list" not in st.session_state:
    st.warning("Please enter CLOs above")
else:
    slides = st.session_state["slides"]
    clo_list = st.session_state["clo_list"]

    def keywords(text):
        return set(re.findall(r"[A-Za-z]{4,}", text.lower()))

    rows = []
    for clo in clo_list:
        clo_kw = keywords(clo)
        for s in slides:
            slide_kw = keywords(s["text"])
            if clo_kw:
                score = len(clo_kw & slide_kw) / len(clo_kw)
            else:
                score = 0
            rows.append({
                "CLO": clo,
                "Slide page": s["page"],
                "Alignment score": round(score, 2)
            })

    df_map = pd.DataFrame(rows)
    st.dataframe(
        df_map.sort_values("Alignment score", ascending=False),
        use_container_width=True
    )

    st.info("⚠️ Alignment score is a suggestion only. Final CLO selection is human decision.")
