import streamlit as st
import re
from collections import Counter

st.title("📘 Clinical MCQ Examples (Context-aware, Illustrative)")

# -------------------------------------------------
# Disclaimer
# -------------------------------------------------
st.warning(
    "Disclaimer: The following questions are automatically generated examples "
    "for educational and faculty-development purposes only. "
    "They are intended to demonstrate clinical-style MCQ structure and reasoning, "
    "NOT for direct use in summative examinations."
)

# -------------------------------------------------
# Guard checks — must have context
# -------------------------------------------------
if "clo_list" not in st.session_state or "slides" not in st.session_state:
    st.info("Please upload lecture slides and enter CLOs before viewing examples.")
    st.stop()

clo_list = st.session_state["clo_list"]
slides = st.session_state["slides"]

# -------------------------------------------------
# Select CLO
# -------------------------------------------------
st.subheader("1️⃣ Select CLO")
selected_clo = st.selectbox("CLO", clo_list)

# -------------------------------------------------
# Select cognitive level
# -------------------------------------------------
st.subheader("2️⃣ Select cognitive level")
level = st.selectbox(
    "Cognitive level",
    [
        "Recall",
        "Understanding",
        "Application",
        "Integration / Comparison",
        "Clinical reasoning (light)"
    ]
)

st.markdown("---")

# -------------------------------------------------
# Keyword extraction from CLO + slides
# -------------------------------------------------
def extract_keywords(text):
    return re.findall(r"[A-Za-z]{4,}", text.lower())

clo_kw = extract_keywords(selected_clo)

slide_kw = []
for s in slides:
    slide_kw.extend(extract_keywords(s["text"]))

kw_counter = Counter(slide_kw)
common_kw = [k for k, _ in kw_counter.most_common(10)]

# -------------------------------------------------
# Infer topic (simple + explainable)
# -------------------------------------------------
topic = "general physiology"

if any(k in clo_kw for k in ["autonomic", "sympathetic", "parasympathetic"]):
    topic = "autonomic nervous system"
elif any(k in clo_kw for k in ["cardiac", "heart"]):
    topic = "cardiovascular physiology"
elif any(k in clo_kw for k in ["renal", "kidney"]):
    topic = "renal physiology"
elif any(k in clo_kw for k in ["respiratory", "lung"]):
    topic = "respiratory physiology"

st.caption(f"Detected topic from context: **{topic}**")
st.caption(f"Common keywords from slides: {', '.join(common_kw[:6])}")

# -------------------------------------------------
# Template-based MCQ examples (by level)
# -------------------------------------------------
templates = {
    "Recall": {
        "stem": f"Which physiological system is most directly involved in the regulation of the {topic}?",
        "choices": [
            "Sympathetic nervous system",
            "Parasympathetic nervous system",
            "Somatic nervous system",
            "Endocrine system",
            "Central nervous system",
        ],
        "correct": "Parasympathetic nervous system",
        "explanation": (
            "This recall-level example illustrates basic factual knowledge expected from "
            "introductory physiology. Such questions are useful for baseline assessment "
            "but should be limited in summative examinations."
        ),
        "reference": "Introductory physiology textbook"
    },

    "Understanding": {
        "stem": (
            f"Which mechanism best explains physiological regulation in the context of the {topic} "
            "under resting conditions?"
        ),
        "choices": [
            "Baseline autonomic neural input to target organs",
            "Primary regulation by circulating hormones",
            "Voluntary control via cortical pathways",
            "Local autoregulatory mechanisms independent of neural input",
            "Complete inhibition of intrinsic cellular activity",
        ],
        "correct": "Baseline autonomic neural input to target organs",
        "explanation": (
            "This understanding-level example focuses on mechanism rather than simple recall. "
            "Distractors reflect common misconceptions, such as confusing neural regulation "
            "with hormonal or voluntary control."
        ),
        "reference": "Core physiology (e.g., Ganong; Boron & Boulpaep)"
    },

    "Application": {
        "stem": (
            f"A physiological change is observed under resting conditions involving the {topic}. "
            "Which regulatory mechanism most directly accounts for this observation?"
        ),
        "choices": [
            "Predominant parasympathetic influence at rest",
            "Reduced circulating catecholamine levels",
            "Voluntary somatic nervous system activation",
            "Decreased metabolic demand of the target tissue",
            "Inhibition of intrinsic pacemaker mechanisms",
        ],
        "correct": "Predominant parasympathetic influence at rest",
        "explanation": (
            "This application-level example demonstrates how students are expected to interpret "
            "a physiological observation and link it to an underlying regulatory mechanism. "
            "Distractors are plausible but incorrect explanations."
        ),
        "reference": "Integrated physiology"
    },

    "Integration / Comparison": {
        "stem": (
            f"Which statement best differentiates two regulatory mechanisms involved in the {topic}?"
        ),
        "choices": [
            "One mechanism increases activity, whereas the other decreases activity",
            "Both mechanisms exert identical effects under all conditions",
            "One mechanism operates exclusively via hormones",
            "One mechanism is under voluntary control",
            "Both mechanisms are independent of neural input",
        ],
        "correct": "One mechanism increases activity, whereas the other decreases activity",
        "explanation": (
            "This integration-level example assesses the ability to distinguish closely related concepts. "
            "Such items are useful for identifying persistent misconceptions."
        ),
        "reference": "System-level physiology"
    },

    "Clinical reasoning (light)": {
        "stem": (
            f"A change in baseline physiological function is observed following adaptation or training. "
            f"Which regulatory change within the {topic} best explains this finding?"
        ),
        "choices": [
            "Enhanced baseline autonomic tone",
            "Increased receptor sensitivity to circulating hormones",
            "Structural damage to the target organ",
            "Impaired neural conduction pathways",
            "Reduced intrinsic activity of effector cells",
        ],
        "correct": "Enhanced baseline autonomic tone",
        "explanation": (
            "This clinical-style example applies physiological principles to a real-world observation "
            "without invoking specific diseases or treatments, mirroring NL/USMLE-style reasoning."
        ),
        "reference": "Preclinical clinical physiology"
    },
}

ex = templates[level]

# -------------------------------------------------
# Display example MCQ
# -------------------------------------------------
st.subheader(f"🩺 Illustrative MCQ Example — {level}")
st.caption(f"Textbook depth: {ex['reference']}")

st.markdown(f"**Stem (example):**  \n{ex['stem']}")

st.markdown("**Choices (example):**")
for i, c in zip(["A", "B", "C", "D", "E"], ex["choices"]):
    st.markdown(f"- {i}. {c}")

st.markdown(f"**Correct answer (example):** {ex['correct']}")

st.info(f"**Explanation (illustrative):**  \n{ex['explanation']}")

st.caption(
    "Teaching note: This example is generated from predefined templates and adapted "
    "to the current CLO and slide context. It is intended to guide item-writing strategy, "
    "not to provide reusable examination content."
)

