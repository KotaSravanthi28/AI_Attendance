
from flask import Flask, render_template, request, redirect, flash, send_from_directory, session
import cv2
import os
import numpy as np
from PIL import Image
import csv
import datetime

app = Flask(__name__)
app.secret_key = 'attendance_secret'

# Ensure folders exist
for folder in ['dataset', 'trainer', 'Attendance']:
    if not os.path.exists(folder):
        os.makedirs(folder)


# -----------------------------
# ROUTES
# -----------------------------
@app.route('/')
def index():
    return render_template('index.html')


@app.route('/add_student', methods=['GET', 'POST'])
def add_student():
    if not session.get('admin'):
        return redirect('/login')

    if request.method == 'POST':
        student_id = request.form['student_id'].strip()
        name = request.form['name'].strip()
        branch = request.form['branch'].strip()
        section = request.form['section'].strip()

        # Validate that ID is a number
        if not student_id.isdigit():
            flash("❌ Student ID must be a number.", "error")
            return redirect('/add_student')

        student_id = int(student_id)
        name = name.replace(".", "_").replace(" ", "_")

        file_path = "students.csv"

        # Create CSV if not exists
        if not os.path.exists(file_path):
            with open(file_path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "Branch", "Section"])

        # Check if this ID already exists
        with open(file_path, 'r') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if int(row["ID"]) == student_id:
                    flash(f"⚠️ Student ID {student_id} already exists! Choose another.", "warning")
                    return redirect('/add_student')

        # Save new student
        with open(file_path, 'a', newline='') as f:
            writer = csv.writer(f)
            writer.writerow([student_id, name, branch, section])

        # Capture faces
        capture_faces(student_id, name)

        flash(f"✅ Student '{name}' added successfully with ID {student_id}", "success")
        return redirect('/')
    return render_template('add_student.html')



@app.route('/train', methods=['GET', 'POST'])
def train():
    if request.method == 'POST':
        train_model()
        flash("✅ Model trained successfully!", "success")
        return redirect('/')
    return render_template('train.html')


@app.route('/mark_attendance', methods=['GET', 'POST'])
def mark_attendance_route():
    if request.method == 'POST':
        recognize_faces()
        flash("✅ Recognition complete and attendance marked!", "success")
        return redirect('/')
    return render_template('mark_attendance.html')



@app.route('/view_attendance')
def view_attendance():
    files = [f for f in os.listdir('Attendance') if f.endswith('.csv')]
    return render_template('view_attendance.html', files=files)


@app.route('/attendance/<path:filename>')
def download_attendance(filename):
    return send_from_directory('Attendance', filename)

#login password 

@app.route('/login', methods=['GET', 'POST'])
def login():
    error = None

    # Predefined credentials
    ADMIN_USERNAME = "admin"
    ADMIN_PASSWORD = "admin123"

    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        if username == ADMIN_USERNAME and password == ADMIN_PASSWORD:
            session['admin'] = True
            return redirect('/add_student')
        else:
            error = "Invalid username or password"

    return render_template('login.html', error=error)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


# -----------------------------
# FUNCTIONS
# -----------------------------

def capture_faces(student_id, name):
    face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')
    cam = cv2.VideoCapture(0)

    count = 0
    while True:
        ret, img = cam.read()
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            count += 1
            face_img = cv2.resize(gray[y:y+h, x:x+w], (200, 200))
            cv2.imwrite(f"dataset/User.{student_id}.{count}.jpg", face_img)
            cv2.rectangle(img, (x, y), (x+w, y+h), (0, 255, 0), 2)
            cv2.putText(img, f"Capturing {count}", (x, y-10),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)

        cv2.imshow('Capturing Faces - Press ESC to Exit', img)
        if cv2.waitKey(100) & 0xFF == 27:  # ESC to exit
            break
        elif count >= 50:
            break

    cam.release()
    cv2.destroyAllWindows()


def train_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    path = 'dataset'

    def get_images_and_labels(path):
        image_paths = [os.path.join(path, f) for f in os.listdir(path)]
        face_samples = []
        ids = []

        for imagePath in image_paths:
            pil_img = Image.open(imagePath).convert('L')
            img_numpy = np.array(pil_img, 'uint8')
            id = int(os.path.split(imagePath)[-1].split(".")[1])
            faces = cv2.CascadeClassifier('haarcascade_frontalface_default.xml').detectMultiScale(img_numpy)
            for (x, y, w, h) in faces:
                face_samples.append(img_numpy[y:y+h, x:x+w])
                ids.append(id)
        return face_samples, ids

    faces, ids = get_images_and_labels(path)
    recognizer.train(faces, np.array(ids))
    recognizer.write('trainer/trainer.yml')


def recognize_faces():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read('trainer/trainer.yml')
    face_cascade = cv2.CascadeClassifier('haarcascade_frontalface_default.xml')

    # Load student data
    students = {}
    with open('students.csv', 'r') as f:
      reader = csv.DictReader(f)
      for row in reader:

        # Skip empty rows
        if not row['ID'] or row['ID'].strip() == '':
            continue

        students[int(row['ID'])] = {
            'Name': row['Name'],
            'Branch': row['Branch'],
            'Section': row['Section']
        }

    '''#Load student data
    students = {}
    with open('students.csv', 'r') as f:
        reader = csv.DictReader(f)
        for row in reader:
            students[int(row['ID'])] = {
                'Name': row['Name'],
                'Branch': row['Branch'],
                'Section': row['Section']
            } '''

    cam = cv2.VideoCapture(0)
    font = cv2.FONT_HERSHEY_SIMPLEX

    while True:
        ret, img = cam.read()
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.2, 5)
        for (x, y, w, h) in faces:
            id, confidence = recognizer.predict(gray[y:y+h, x:x+w])
            if confidence < 60:
                student = students.get(id, None)
                if student:
                    mark_attendance(id, student['Name'], student['Branch'])
                    name = student['Name']
                    color = (0, 255, 0)
                else:
                    name = "Unknown"
                    color = (0, 0, 255)
            else:
                name = "Unknown"
                color = (0, 0, 255)

            cv2.rectangle(img, (x, y), (x+w, y+h), color, 2)
            cv2.putText(img, f"{name}", (x+5, y-5), font, 1, color, 2)

        cv2.imshow('Recognizing - Press ESC to Exit', img)
        if cv2.waitKey(100) & 0xFF == 27:
            break

    cam.release()
    cv2.destroyAllWindows()


def mark_attendance(student_id, name, branch):
    now = datetime.datetime.now()
    date_str = now.strftime("%Y-%m-%d")
    file_path = f"Attendance/{date_str}.csv"

    # Create file with headers if not exists
    if not os.path.exists(file_path):
        with open(file_path, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["Student ID", "Name", "Branch", "Time"])

    # Check if already marked
    with open(file_path, 'r') as f:
        existing = [row[0] for row in csv.reader(f)]

    if str(student_id) not in existing:
        with open(file_path, 'a', newline='') as f:
            writer = csv.writer(f)
            time_str = now.strftime("%H:%M:%S")
            writer.writerow([student_id, name, branch, time_str])


if __name__ == '__main__':
    app.run(debug=True)
