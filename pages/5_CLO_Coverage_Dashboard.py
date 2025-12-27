import streamlit as st
import pandas as pd

st.title("📊 CLO Coverage Dashboard")

st.markdown("""
This dashboard summarizes how well Course Learning Outcomes (CLOs)  
are covered by **human-authored MCQs**.

- Green = sufficient coverage  
- Yellow = limited coverage  
- Red = no MCQs yet
""")

# -------------------------------------------------
# Guard checks
# -------------------------------------------------
if "clo_list" not in st.session_state:
    st.info("Please enter CLOs first.")
    st.stop()

if "mcqs" not in st.session_state or not st.session_state["mcqs"]:
    st.warning("No MCQs have been authored yet.")
    st.stop()

clo_list = st.session_state["clo_list"]
mcqs = st.session_state["mcqs"]

# -------------------------------------------------
# Build coverage table
# -------------------------------------------------
rows = []

for clo in clo_list:
    related_mcqs = [q for q in mcqs if q["CLO"] == clo]
    rows.append({
        "CLO": clo,
        "MCQ count": len(related_mcqs),
        "Referenced slides": sorted(
            {p for q in related_mcqs for p in q.get("slide_refs", [])}
        )
    })

df = pd.DataFrame(rows)

# -------------------------------------------------
# Coverage status
# -------------------------------------------------
def coverage_status(n):
    if n == 0:
        return "❌ No coverage"
    elif n < 3:
        return "⚠️ Limited"
    else:
        return "✅ Adequate"

df["Coverage status"] = df["MCQ count"].apply(coverage_status)

# -------------------------------------------------
# Display dashboard
# -------------------------------------------------
st.subheader("CLO Coverage Overview")
st.dataframe(df, use_container_width=True)

# -------------------------------------------------
# Visual summary
# -------------------------------------------------
st.subheader("Coverage summary")

summary = df["Coverage status"].value_counts().reset_index()
summary.columns = ["Status", "Number of CLOs"]

st.bar_chart(
    summary.set_index("Status"),
    use_container_width=True
)

# -------------------------------------------------
# Drill-down
# -------------------------------------------------
st.subheader("🔍 View MCQs by CLO")

selected_clo = st.selectbox("Select a CLO to inspect", clo_list)

filtered = [q for q in mcqs if q["CLO"] == selected_clo]

if not filtered:
    st.info("No MCQs for this CLO yet.")
else:
    for i, q in enumerate(filtered, 1):
        st.markdown(f"**MCQ {i}**")
        st.write(q["stem"])
        st.write(f"Correct answer: {q['correct']}")
        st.write(f"Slide references: {q['slide_refs']}")
        st.markdown("---")
