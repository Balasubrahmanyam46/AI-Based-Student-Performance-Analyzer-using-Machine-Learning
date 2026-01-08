import streamlit as st
import pandas as pd
import plotly.express as px

from utils.auth import authenticate
from utils.student_auth import student_login
from utils.db_connection import get_connection
from utils.predictions import predict_grade
from utils.analysis import pass_fail, subject_analysis, suggestions, grade_to_performance

st.set_page_config(page_title="Student Performance System", layout="wide")

# ---------------- SESSION STATE INIT ----------------
if "teacher_logged" not in st.session_state:
    st.session_state.teacher_logged = False
if "student_logged" not in st.session_state:
    st.session_state.student_logged = False
if "login_type" not in st.session_state:
    st.session_state.login_type = None
if "refresh_counter" not in st.session_state:
    st.session_state.refresh_counter = 0

# ---------------- LOGIN TYPE ----------------
login_type = st.sidebar.selectbox(
    "Login As",
    ["Teacher", "Student"],
    index=0,
    key="login_type_select"
)

# Reset login if switching user type
if st.session_state.login_type != login_type:
    st.session_state.teacher_logged = False
    st.session_state.student_logged = False
    st.session_state.login_type = login_type

# ================== TEACHER VIEW ==================
if login_type == "Teacher":
    st.title("👩‍🏫 Teacher Login")

    # Login form
    if not st.session_state.teacher_logged:
        t_user = st.text_input("Username", key="t_user")
        t_pass = st.text_input("Password", type="password", key="t_pass")
        if st.button("Login", key="t_login"):
            teacher = authenticate(t_user, t_pass)
            if teacher:
                st.session_state.teacher_logged = True
                st.success("Login successful")
                st.session_state.refresh_counter += 1
            else:
                st.error("Invalid credentials")
        st.stop()  # stop until login

    # ---------------- FETCH STUDENTS ----------------
    conn = get_connection()
    students_df = pd.read_sql("SELECT * FROM students", conn)
    conn.close()

    # ---------------- STUDENT RECORDS ----------------
    st.subheader("📋 Student Records")
    st.dataframe(students_df, use_container_width=True)

    # ---------------- DELETE STUDENT ----------------
    st.subheader("❌ Delete Student")
    del_id = st.number_input("StudentID", min_value=1, step=1, key="del_id")
    if st.button("Delete Student", key="del_btn"):
        conn = get_connection()
        cur = conn.cursor()
        cur.execute("DELETE FROM student_scores WHERE StudentID=%s", (del_id,))
        cur.execute("DELETE FROM students WHERE StudentID=%s", (del_id,))
        conn.commit()
        conn.close()
        st.success(f"Student {del_id} deleted successfully")
        st.session_state.refresh_counter += 1

    # ---------------- REPORTS ----------------
    st.subheader("📈 Reports for Existing Students")
    reports = []

    for _, s in students_df.iterrows():
        scores = {
            "Math": s["Math"],
            "Physics": s["Physics"],
            "Chemistry": s["Chemistry"],
            "English": s["English"]
        }
        marks_list = list(scores.values()) + [s["Attendance"]]
        grade = predict_grade(marks_list)
        status = pass_fail(scores)
        performance = grade_to_performance(grade)
        weak, _ = subject_analysis(scores)
        tips = suggestions(s["Attendance"], weak)

        reports.append({
            "StudentID": s["StudentID"],
            "Name": s["Name"],
            "Predicted_Grade": grade,
            "Status": status,
            "Performance": performance,
            "Weak_Subjects": ", ".join(weak) if weak else "None",
            "Suggestions": "; ".join(tips)
        })

    report_df = pd.DataFrame(reports)
    st.dataframe(report_df, use_container_width=True)

    # ---------------- PIE CHART ----------------
    grade_counts = report_df["Predicted_Grade"].value_counts().reset_index()
    grade_counts.columns = ["Grade", "Count"]
    color_map = {"A": "darkgreen", "B": "lightgreen", "C": "yellow", "D": "orange", "F": "red"}
    pie_fig = px.pie(
        grade_counts,
        names="Grade",
        values="Count",
        title="📊 Grade Distribution",
        color="Grade",
        color_discrete_map=color_map
    )
    st.plotly_chart(pie_fig, use_container_width=True)

    # ---------------- ADD STUDENT ----------------
    st.subheader("➕ Add New Student")
    with st.form("add_student_form"):
        name = st.text_input("Name")
        username = st.text_input("Username")
        password = st.text_input("Password")
        attendance = st.number_input("Attendance", 0, 100, 80)
        math = st.number_input("Math", 0, 100, 70)
        physics = st.number_input("Physics", 0, 100, 70)
        chemistry = st.number_input("Chemistry", 0, 100, 70)
        english = st.number_input("English", 0, 100, 70)
        submit = st.form_submit_button("Add Student & Predict")

    if submit:
        conn = get_connection()
        cur = conn.cursor(dictionary=True)
        cur.execute("SELECT 1 FROM students WHERE username=%s", (username,))
        if cur.fetchone():
            st.warning("⚠️ Username already exists")
            conn.close()
        else:
            cur.execute(
                "INSERT INTO students (Name, Math, Physics, Chemistry, English, Attendance, username, password) "
                "VALUES (%s,%s,%s,%s,%s,%s,%s,%s)",
                (name, math, physics, chemistry, english, attendance, username, password)
            )
            conn.commit()
            cur.execute("SELECT * FROM students WHERE username=%s", (username,))
            student = cur.fetchone()
            conn.close()

            # PREDICTION
            scores = {"Math": student["Math"], "Physics": student["Physics"],
                      "Chemistry": student["Chemistry"], "English": student["English"]}
            marks_list = list(scores.values()) + [student["Attendance"]]
            grade = predict_grade(marks_list)
            status = pass_fail(scores)
            performance = grade_to_performance(grade)
            weak, _ = subject_analysis(scores)
            tips = suggestions(student["Attendance"], weak)

            st.success("Student added successfully")
            st.subheader(f"📊 Prediction for {student['Name']}")
            st.write("Grade:", grade)
            st.write("Status:", status)
            st.write("Performance:", performance)
            st.write("Weak Subjects:", weak if weak else "None")
            for t in tips:
                st.write("-", t)
            st.session_state.refresh_counter += 1

