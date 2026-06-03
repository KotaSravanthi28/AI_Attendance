# AI Attendance System Using Face Recognition

## Project Overview

The AI Attendance System is a web-based application that automates
student attendance management using Face Recognition Technology. The
system captures student face images, trains a face recognition model,
identifies students in real-time through a webcam, and records
attendance automatically.

## Features

-   Admin Login Authentication
-   Add New Students
-   Capture Student Face Images
-   Train Face Recognition Model
-   Real-Time Face Recognition
-   Automatic Attendance Marking
-   View Attendance Records
-   Attendance Stored in CSV Format
-   User-Friendly Flask Web Interface

## Technologies Used

### Frontend

-   HTML5
-   CSS3
-   JavaScript

### Backend

-   Python
-   Flask

### Libraries

-   OpenCV
-   NumPy
-   Pillow (PIL)
-   CSV
-   Datetime

### Storage

-   CSV Files

## Project Structure

``` text
AI_Attendance_Web/
├── app.py
├── students.csv
├── .gitignore(the files that are ignored are mentioned here)
├── README.md(its about how the project works, we can delete it if not need)
├── dataset/
├── trainer/
├── Attendance/
├── templates/
├── static/
└── haarcascade_frontalface_default.xml
```

## Workflow

1.  Admin logs into the system.
2.  Add student details (ID, Name, Branch, Section).
3.  Capture face images through webcam.
4.  Train the LBPH Face Recognition model.
5.  Recognize faces in real time.
6.  Automatically mark attendance.
7.  View attendance records.

## Dataset

The original dataset contains real student face images and is not included in this repository for privacy reasons.

To use this project:
1. Add students through the web application.
2. Capture face images using the webcam.
3. Train the model.
4. Start attendance recognition.

## Note

The `trainer.yml` file is not included in this repository.

To generate it:

1. Add student details.
2. Capture face images.
3. Click "Train Model".

The application will automatically create `trainer/trainer.yml`.

## Privacy Notice

This repository does not include the following files and folders:

- `dataset/` – Contains student face images used for training.
- `students.csv` – Contains student information such as ID, name, branch, and section.
- `Attendance/` – Contains generated attendance records.
- `trainer/trainer.yml` – Contains the trained face recognition model generated from the dataset.
- `.venv/` and `__pycache__/` – Environment and cache files automatically created by Python.

These files are excluded from the repository to protect privacy and reduce repository size.

To use this project:

1. Add students through the application.
2. Capture student face images.
3. Train the face recognition model.
4. Start attendance recognition.

The application will automatically generate the required dataset, trained model, and attendance records.

## Admin Credentials

``` text
Username: admin
Password: admin123
```

## Installation

``` bash
pip install flask opencv-contrib-python numpy pillow
python app.py
```

Open:

``` text
http://127.0.0.1:5000
```

## Future Enhancements

-   MySQL Database Integration
-   Attendance Analytics Dashboard
-   Email Notifications
-   Multi-Admin Support
-   Mobile Application Support
-   Cloud Deployment

## Author

**Kota Sravanthi**

## License

This project is intended for educational and academic purposes.
