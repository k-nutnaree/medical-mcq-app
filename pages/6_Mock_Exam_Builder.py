import streamlit as st
import random
import io

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4

# =================================================
# Page title
# =================================================
st.title("🧪 Mock Exam Builder (Form A / B)")

st.markdown("""
This tool assembles **mock examinations** from **human-authored MCQs**.

- No AI-generated questions  
- Transparent CLO linkage  
- Supports Form A / Form B  
""")

# =================================================
# Guard checks
# =================================================
if "mcqs" not in st.session_state or not st.session_state["mcqs"]:
    st.warning("No MCQs available. Please author MCQs first.")
    st.stop()

mcqs = st.session_state["mcqs"]

# =================================================
# 1) Select MCQs
# =================================================
st.subheader("1️⃣ Select MCQs for the exam")

options = {
    f"{i+1}. {q['stem'][:70]}... (CLO: {q['CLO']})": i
    for i, q in enumerate(mcqs)
}

selected_labels = st.multiselect(
    "Choose MCQs to include",
    options=list(options.keys())
)

if not selected_labels:
    st.info("Select at least one MCQ to build an exam.")
    st.stop()

selected_indices = [options[l] for l in selected_labels]
selected_mcqs = [mcqs[i] for i in selected_indices]

# =================================================
# 2) Exam settings
# =================================================
st.subheader("2️⃣ Exam settings")

exam_title = st.text_input("Exam title", "Mock Exam – Physiology")
shuffle_choices = st.checkbox("Shuffle answer choices for Form B", value=True)

# =================================================
# Helper: build exam forms
# =================================================
def build_form(mcq_list, shuffle=False):
    form = []
    for q in mcq_list:
        item = {
            "stem": q["stem"],
            "choices": q["choices"].copy(),
            "correct": q["correct"],
            "CLO": q["CLO"],
            "slide_refs": q.get("slide_refs", [])
        }
        if shuffle:
            choices = list(item["choices"].items())
            random.shuffle(choices)
            item["choices"] = dict(choices)
        form.append(item)
    return form

form_a = build_form(selected_mcqs, shuffle=False)
form_b = build_form(selected_mcqs, shuffle=shuffle_choices)

# =================================================
# Helper: export PDF
# =================================================
def export_exam_pdf(title, form, show_answers=False):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = []

    story.append(Paragraph(f"<b>{title}</b>", styles["Title"]))
    story.append(Spacer(1, 14))

    for i, q in enumerate(form, 1):
        story.append(Paragraph(f"<b>Q{i}. {q['stem']}</b>", styles["Normal"]))
        for k, v in q["choices"].items():
            line = f"{k}. {v}"
            if show_answers and k == q["correct"]:
                line += " ✔"
            story.append(Paragraph(line, styles["Normal"]))
        story.append(Spacer(1, 12))

    doc.build(story)
    buffer.seek(0)
    return buffer

# =================================================
# 3) Preview exams
# =================================================
st.subheader("3️⃣ Preview exam")

tabs = st.tabs(["Form A", "Form B"])

def render_form(form):
    for i, q in enumerate(form, 1):
        st.markdown(f"**Q{i}. {q['stem']}**")
        for k, v in q["choices"].items():
            st.write(f"{k}. {v}")
        st.caption(f"CLO: {q['CLO']} | Slide refs: {q['slide_refs']}")
        st.markdown("---")

with tabs[0]:
    st.markdown(f"### {exam_title} – Form A")
    render_form(form_a)

with tabs[1]:
    st.markdown(f"### {exam_title} – Form B")
    render_form(form_b)

# =================================================
# 4) Export section
# =================================================
st.subheader("📤 Export exam (PDF)")

col1, col2 = st.columns(2)

with col1:
    pdf_a = export_exam_pdf(
        exam_title + " – Form A",
        form_a,
        show_answers=False
    )
    st.download_button(
        "⬇️ Download Form A (PDF)",
        pdf_a,
        file_name="mock_exam_form_a.pdf",
        mime="application/pdf"
    )

with col2:
    pdf_b = export_exam_pdf(
        exam_title + " – Form B",
        form_b,
        show_answers=False
    )
    st.download_button(
        "⬇️ Download Form B (PDF)",
        pdf_b,
        file_name="mock_exam_form_b.pdf",
        mime="application/pdf"
    )

st.markdown("---")

pdf_ans = export_exam_pdf(
    exam_title + " – Answer Key",
    form_a,
    show_answers=True
)

st.download_button(
    "⬇️ Download Answer Key (PDF)",
    pdf_ans,
    file_name="mock_exam_answer_key.pdf",
    mime="application/pdf"
)

# =================================================
# 5) Save exam (session only)
# =================================================
if st.button("💾 Save exam to session"):
    st.session_state.setdefault("exams", []).append({
        "title": exam_title,
        "form_a": form_a,
        "form_b": form_b
    })
    st.success("Mock exam saved to session.")
