import cv2
from database.connect import get_connection
from modules.attendance import mark_attendance,get_today_attendance,get_attendance_records

def recognize_faces(threshold=60):

    # --------------------------------
    # 1. Load trained LBPH model
    # --------------------------------

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trainer/face_model.yml")

    # --------------------------------
    # 2. Load Haar Cascade
    # --------------------------------

    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)

    if face_cascade.empty():
        raise RuntimeError("Unable to load Haar Cascade!")

    # --------------------------------
    # 3. Load students from MySQL
    # --------------------------------

    connection = get_connection()

    if connection is None:
        raise ConnectionError("MySQL connection failed!")

    cursor = connection.cursor(dictionary=True)

    try:

        cursor.execute("SELECT student_id, full_name FROM students")
        students = cursor.fetchall()

    finally:

        cursor.close()
        connection.close()

    # Create student ID and name mapping
    student_dict = {student["student_id"]: student["full_name"] for student in students}

    # --------------------------------
    # 4. Open webcam
    # --------------------------------

    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Unable to access webcam!")

    print("Face recognition started!")
    
    attendance_results = {}

    try:

        while True:

            ret, frame = camera.read()

            if not ret:
                print("Unable to read webcam frame!")
                break

            # Convert frame to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces
            faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5, minSize=(80, 80))

            # --------------------------------
            # 5. Recognize detected faces
            # --------------------------------

            for x, y, w, h in faces:

                # Crop face
                face = gray[y : y + h, x : x + w]

                # Resize face
                face = cv2.resize(face, (200, 200))

                # Predict student ID
                predicted_id, confidence = recognizer.predict(face)
                
                print(
                    f"Predicted ID: {predicted_id}, "
                    f"Confidence: {confidence:.2f}, "
                    f"Name: {student_dict.get(predicted_id, 'Unknown')}"
                )

                # Check confidence and student ID
                # if confidence < threshold and predicted_id in student_dict:

                #     name = student_dict[predicted_id]
                #     color = (0, 255, 0)
                #     label = f"{name} | ID: {predicted_id}"

                # else:

                #     name = "Unknown"
                #     color = (0, 0, 255)
                #     label = "Unknown"
                
                
                if (
                    confidence < threshold
                    and predicted_id in student_dict
                ):

                    name = student_dict[predicted_id]
                    color = (0, 255, 0)

                    # Check whether this student has already
                    # been processed during this camera session

                    if predicted_id not in attendance_results:

                        try:

                            result = mark_attendance(predicted_id)
                            attendance_results[predicted_id] = result

                        except Exception as error:
                            
                            print("Attendance error:", error)
                            attendance_results[predicted_id] = "error"


                    # Get attendance result
                    attendance_status = attendance_results[predicted_id]

                    if attendance_status == "marked":

                        label = f"{name} - Attendance Marked"

                    elif attendance_status == "already_marked":

                        label = f"{name} - Already Present"

                    else:

                        label = f"{name} - Attendance Error"
                        color = (0, 0, 255)


                else:

                    name = "Unknown"
                    color = (0, 0, 255)
                    label = "Unknown"


                # Draw rectangle
                cv2.rectangle(frame, (x, y), (x + w, y + h), color, 2)

                # Display name
                cv2.putText(
                    frame, label, (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.7, color, 2
                )

                # Display distance
                cv2.putText(frame, f"Distance: {confidence:.2f}", (x, y + h + 25), cv2.FONT_HERSHEY_SIMPLEX, 0.6, color,2,)

            # Display webcam window
            cv2.imshow("Smart Attendance - Face Recognition", frame)

            # Press Q to exit
            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()
        print("Face recognition stopped!")
