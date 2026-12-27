# Smart Attendance Management System

An automated **Face Recognition-Based Smart Attendance Management System** built using Python, OpenCV, Streamlit, and MySQL. The system captures and recognizes student faces through a webcam and automatically records their attendance in a MySQL database.

It also provides an interactive dashboard, attendance reports, monthly attendance sheets, and student management features.

## Features

### 1. Student Management
- Register new students.
- View all registered students.
- Update student information.
- Delete student records (subject to database constraints).

### 2. Face Enrollment
- Capture student face images using a webcam.
- Detect faces using Haar Cascade Classifier.
- Capture multiple face samples for training.
- Store captured images in student-specific folders.

### 3. Face Model Training
- Train the face recognition model using LBPH (Local Binary Patterns Histograms).
- Assign student IDs as recognition labels.
- Save the trained model for future recognition.

### 4. Live Face Recognition
- Recognize registered students using a webcam.
- Display student names and recognition results.
- Identify unknown faces.
- Use a configurable recognition threshold.

### 5. Automatic Attendance Management
- Automatically mark attendance when a registered student is recognized.
- Store attendance date and time in MySQL.
- Prevent duplicate attendance entries on the same day.
- Display attendance status during face recognition.

### 6. Attendance Records
- View today's attendance records.
- View complete attendance history.
- Export attendance records to CSV.

### 7. Monthly Attendance Reports
- Generate month-wise attendance sheets.
- Display all calendar dates of the selected month.
- Show Present (P), Absent (A), Sunday, and Holiday information.
- Display holiday names.
- Calculate individual student present and absent counts.
- Calculate attendance percentages.
- Export formatted monthly attendance reports to Excel.
- Display `-` for dates before system activation, before student registration, and future dates.

### 8. Attendance Dashboard
- Total registered students.
- Present students today.
- Absent students today.
- Daily attendance percentage.
- Present vs Absent chart.
- Last seven days attendance trend.
- Today's attendance details.

### 9. Holiday Management
- Store holidays in MySQL.
- Associate holiday dates with holiday names.
- Exclude Sundays and registered holidays from absence calculations.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core programming language |
| OpenCV | Face detection and recognition |
| Haar Cascade | Face detection |
| LBPH | Face recognition algorithm |
| Streamlit | Web application and dashboard |
| MySQL | Database management |
| Pandas | Data processing and reporting |
| MySQL Connector | Python-MySQL connectivity |
| Python-dotenv | Environment configuration |
| OpenPyXL | Excel report generation |

## Project Structure

```text
Smart_Attendance_System/
│
├── app.py
│
├── database/
│   ├── connection.py
│
├── modules/
│   ├── student_registration.py
│   ├── face_capture.py
│   ├── face_training.py
│   ├── face_recognition.py
│   ├── attendance.py
│   └── monthly_report.py
│
├── dataset/
│   └── student face images/
│
├── trainer/
│   └── face_model.yml
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### Prerequisites

Install the following before running the project:

- Python 3.11
- MySQL Community Server
- MySQL Workbench (recommended)
- Visual Studio Code (recommended)
- Webcam

### Step 1: Clone the Repository

```bash
git clone [YOUR_GITHUB_REPOSITORY_URL](https://github.com/kunal-kashyap635/Smart_Attendance_System)
```

Navigate to the project directory:

```bash
cd Smart_Attendance_System
```

### Step 2: Create a Virtual Environment

```bash
py -3.11 -m venv .venv
```

Activate the environment on Windows:

```powershell
.venv\Scripts\activate
```

### Step 3: Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4: Configure MySQL Database

Open MySQL Workbench and execute:

```sql
CREATE DATABASE smart_attendance;
```

The project uses the following main database tables:

- `students` – stores student information.
- `attendance` – stores daily attendance records.
- `holidays` – stores holiday dates and descriptions.

The project schema can be initialized using the database schema module.

### Step 5: Configure Environment Variables

Create a `.env` file in the project root directory:

```env
DB_HOST=localhost
DB_USER=root
DB_PASSWORD=your_mysql_password
DB_NAME=smart_attendance
DB_PORT=3306
```

Replace `your_mysql_password` with your actual MySQL password.

**Important:** Never upload your `.env` file or database credentials to GitHub.

### Step 6: Run the Application

Start the Streamlit application:

```bash
streamlit run app.py
```

Open the local URL displayed in your terminal, usually:

```text
http://localhost:8501
```

## How to Use the System

1. **Register Student:** Add student details to the database.
2. **Face Enrollment:** Capture face samples using the webcam.
3. **Train Face Model:** Train the LBPH model using captured face images.
4. **Live Face Recognition:** Start webcam-based student recognition.
5. **Automatic Attendance:** Recognized students are automatically marked Present.
6. **Attendance Records:** View daily and historical attendance.
7. **Monthly Attendance Report:** Generate monthly reports and download Excel files.
8. **Dashboard:** Monitor attendance statistics and trends.

## Attendance Status

| Status | Description |
|---|---|
| P | Present |
| A | Absent |
| SUNDAY | Weekly Sunday |
| H - Holiday Name | Registered holiday |
| - | Before system activation, before registration, or future date |

Attendance is marked once per student per day using a database-level unique constraint on student ID and attendance date.

## Face Recognition Algorithm

This project uses **LBPH (Local Binary Patterns Histograms)** for face recognition.

The recognition workflow:

1. Capture a frame from the webcam.
2. Detect faces using Haar Cascade.
3. Convert the detected face into grayscale.
4. Resize the face image to a standard size.
5. Pass the face image to the trained LBPH model.
6. Compare the predicted student ID and recognition distance against the configured threshold.
7. Mark attendance if the student is recognized.

## Future Improvements

- Admin authentication and role-based access.
- Liveness detection to reduce photo-based spoofing.
- Better face recognition accuracy and stability.
- Student-wise attendance analytics.
- Holiday and working-day calendar management.
- PDF attendance report generation.
- Improved dashboard visualizations.
- Cloud deployment and remote database integration.

## Important Notes

- A working webcam is required for face enrollment and live recognition.
- Face recognition performance depends on lighting, camera quality, and image quality.
- LBPH recognition distance is not a probability or percentage of confidence.
- This educational prototype does not currently guarantee liveness detection or prevent all photo-based spoofing.
- Attendance percentage calculations depend on the configured working-day and holiday rules.

## Author

**Developed as a Python-based Smart Attendance Management System project.**

### License

This project is intended for educational and learning purposes. Add an appropriate open-source license if you plan to distribute it publicly.
