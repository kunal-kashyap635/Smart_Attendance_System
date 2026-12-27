import cv2
import os
import time

def capture_faces(student_id, student_name, samples=50):

    # Create student-specific folder : It only works locally not in streamlit.
    
    # folder = os.path.join("../datasets", str(student_id) + " " + student_name)
    # os.makedirs(folder, exist_ok=True)
    
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__))) # it works in streamlit as it is our root directory.
    folder = os.path.join(BASE_DIR, "datasets", str(student_id) + " " + student_name)
    os.makedirs(folder, exist_ok=True)
    # print("Folder location:", folder)

    # Load Haar Cascade
    cascade_path = cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
    face_cascade = cv2.CascadeClassifier(cascade_path)
    if face_cascade.empty():
        raise RuntimeError("Unable to load Haar Cascade!")

    # Find existing images to avoid overwriting
    existing_files = [
        name
        for name in os.listdir(folder)
        if name.lower().endswith((".jpg", ".jpeg", ".png"))
    ]

    count = len(existing_files)

    # Open webcam
    camera = cv2.VideoCapture(0)

    if not camera.isOpened():
        raise RuntimeError("Unable to access webcam!")

    # Set webcam resolution
    camera.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
    camera.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)

    last_capture_time = 0
    capture_interval = 0.5

    print(f"Starting face capture for {student_name}")

    try:

        while count < samples:

            ret, frame = camera.read()

            if not ret:
                raise RuntimeError("Unable to read webcam frame!")

            # Convert frame to grayscale
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

            # Detect faces
            faces = face_cascade.detectMultiScale(
                gray, scaleFactor=1.3, minNeighbors=5, minSize=(80, 80)
            )

            if len(faces) == 1:

                x, y, w, h = faces[0]

                # Draw rectangle around face
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

                current_time = time.monotonic()

                if current_time - last_capture_time >= capture_interval:

                    # Crop detected face
                    face = gray[y : y + h, x : x + w]

                    # Resize face
                    face = cv2.resize(face, (200, 200))

                    count += 1

                    image_name = f"sample_{count:03d}.jpg"

                    image_path = os.path.join(folder, image_name)

                    cv2.imwrite(image_path, face)

                    last_capture_time = current_time

            # Display status
            if len(faces) == 0:
                status = "No face detected"

            elif len(faces) > 1:
                status = "Only one person should be visible"

            else:
                status = "Face detected - stay in frame"

            cv2.putText(
                frame,
                f"Student: {student_name}",
                (20, 30),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame,
                f"Images: {count}/{samples}",
                (20, 60),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.7,
                (0, 255, 0),
                2,
            )

            cv2.putText(
                frame, status, (20, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2
            )

            cv2.putText(
                frame,
                "Press Q to stop",
                (20, 120),
                cv2.FONT_HERSHEY_SIMPLEX,
                0.6,
                (255, 255, 255),
                2,
            )

            cv2.imshow("Student Face Registration", frame)

            if cv2.waitKey(1) & 0xFF == ord("q"):
                break

    finally:

        camera.release()
        cv2.destroyAllWindows()

    print(f"Captured images: {count - len(existing_files)}")

    return count - len(existing_files)


# cap = capture_faces(1, "kunal kashyap")
# print(cap)