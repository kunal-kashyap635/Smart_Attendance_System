import calendar
from datetime import date
import pandas as pd
from database.connect import get_connection

def get_monthly_attendance_matrix(year, month):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor(dictionary=True)

    try:

        # Get all registered students
        cursor.execute("SELECT student_id, full_name, created_at FROM students ORDER BY student_id")
        students = cursor.fetchall()

        # Get attendance records for the selected month
        cursor.execute("SELECT student_id, attendance_date, status FROM attendance WHERE YEAR(attendance_date) = %s AND MONTH(attendance_date) = %s",(year, month),)

        attendance_records = cursor.fetchall()

        # Get holidays for the selected month
        cursor.execute("""SELECT holiday_date, holiday_name FROM holidays WHERE YEAR(holiday_date) = %s AND MONTH(holiday_date) = %s""",(year, month),)

        holiday_records = cursor.fetchall()

    finally:
        cursor.close()
        connection.close()

    # Map attendance by student and date
    attendance_map = {}

    for record in attendance_records:

        attendance_date = record["attendance_date"]

        if hasattr(attendance_date, "date"):
            attendance_date = attendance_date.date()

        attendance_map[(record["student_id"], attendance_date)] = record["status"]

    # Map holidays by date
    holiday_map = {}

    for holiday in holiday_records:

        holiday_date = holiday["holiday_date"]

        if hasattr(holiday_date, "date"):
            holiday_date = holiday_date.date()

        holiday_map[holiday_date] = holiday["holiday_name"]

    # Get number of days in selected month
    total_days = calendar.monthrange(year, month)[1]

    report_rows = []

    for student in students:

        student_id = student["student_id"]
        full_name = student["full_name"]
        registered_at = student["created_at"]

        if hasattr(registered_at, "date"):
            registration_date = registered_at.date()
        else:
            registration_date = registered_at

        row = {"Student ID": student_id, "Student Name": full_name}
        present_count = 0
        absent_count = 0

        for day in range(1, total_days + 1):

            current_date = date(year, month, day)
            column_name = current_date.strftime("%d-%b")

            # Student was not registered yet
            if current_date < registration_date:

                row[column_name] = "-"

            # Sunday
            elif current_date.weekday() == 6:

                row[column_name] = "SUNDAY"

            # Holiday
            elif current_date in holiday_map:

                holiday_name = holiday_map[current_date]

                row[column_name] = f"H - {holiday_name}"

            # Normal working day
            else:

                status = attendance_map.get((student_id, current_date))

                if status and status.lower() == "present":

                    row[column_name] = "P"
                    present_count += 1

                else:

                    row[column_name] = "A"
                    absent_count += 1

        row["Present Count"] = present_count
        row["Absent Count"] = absent_count

        row["Attendance %"] = (
            round((present_count / (present_count + absent_count)) * 100, 2)
            if present_count + absent_count > 0
            else 0
        )

        report_rows.append(row)

    return pd.DataFrame(report_rows)
