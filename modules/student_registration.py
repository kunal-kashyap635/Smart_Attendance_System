# print("Student Registration")
from database.connect import get_connection

# 1. Register a new student
def add_student(full_name, email):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Database connection failed")

    cursor = connection.cursor()

    try:

        query = "INSERT INTO students (full_name, email)VALUES (%s, %s)"
        cursor.execute(query, (full_name, email))
        connection.commit()

        # Get automatically generated student ID
        student_id = cursor.lastrowid

        return student_id

    finally:

        cursor.close()
        connection.close()

        
# 2. Get all students
def get_students():

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Database connection failed")

    cursor = connection.cursor(dictionary=True)

    try:

        query = "SELECT student_id, full_name, email, created_at FROM students ORDER BY student_id"
        cursor.execute(query)
        students = cursor.fetchall()
        return students

    finally:

        cursor.close()
        connection.close()
        

# 3. Get a particular student

def get_student_by_id(student_id):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Database connection failed")

    cursor = connection.cursor(dictionary=True)

    try:

        query = "SELECT * FROM students WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        student = cursor.fetchone()
        return student

    finally:

        cursor.close()
        connection.close()
        

# 4. Update student information

def update_student(student_id, full_name, email):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Database connection failed")

    cursor = connection.cursor()

    try:

        query = "UPDATE students SET full_name = %s, email = %s WHERE student_id = %s"
        values = (full_name, email, student_id)
        cursor.execute(query, values)
        connection.commit()
        return cursor.rowcount > 0

    finally:

        cursor.close()
        connection.close()
        
# 5. Delete student
def delete_student(student_id):

    connection = get_connection()

    if connection is None:
        raise ConnectionError("Database connection failed")

    cursor = connection.cursor()

    try:

        query = "DELETE FROM students WHERE student_id = %s"
        cursor.execute(query, (student_id,))
        connection.commit()
        return cursor.rowcount > 0

    finally:

        cursor.close()
        connection.close()