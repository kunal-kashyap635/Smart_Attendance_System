# LBPH stands for:

# Local Binary Patterns Histograms
# It is a face recognition algorithm available in OpenCV's contrib module.
# Don't worry about the complicated name. Let's understand it simply.
# Imagine you have a photograph of Rahul.

# The algorithm:
# 1. Divides the face image into small regions.
# 2. Analyzes local pixel patterns and texture.
# 3. Creates a histogram representing those patterns.
# 4. Combines information from different facial regions.
# 5. Uses these patterns to compare faces during recognition.


import cv2
import os
import numpy as np


def train_face_model():

    # Get project root directory
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

    # Define paths
    dataset_path = os.path.join(BASE_DIR, "datasets")
    trainer_path = os.path.join(BASE_DIR, "trainer")

    # print("Dataset path:", dataset_path)
    # print("Trainer path:", trainer_path)

    faces = []
    labels = []

    # Check dataset folder
    if not os.path.exists(dataset_path):
        raise FileNotFoundError("Dataset folder does not exist!")

    # Check OpenCV LBPH availability
    if not hasattr(cv2, "face"):
        raise ImportError("cv2.face is unavailable. Install opencv-contrib-python.")

    # Read student folders
    for student_folder in os.listdir(dataset_path):

        student_path = os.path.join(dataset_path, student_folder)

        if not os.path.isdir(student_path):
            continue

        # Extract student ID
        # Supports folders like 1 or 1 Kunal
        folder_id = student_folder.split(" ")[0]

        if not folder_id.isdigit():
            print("Skipping invalid folder:", student_folder)
            continue

        student_id = int(folder_id)

        # print("\nProcessing student:", student_folder)

        image_count = 0

        # Read student images
        for image_name in os.listdir(student_path):

            if not image_name.lower().endswith((".jpg", ".jpeg", ".png")):
                continue

            image_path = os.path.join(student_path, image_name)

            # Read grayscale image
            image = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)

            if image is None:
                print("Invalid image:", image_path)
                continue

            # Check dimensions
            if image.shape != (200, 200):
                print("Incorrect image size:", image_path, image.shape)
                continue

            faces.append(image)
            labels.append(student_id)

            image_count += 1

        print("Images collected:", image_count)

    # Check training data
    if len(faces) == 0:
        raise ValueError("No valid face images found in dataset!")

    # Convert lists into NumPy arrays
    faces = np.array(faces, dtype=np.uint8)
    labels = np.array(labels, dtype=np.int32)

    # Create LBPH recognizer
    recognizer = cv2.face.LBPHFaceRecognizer_create()

    # Train model
    # print("\nTraining started...")

    recognizer.train(faces, labels)

    # Create trainer directory
    os.makedirs(trainer_path, exist_ok=True)

    # Save model
    model_path = os.path.join(trainer_path, "face_model.yml")
    recognizer.save(model_path)

    # Training summary
    total_students = len(np.unique(labels))
    total_images = len(faces)

    print("\nModel trained successfully!")
    # print("Total students:", total_students)
    # print("Total images:", total_images)
    # print("Model saved at:", model_path)

    return total_students, total_images


# if __name__ == "__main__":
#     train_face_model()