# ================== STUDENT VIEW ==================
else:
    st.title("🎓 Student Login")

    if not st.session_state.student_logged:
        s_user = st.text_input("Username", key="s_user")
        s_pass = st.text_input("Password", type="password", key="s_pass")
        if st.button("Login", key="s_login"):
            student = student_login(s_user, s_pass)
            if student:
                st.session_state.student_logged = student
                st.success("Login successful")
                st.session_state.refresh_counter += 1
            else:
                st.error("Invalid credentials")
        st.stop()

    student = st.session_state.student_logged
    st.subheader(f"👤 Welcome {student['Name']}")

    scores = {"Math": student["Math"], "Physics": student["Physics"],
              "Chemistry": student["Chemistry"], "English": student["English"]}

    st.dataframe(pd.DataFrame(scores.items(), columns=["Subject", "Marks"]),
                 use_container_width=True)

    marks_list = list(scores.values()) + [student["Attendance"]]
    grade = predict_grade(marks_list)
    status = pass_fail(scores)
    performance = grade_to_performance(grade)
    weak, _ = subject_analysis(scores)
    tips = suggestions(student["Attendance"], weak)

    st.subheader("📊 Performance Analysis")
    st.write("Grade:", grade)
    st.write("Status:", status)
    st.write("Performance:", performance)

    bar_fig = px.bar(
        x=list(scores.keys()),
        y=list(scores.values()),
        title="📊 Subject-wise Marks",
        color=list(scores.values())
    )
    st.plotly_chart(bar_fig, use_container_width=True)

    st.subheader("Suggestions")
    for t in tips:
        st.write("-", t)
