import streamlit as st
import pandas as pd
import re
from database.connect import get_connection
from modules.student_registration import add_student,get_students,get_student_by_id,update_student,delete_student
from modules.face_capture import capture_faces
from modules.face_training import train_face_model
from modules.face_recognition import recognize_faces
from modules.attendance import (
    get_attendance_records,
    get_today_attendance,
    get_last_7_days_attendance,
    get_holiday_name,
)
from modules.monthly_report import get_monthly_attendance_matrix
import calendar
import datetime
from io import BytesIO
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

# -------------------------------
# 1. PAGE CONFIGURATION
# -------------------------------

st.set_page_config(page_title="Smart Attendance System", page_icon="📸", layout="wide")

# -------------------------------
# 2. DATABASE INITIALIZATION
# -------------------------------

try:
    connection = get_connection()
    database_connected = True

except Exception as error:
    connection = None
    database_connected = False
    st.error(f"Database connection failed: {error}")

# -------------------------------
# 3. SIDEBAR NAVIGATION
# -------------------------------

st.sidebar.title("📸 Smart Attendance")

page = st.sidebar.radio(
    "Navigation",
    [
        "Register Student",
        "View Students",
        "Manage Students",
        "Face Enrollment",
        "Train Face Model",
        "Live Face Recognition",
        "Attendance Records",
        "Monthly Attendance Report",
        "Dashboard",
    ],
)

# -------------------------------
# 5. REGISTER STUDENT
# -------------------------------

if page == "Register Student":

    st.title("Register New Student")

    st.write("Enter the student's information below.")

    with st.form("student_registration_form"):

        full_name = st.text_input("Full Name", placeholder="Enter student name")

        email = st.text_input(
            "Email Address", placeholder="Enter email address (optional)"
        )

        submitted = st.form_submit_button("Register Student", width="stretch")

        if submitted:

            full_name = full_name.strip()
            email = email.strip()

            if not full_name:

                st.error("Student name is required.")

            elif len(full_name) > 100:

                st.error("Student name cannot exceed 100 characters.")

            elif len(email) > 150:

                st.error("Email cannot exceed 150 characters.")

            elif email and not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):

                st.error("Please enter a valid email address.")

            else:

                try:

                    student_id = add_student(full_name, email if email else None)

                    st.success(
                        f"Student registered successfully! " f"Student ID: {student_id}"
                    )

                except Exception as error:

                    st.error(f"Registration failed: {error}")


# -------------------------------
# 6. VIEW STUDENTS
# -------------------------------

elif page == "View Students":

    st.title("Registered Students")

    try:

        students = get_students()

        if students:

            df = pd.DataFrame(students)

            st.dataframe(df, width="stretch", hide_index=True)

            st.write(f"Total registered students: {len(students)}")

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Student Records",
                data=csv_data,
                file_name="students.csv",
                mime="text/csv",
            )

        else:

            st.info("No students registered yet.")

    except Exception as error:

        st.error(f"Unable to fetch students: {error}")


# -------------------------------
# 7. MANAGE STUDENTS
# -------------------------------

elif page == "Manage Students":

    st.title("Manage Student Records")

    try:

        students = get_students()

        if not students:

            st.info("No students available to manage.")

        else:

            student_ids = [student["student_id"] for student in students]

            selected_id = st.selectbox("Select Student ID", student_ids)

            student = get_student_by_id(selected_id)

            if student:

                st.subheader("Update Student Details")

                with st.form("update_student_form"):

                    updated_name = st.text_input(
                        "Full Name", value=student["full_name"]
                    )

                    updated_email = st.text_input(
                        "Email Address", value=student["email"] or ""
                    )

                    update_button = st.form_submit_button(
                        "Update Student", width="stretch"
                    )

                    if update_button:

                        updated_name = updated_name.strip()
                        updated_email = updated_email.strip()

                        if not updated_name:

                            st.error("Name cannot be empty.")

                        elif len(updated_name) > 100:

                            st.error("Name cannot exceed 100 characters.")

                        elif len(updated_email) > 150:

                            st.error("Email cannot exceed 150 characters.")

                        elif updated_email and not re.fullmatch(
                            r"[^@\s]+@[^@\s]+\.[^@\s]+", updated_email
                        ):

                            st.error("Enter a valid email address.")

                        else:

                            try:

                                updated = update_student(
                                    selected_id,
                                    updated_name,
                                    updated_email if updated_email else None,
                                )

                                if updated:
                                    st.success("Student updated successfully!")
                                else:
                                    st.warning("No changes were made.")

                            except Exception as error:

                                st.error(f"Update failed: {error}")

                st.divider()

                st.subheader("Delete Student")

                confirm_delete = st.checkbox(
                    f"I confirm deletion of student ID {selected_id}"
                )

                if st.button(
                    "Delete Student", type="secondary", disabled=not confirm_delete
                ):

                    try:

                        deleted = delete_student(selected_id)

                        if deleted:
                            st.success("Student deleted successfully!")
                            st.rerun()
                        else:
                            st.warning("Student record not found.")

                    except Exception:

                        st.error(
                            "Unable to delete this student. "
                            "Check whether attendance records are linked "
                            "to this student."
                        )

    except Exception as error:

        st.error(f"Unable to manage students: {error}")


