import mysql.connector
from database.connect import get_connection

# --------------------------------
# 1. MARK STUDENT ATTENDANCE
# --------------------------------


def mark_attendance(student_id):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor()

    try:

        query = "INSERT INTO attendance (student_id, attendance_date, attendance_time, status) VALUES (%s, CURDATE(), CURTIME(), 'Present')"
        cursor.execute(query, (student_id,))
        connection.commit()
        return "marked"

    except mysql.connector.IntegrityError as error:

        connection.rollback()

        # Error 1062 means duplicate entry
        if error.errno == 1062:
            return "already_marked"
        raise

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# 2. GET ALL ATTENDANCE RECORDS
# --------------------------------


def get_attendance_records():

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT a.attendance_id, s.student_id, s.full_name, a.attendance_date, a.attendance_time, a.status FROM attendance a
            INNER JOIN students s
            ON a.student_id = s.student_id
            ORDER BY a.attendance_date, a.attendance_time DESC
        """

        cursor.execute(query)
        records = cursor.fetchall()
        return records

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# 3. GET TODAY'S ATTENDANCE
# --------------------------------


def get_today_attendance():

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor(dictionary=True)

    try:

        query = """
            SELECT a.attendance_id, s.student_id, s.full_name, a.attendance_date, a.attendance_time, a.status FROM attendance a
            INNER JOIN students s
            ON a.student_id = s.student_id
            WHERE a.attendance_date = CURDATE()
            ORDER BY a.attendance_time DESC
        """

        cursor.execute(query)
        records = cursor.fetchall()
        return records

    finally:

        cursor.close()
        connection.close()


# --------------------------------
# 4. GET Last 7 DAY'S ATTENDANCE
# --------------------------------

def get_last_7_days_attendance():

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor(dictionary=True)

    try:
        query = """
            SELECT attendance_date, COUNT(DISTINCT student_id) AS present_count
            FROM attendance
            WHERE attendance_date >= DATE_SUB(CURDATE(), INTERVAL 6 DAY)
              AND attendance_date <= CURDATE()
              AND status = 'Present'
            GROUP BY attendance_date
            ORDER BY attendance_date
        """

        cursor.execute(query)
        return cursor.fetchall()

    finally:
        cursor.close()
        connection.close()


# --------------------------------
# 5. GET Holiday list
# --------------------------------

def get_holiday_name(selected_date):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor()

    try:
        query = "SELECT holiday_name FROM holidays WHERE holiday_date = %s"
        cursor.execute(query, (selected_date,))
        result = cursor.fetchone()
        return result[0] if result else None

    finally:
        cursor.close()
        connection.close()