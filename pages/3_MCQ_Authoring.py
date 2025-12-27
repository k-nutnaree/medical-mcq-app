import streamlit as st
import pandas as pd
import re

st.title("✍️ MCQ Authoring (Human-authored)")

st.markdown(
    "- ผู้เขียนข้อสอบ = มนุษย์ 100%\n"
    "- ระบบช่วยคิดเชิงโครงสร้าง (Guideline) เท่านั้น\n"
    "- ไม่มี AI generate ข้อสอบ"
)

# ---------------------------
# Guard checks
# ---------------------------
if "clo_list" not in st.session_state:
    st.warning("Please enter CLOs first (CLO Overview page)")
    st.stop()

if "slides" not in st.session_state:
    st.warning("Please upload slides first (Upload Slide page)")
    st.stop()

clo_list = st.session_state["clo_list"]
slides = st.session_state["slides"]

# ---------------------------
# 1) Select CLO
# ---------------------------
st.subheader("1️⃣ Select CLO")
selected_clo = st.selectbox("CLO", clo_list)

# ---------------------------
# 2) Guideline Mode
# ---------------------------
st.subheader("🧠 Help me think (Guideline mode)")
use_guideline = st.toggle("Enable guideline assistance", value=True)

if use_guideline:
    with st.expander("📘 Question skeletons", expanded=True):
        st.markdown(
            "Concept / Understanding\n\n"
            "Which of the following best describes [KEY MECHANISM]\n"
            "in the context of [SYSTEM / PROCESS]?\n\n"
            "Application / Interpretation\n\n"
            "A patient presents with [GENERAL SCENARIO].\n"
            "Which physiological mechanism best explains this finding?\n\n"
            "Comparison\n\n"
            "Which of the following correctly differentiates\n"
            "[CONCEPT A] from [CONCEPT B]?"
        )

    with st.expander("🎯 Guiding questions"):
        st.markdown(
            "- What level is this CLO testing? (recall / understanding / application)\n"
            "- What is the most common misconception?\n"
            "- What concept is similar but incorrect?\n"
            "- Which slide page(s) support the correct idea?"
        )

    with st.expander("🧪 Distractor design helper"):
        st.markdown(
            "- Wrong level of regulation\n"
            "- Reversed cause–effect\n"
            "- Correct concept, wrong context\n"
            "- Overgeneralization"
        )

    with st.expander("✅ Pre-save quality checklist"):
        st.markdown(
            "- Stem does not give clues\n"
            "- Choices similar in length\n"
            "- One best answer only\n"
            "- CLO is clearly assessed"
        )

# ---------------------------
# 3) Suggested slides
# ---------------------------
st.subheader("2️⃣ Suggested slide references")

def keywords(text):
    return set(re.findall(r"[A-Za-z]{4,}", text.lower()))

clo_kw = keywords(selected_clo)

suggested = []
for s in slides:
    slide_kw = keywords(s["text"])
    score = len(clo_kw & slide_kw) / len(clo_kw) if clo_kw else 0
    if score >= 0.5:
        suggested.append({
            "page": s["page"],
            "score": round(score, 2),
            "preview": s["text"][:200]
        })

if suggested:
    df_sug = pd.DataFrame(suggested).sort_values("score", ascending=False)
    st.dataframe(df_sug, use_container_width=True)
else:
    st.info("No strong slide suggestions found.")

selected_pages = st.multiselect(
    "Select slide pages to reference",
    options=[s["page"] for s in slides]
)

# ---------------------------
# 4) MCQ Authoring
# ---------------------------
st.subheader("3️⃣ Write MCQ")

stem = st.text_area("Question stem", height=120)

col1, col2 = st.columns(2)
with col1:
    A = st.text_input("Choice A")
    B = st.text_input("Choice B")
    C = st.text_input("Choice C")
with col2:
    D = st.text_input("Choice D")
    E = st.text_input("Choice E")

correct = st.selectbox("Correct answer", ["A", "B", "C", "D", "E"])

# ---------------------------
# 5) Save MCQ
# ---------------------------
if st.button("💾 Save MCQ"):
    if not stem or not A or not B or not C or not D or not E:
        st.error("Please complete stem and all choices")
    elif not selected_pages:
        st.error("Please select at least one slide reference")
    else:
        mcq = {
            "CLO": selected_clo,
            "stem": stem,
            "choices": {"A": A, "B": B, "C": C, "D": D, "E": E},
            "correct": correct,
            "slide_refs": selected_pages,
            "guideline_used": use_guideline
        }
        st.session_state.setdefault("mcqs", []).append(mcq)
        st.success("MCQ saved successfully 🎉")

# ---------------------------
# 6) Preview saved MCQs
# ---------------------------
st.subheader("📋 Saved MCQs")

if "mcqs" in st.session_state and st.session_state["mcqs"]:
    for i, q in enumerate(st.session_state["mcqs"], 1):
        st.markdown(f"**MCQ {i}**")
        st.write(q["stem"])
        st.write(f"CLO: {q['CLO']}")
        st.write(f"Slide refs: {q['slide_refs']}")
        st.write(f"Correct: {q['correct']}")
        st.markdown("---")
else:
    st.info("No MCQs saved yet")