# -------------------------------
# 8. FACE ENROLLMENT
# -------------------------------

elif page == "Face Enrollment":

    st.title("Face Enrollment")

    st.write("Capture facial images for registered students.")

    try:

        students = get_students()

        if not students:

            st.warning("Please register students before face enrollment.")

        else:

            # Create student selection
            student_options = {
                f"{s['student_id']} - {s['full_name']}": s["student_id"]
                for s in students
            }

            selected_student = st.selectbox(
                "Select Student", list(student_options.keys())
            )

            student_id = student_options[selected_student]

            student = get_student_by_id(student_id)

            st.info(f"Selected Student: {student['full_name']}")

            st.write("Before starting:")

            st.write("- Ensure the student has given consent.")

            st.write("- Keep only the selected student in front of the camera.")

            st.write("- Ensure sufficient lighting.")

            consent = st.checkbox(
                "I confirm that the student has consented "
                "to facial image collection."
            )

            if st.button("Start Face Capture", disabled=not consent, width="stretch"):

                st.warning(
                    "The webcam window will open separately. "
                    "Press Q in that window to stop."
                )

                try:

                    with st.spinner("Capturing face images..."):

                        captured = capture_faces(
                            student_id=student_id,
                            student_name=student["full_name"],
                            samples=50,
                        )

                    if captured > 0:

                        st.success(f"Successfully captured " f"{captured} face images!")

                    else:

                        st.warning("No new face images were captured.")

                except Exception as error:

                    st.error(f"Face capture failed: {error}")

    except Exception as error:

        st.error(f"Unable to load student information: {error}")


# -------------------------------
# 9. TRAIN FACE RECOGNITION MODEL
# -------------------------------

elif page == "Train Face Model":

    st.title("Train Face Recognition Model")

    st.write("Train the LBPH model using registered student face images.")

    st.warning(
        "Make sure face images have been collected " "for at least two students."
    )

    if st.button("Start Model Training", width="stretch"):

        try:

            with st.spinner("Training face recognition model..."):

                total_students, total_images = train_face_model()

            st.success("Model trained successfully!")

            col1, col2 = st.columns(2)

            col1.metric("Students Trained", total_students)

            col2.metric("Training Images", total_images)

            st.success("Model saved at trainer/face_model.yml")

        except Exception as error:

            st.error(f"Model training failed: {error}")


# --------------------------------
# 10. LIVE FACE RECOGNITION
# --------------------------------

elif page == "Live Face Recognition":

    st.title("Live Face Recognition")

    st.write("Recognize registered students using the webcam.")

    st.info(
        "Ensure that the face recognition model " "has been trained before starting."
    )

    threshold = st.slider(
        "Recognition Threshold",
        min_value=20,
        max_value=100,
        value=60,
        step=5,
        help="Lower values are stricter. Calibrate this using test images.",
    )

    st.warning(
        "The webcam will open in a separate window. "
        "Press Q in that window to stop recognition."
    )

    if st.button("Start Face Recognition", width="stretch"):

        try:

            recognize_faces(threshold=threshold)

            st.success("Face recognition stopped.")

        except Exception as error:

            st.error(f"Face recognition failed: {error}")


# --------------------------------
# 11. ATTENDANCE RECORDS
# --------------------------------

