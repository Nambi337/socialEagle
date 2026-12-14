import streamlit as st
# Page configuration
st.set_page_config(page_title="Student Grade Calculator", page_icon="🎓")
st.title("🎓 Student Grade Calculator")

# Initialize session state to store student records across button clicks
if "student_records" not in st.session_state:
    st.session_state.student_records = []


def calculate_grade(marks: int) -> str:
    """Return letter grade based on marks."""
    if marks >= 90:
        return "A"
    elif marks >= 80:
        return "B"
    elif marks >= 70:
        return "C"
    elif marks >= 60:
        return "D"
    else:
        return "E"


# --- Input Form ---
with st.form("grade_form", clear_on_submit=True):
    name_input = st.text_input("Student Name", placeholder="e.g., Rahul Sharma")
    marks_input = st.number_input("Marks (0 - 100)", min_value=0, max_value=100, step=1)
    submitted = st.form_submit_button("Calculate & Save Grade")

# --- Validation & Processing ---
if submitted:
    clean_name = name_input.strip().title()
    existing_names = [record["Name"] for record in st.session_state.student_records]

    if not clean_name:
        st.warning("⚠️ Please enter a valid student name.")
    elif clean_name in existing_names:
        st.error(f"❌ Data for **{clean_name}** already exists.")
    else:
        grade = calculate_grade(marks_input)
        st.session_state.student_records.append({
            "Name": clean_name,
            "Marks": marks_input,
            "Grade": grade
        })
        st.success(f"✅ **{clean_name}** scored **{marks_input}** — Grade: **{grade}**")

# --- Display Saved Records ---
if st.session_state.student_records:
    st.divider()
    st.subheader("📋 Entered Student Records")
    st.table(st.session_state.student_records)

    if st.button("Clear All Records"):
        st.session_state.student_records = []
        st.rerun()
        st.rerun()