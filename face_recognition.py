import cv2
import numpy as np
import sqlite3
from datetime import datetime
import os
import sys

# Create attendance folder if missing
os.makedirs("attendance", exist_ok=True)

# Load face detection model
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# Check if trained model exists
model_path = "trained_model.yml"
if not os.path.exists(model_path):
    print("❌ ERROR: 'trained_model.yml' not found.")
    print("➡️  Please run 'train.py' first to generate the trained model.")
    sys.exit()

# Load recognizer and trained model
recognizer = cv2.face.LBPHFaceRecognizer_create()
recognizer.read(model_path)

# Connect to database
conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

def mark_attendance(user_id):
    now = datetime.now()
    date = now.strftime("%Y-%m-%d")
    time = now.strftime("%H:%M:%S")

    cursor.execute("SELECT name, user_type FROM users WHERE user_id = ?", (user_id,))
    row = cursor.fetchone()
    if row:
        name, user_type = row
        cursor.execute("SELECT * FROM attendance WHERE user_id=? AND date=?", (user_id, date))
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO attendance (user_id, name, user_type, date, time) VALUES (?, ?, ?, ?, ?)", 
                           (user_id, name, user_type, date, time))
            conn.commit()
            print(f"✅ Marked attendance: {name} ({user_type}) at {time}")

# Start webcam
cap = cv2.VideoCapture(0)

while True:
    ret, frame = cap.read()
    if not ret:
        print("❌ Failed to access the camera.")
        break

    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    faces = face_cascade.detectMultiScale(gray, scaleFactor=1.3, minNeighbors=5)

    for (x, y, w, h) in faces:
        face_img = gray[y:y + h, x:x + w]
        user_id, confidence = recognizer.predict(face_img)

        if confidence < 50:
            mark_attendance(user_id)
            cv2.putText(frame, f"ID: {user_id}", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 255, 0), 2)
        else:
            cv2.putText(frame, "Unknown", (x, y - 10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)

        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

    cv2.imshow("Face Recognition Attendance", frame)
    if cv2.waitKey(1) == 27:  # ESC key to exit
        break

cap.release()
cv2.destroyAllWindows()
conn.close()