elif page == "Attendance Records":

    st.title("Attendance Records")

    st.subheader("Today's Attendance")

    try:

        today_records = get_today_attendance()

        if today_records:

            today_df = pd.DataFrame(today_records)

            st.dataframe(today_df, width="stretch", hide_index=True)

            st.metric("Students Present Today", len(today_records))

        else:

            st.info("No attendance recorded today.")

        st.divider()

        st.subheader("Complete Attendance History")

        all_records = get_attendance_records()

        if all_records:

            df = pd.DataFrame(all_records)

            st.dataframe(df, width="stretch", hide_index=True)

            csv_data = df.to_csv(index=False).encode("utf-8")

            st.download_button(
                label="Download Attendance Report",
                data=csv_data,
                file_name="attendance_report.csv",
                mime="text/csv",
            )

        else:

            st.info("No attendance history available.")

    except Exception as error:

        st.error(f"Unable to fetch attendance records: {error}")


# --------------------------------
# 12. Monthly ATTENDANCE RECORDS
# --------------------------------

elif page == "Monthly Attendance Report":

    st.title("Monthly Attendance Report")

    st.write("View daily attendance for every registered student.")

    col1, col2 = st.columns(2)

    with col1:
        selected_month = st.selectbox(
            "Select Month",
            options=list(range(1, 13)),
            format_func=lambda m: calendar.month_name[m],
            index=datetime.date.today().month - 1,
        )

    with col2:
        selected_year = st.number_input(
            "Select Year",
            min_value=2020,
            max_value=2100,
            value=datetime.date.today().year,
            step=1,
        )

    try:

        report_df = get_monthly_attendance_matrix(
            int(selected_year), int(selected_month)
        )

        if not report_df.empty:

            st.subheader(
                f"Attendance Sheet for "
                f"{calendar.month_name[selected_month]} - "
                f"{selected_year}"
            )

            # Summary metrics
            total_present = int(report_df["Present Count"].sum())
            total_absent = int(report_df["Absent Count"].sum())

            col1, col2, col3 = st.columns(3)

            col1.metric("Total Students", len(report_df))

            col2.metric("Total Present", total_present)

            col3.metric("Total Absent", total_absent)

            st.divider()

            # Display attendance matrix
            st.dataframe(report_df, width="stretch", hide_index=True)

            # -----------------------------
            # CREATE FORMATTED EXCEL REPORT
            # -----------------------------

            output = BytesIO()

            with pd.ExcelWriter(output, engine="openpyxl") as writer:

                report_df.to_excel(
                    writer, index=False, startrow=3, sheet_name="Attendance"
                )

                worksheet = writer.sheets["Attendance"]

                last_col = len(report_df.columns)

                # Title
                worksheet.merge_cells(
                    start_row=1, start_column=1, end_row=1, end_column=last_col
                )

                title_cell = worksheet.cell(row=1, column=1)

                title_cell.value = (
                    f"Attendance Sheet for "
                    f"{calendar.month_name[selected_month]} "
                    f"- {selected_year}"
                )

                title_cell.font = Font(bold=True, size=16, color="FFFFFF")

                title_cell.fill = PatternFill("solid", fgColor="4472C4")

                title_cell.alignment = Alignment(horizontal="center")

                # Month and year
                worksheet.cell(row=2, column=1, value="Month")

                worksheet.cell(
                    row=2, column=2, value=calendar.month_name[selected_month]
                )

                worksheet.cell(row=2, column=3, value="Year")

                worksheet.cell(row=2, column=4, value=int(selected_year))

                # Header formatting
                header_fill = PatternFill("solid", fgColor="4472C4")

                for cell in worksheet[4]:

                    cell.font = Font(bold=True, color="FFFFFF")

                    cell.fill = header_fill

                    cell.alignment = Alignment(
                        horizontal="center", vertical="center", wrap_text=True
                    )

                # Format attendance cells
                green_fill = PatternFill("solid", fgColor="C6EFCE")

                red_fill = PatternFill("solid", fgColor="FFC7CE")

                yellow_fill = PatternFill("solid", fgColor="FFEB9C")

                grey_fill = PatternFill("solid", fgColor="D9E1F2")

                thin_border = Border(
                    left=Side(style="thin", color="B4C6E7"),
                    right=Side(style="thin", color="B4C6E7"),
                    top=Side(style="thin", color="B4C6E7"),
                    bottom=Side(style="thin", color="B4C6E7"),
                )

                for row in worksheet.iter_rows(min_row=5, max_row=worksheet.max_row):

                    for cell in row:

                        cell.alignment = Alignment(
                            horizontal="center", vertical="center"
                        )

                        cell.border = thin_border

                        value = str(cell.value)

                        if value == "P":
                            cell.fill = green_fill

                        elif value == "A":
                            cell.fill = red_fill

                        elif value.startswith("H -"):
                            cell.fill = yellow_fill

                        elif value == "SUNDAY":
                            cell.fill = grey_fill

                # Column widths
                worksheet.column_dimensions["A"].width = 14
                worksheet.column_dimensions["B"].width = 22

                for col in range(3, last_col + 1):

                    worksheet.column_dimensions[
                        worksheet.cell(row=4, column=col).column_letter
                    ].width = 15

                worksheet.freeze_panes = "C5"

                worksheet.auto_filter.ref = (
                    f"A4:{worksheet.cell(row=4, column=last_col).column_letter}"
                    f"{worksheet.max_row}"
                )

                worksheet.row_dimensions[1].height = 30
                worksheet.row_dimensions[4].height = 35

            st.download_button(
                label="Download Monthly Attendance Excel",
                data=output.getvalue(),
                file_name=(
                    f"Attendance_{calendar.month_name[selected_month]}_"
                    f"{selected_year}.xlsx"
                ),
                mime=(
                    "application/vnd.openxmlformats-officedocument."
                    "spreadsheetml.sheet"
                ),
            )

        else:

            st.info("No registered students found.")

    except Exception as error:

        st.error(f"Unable to generate monthly report: {error}")


