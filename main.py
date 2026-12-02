import cv2
import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from PIL import Image, ImageTk
from datetime import datetime
import numpy as np
import sys
import csv

# Create required folders
os.makedirs("student_images", exist_ok=True)
os.makedirs("attendance", exist_ok=True)

# Load Haar Cascade
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# ---------- GUI SETUP ----------
root = tk.Tk()
root.title("Admin Login - Attendance System")
root.geometry("400x500")

username_var = tk.StringVar()
password_var = tk.StringVar()

# ---------- DATABASE ----------
def init_db():
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS admin (username TEXT, password TEXT)")
    cursor.execute("SELECT * FROM admin WHERE username='admin'")
    if not cursor.fetchone():
        cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", "admin"))
        conn.commit()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                        name TEXT NOT NULL,
                        user_type TEXT NOT NULL)''')
    cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
                        user_id INTEGER,
                        name TEXT,
                        user_type TEXT,
                        date TEXT,
                        time TEXT)''')
    conn.commit()
    conn.close()

# ---------- REGISTRATION ----------
def open_registration():
    reg = tk.Toplevel(root)
    reg.title("Register User")
    reg.geometry("400x350")

    name_var = tk.StringVar()
    type_var = tk.StringVar()

    tk.Label(reg, text="Full Name").pack()
    tk.Entry(reg, textvariable=name_var).pack()

    tk.Label(reg, text="User Type").pack()
    ttk.Combobox(reg, textvariable=type_var, values=["Student", "Teacher"]).pack()

    def capture_faces():
        name = name_var.get()
        user_type = type_var.get()

        if not (name and user_type):
            messagebox.showerror("Error", "All fields are required!", parent=reg)
            return

        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        cursor.execute("INSERT INTO users (name, user_type) VALUES (?, ?)", (name, user_type))
        user_id = cursor.lastrowid
        conn.commit()
        conn.close()

        cap = cv2.VideoCapture(0)
        count = 0
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            faces = face_cascade.detectMultiScale(gray, 1.3, 5)
            for (x, y, w, h) in faces:
                count += 1
                face_img = gray[y:y+h, x:x+w]
                path = f"student_images/user.{user_id}.{count}.jpg"
                cv2.imwrite(path, face_img)
                cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
            cv2.imshow("Capturing Faces", frame)
            if cv2.waitKey(1) == 27 or count >= 20:
                break
        cap.release()
        cv2.destroyAllWindows()
        messagebox.showinfo("Done", f"{count} face samples saved for {name}", parent=reg)

    tk.Button(reg, text="Register & Capture Faces", command=capture_faces).pack(pady=20)

# ---------- TRAINING ----------
def train_model():
    recognizer = cv2.face.LBPHFaceRecognizer_create()
    faces, ids = [], []

    for image_file in os.listdir("student_images"):
        path = os.path.join("student_images", image_file)
        img = Image.open(path).convert('L')
        img_np = np.array(img, 'uint8')
        user_id = int(image_file.split('.')[1])
        faces_detected = face_cascade.detectMultiScale(img_np)
        for (x, y, w, h) in faces_detected:
            faces.append(img_np[y:y+h, x:x+w])
            ids.append(user_id)

    if faces:
        recognizer.train(faces, np.array(ids))
        recognizer.save("trained_model.yml")
        messagebox.showinfo("Training", "✅ Training completed.")
    else:
        messagebox.showerror("Error", "No face data found for training.")

# ---------- FACE RECOGNITION ----------
def recognize_face():
    if not os.path.exists("trained_model.yml"):
        messagebox.showerror("Error", "Model not trained. Please train first.")
        return

    recognizer = cv2.face.LBPHFaceRecognizer_create()
    recognizer.read("trained_model.yml")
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
            if not cursor.fetchone():
                cursor.execute("INSERT INTO attendance VALUES (?, ?, ?, ?, ?)", (user_id, name, user_type, date, time))
                conn.commit()

    cap = cv2.VideoCapture(0)
    while True:
        ret, frame = cap.read()
        if not ret:
            break
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
        faces = face_cascade.detectMultiScale(gray, 1.3, 5)
        for (x, y, w, h) in faces:
            face_img = gray[y:y+h, x:x+w]
            user_id, confidence = recognizer.predict(face_img)
            if confidence < 50:
                mark_attendance(user_id)
                cv2.putText(frame, f"ID: {user_id}", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,255,0), 2)
            else:
                cv2.putText(frame, "Unknown", (x, y-10), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0,0,255), 2)
            cv2.rectangle(frame, (x,y), (x+w,y+h), (0,255,0), 2)
        cv2.imshow("Face Recognition", frame)
        if cv2.waitKey(1) == 27:
            break
    cap.release()
    cv2.destroyAllWindows()
    conn.close()

# ---------- VIEW ATTENDANCE ----------
def view_attendance():
    win = tk.Toplevel(root)
    win.title("Attendance Records")
    win.geometry("600x400")

    tree = ttk.Treeview(win, columns=("ID", "Name", "User Type", "Date", "Time"), show='headings')
    for col in tree["columns"]:
        tree.heading(col, text=col)
    tree.pack(fill='both', expand=True)

    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM attendance")
    for row in cursor.fetchall():
        tree.insert("", "end", values=row)
    conn.close()

    def export_csv():
        file = filedialog.asksaveasfilename(defaultextension=".csv")
        if file:
            with open(file, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(["ID", "Name", "User Type", "Date", "Time"])
                for row in tree.get_children():
                    writer.writerow(tree.item(row)['values'])
            messagebox.showinfo("Exported", "Attendance exported successfully.")

    tk.Button(win, text="Export to CSV", command=export_csv).pack(pady=10)

# ---------- LOGIN ----------
def attempt_login():
    user = username_var.get()
    pw = password_var.get()
    conn = sqlite3.connect("attendance.db")
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", (user, pw))
    if cursor.fetchone():
        open_dashboard()
    else:
        messagebox.showerror("Login Failed", "Incorrect Username or Password")
    conn.close()
    

def open_dashboard():
    dash = tk.Toplevel(root)
    dash.title("Dashboard")
    dash.geometry("300x400")
    tk.Button(dash, text="Student/Teacher Registration", width=30, command=open_registration).pack(pady=10)
    tk.Button(dash, text="Train Model", width=30, command=train_model).pack(pady=10)
    tk.Button(dash, text="Face Scan & Mark Attendance", width=30, command=recognize_face).pack(pady=10)
    tk.Button(dash, text="View Attendance", width=30, command=view_attendance).pack(pady=10)

# ---------- UI LOGIN FORM ----------
tk.Label(root, text="Admin Login", font=("Arial", 18, "bold")).pack(pady=20)
tk.Label(root, text="Username").pack()
tk.Entry(root, textvariable=username_var).pack()
tk.Label(root, text="Password").pack()
tk.Entry(root, textvariable=password_var, show="*").pack()
tk.Button(root, text="Login", command=attempt_login).pack(pady=20)


# ---------- Start ----------
init_db()
root.mainloop()