if page == "Dashboard":

    st.title("Smart Attendance Dashboard")

    st.write("Welcome to the Attendance Management System")

    if database_connected:

        try:

            # -------------------------
            # 1. BASIC STUDENT DETAILS
            # -------------------------

            students = get_students()
            total_students = len(students)
            today = datetime.date.today()

            # -------------------------
            # 2. TODAY'S ATTENDANCE
            # -------------------------

            today_records = get_today_attendance()

            present_count = sum(
                1 for record in today_records if record["status"].lower() == "present"
            )

            holiday_name = get_holiday_name(today)

            is_sunday = today.weekday() == 6

            is_non_working_day = is_sunday or holiday_name is not None

            if is_non_working_day:

                absent_count = 0
                attendance_percentage = 0

            else:

                absent_count = max(total_students - present_count, 0)

                attendance_percentage = (
                    round((present_count / total_students) * 100, 2)
                    if total_students > 0
                    else 0
                )

            # -------------------------
            # 3. DASHBOARD KPI CARDS
            # -------------------------

            col1, col2, col3, col4 = st.columns(4)

            col1.metric("Total Students", total_students)

            col2.metric("Present Today", present_count)

            col3.metric("Absent Today", "N/A" if is_non_working_day else absent_count)

            col4.metric(
                "Attendance %",
                "N/A" if is_non_working_day else f"{attendance_percentage}%",
            )

            # Non-working day message
            if is_sunday:

                st.info("Today is Sunday. Attendance is not counted.")

            elif holiday_name:

                st.info(f"Today is a holiday: {holiday_name}")

            # -------------------------
            # 4. PRESENT VS ABSENT CHART
            # -------------------------

            st.divider()

            st.subheader("Today's Attendance Overview")

            if not is_non_working_day:

                daily_data = pd.DataFrame(
                    {
                        "Status": ["Present", "Absent"],
                        "Students": [present_count, absent_count],
                    }
                )

                daily_data = daily_data.set_index("Status")

                st.bar_chart(daily_data)

            else:

                st.info(
                    "Today's attendance chart is unavailable "
                    "because today is a non-working day."
                )

            # -------------------------
            # 5. LAST 7 DAYS CHART
            # -------------------------

            st.divider()

            st.subheader("Last 7 Days Attendance Trend")

            weekly_records = get_last_7_days_attendance()

            weekly_map = {
                record["attendance_date"]: record["present_count"]
                for record in weekly_records
            }

            last_7_dates = pd.date_range(end=today, periods=7).date

            weekly_df = pd.DataFrame(
                {
                    "Date": last_7_dates,
                    "Present Students": [
                        weekly_map.get(day, 0) for day in last_7_dates
                    ],
                }
            )

            weekly_df = weekly_df.set_index("Date")

            st.line_chart(weekly_df)

            # -------------------------
            # 6. TODAY'S ATTENDANCE DETAILS
            # -------------------------

            st.divider()

            st.subheader("Today's Attendance Details")

            if today_records:

                today_df = pd.DataFrame(today_records)

                st.dataframe(today_df, width='stretch', hide_index=True)

            else:

                st.info("No attendance records found for today.")

        except Exception as error:

            st.error(f"Dashboard Error: {error}")

    else:

        st.error("Please check your MySQL connection.")
        

