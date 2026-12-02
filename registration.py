import cv2
import os
import sqlite3
import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk

# Ensure folders exist
os.makedirs("student_images", exist_ok=True)

# Load face detection model
face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + "haarcascade_frontalface_default.xml")

# GUI setup
root = tk.Tk()
root.title("User Registration")

# 🔧 Get full screen size
screen_width = root.winfo_screenwidth()
screen_height = root.winfo_screenheight()
root.geometry(f"{screen_width}x{screen_height}")
root.resizable(False, False)

# ===== Background Image (bg5.jpeg) =====
try:
    bg_image = Image.open("img/bg11.jpg")
    bg_image = bg_image.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
    bg_photo = ImageTk.PhotoImage(bg_image)
    bg_label = tk.Label(root, image=bg_photo)
    bg_label.place(x=0, y=0, relwidth=1, relheight=1)
except Exception as e:
    messagebox.showerror("Error", f"Could not load background image:\n{e}")

# ===== Form Variables =====
id_var = tk.StringVar()
name_var = tk.StringVar()
type_var = tk.StringVar()

# ===== DB Setup =====
def initialize_database():
    with sqlite3.connect("attendance.db", timeout=10) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                name TEXT NOT NULL,
                user_type TEXT NOT NULL
            )
        ''')

# ===== Registration + Face Capture =====
def register_user():
    user_id = id_var.get()
    name = name_var.get()
    user_type = type_var.get()

    if not (user_id and name and user_type):
        messagebox.showerror("Error", "All fields are required!")
        return

    try:
        with sqlite3.connect("attendance.db", timeout=10) as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR IGNORE INTO users (user_id, name, user_type) VALUES (?, ?, ?)",
                           (user_id, name, user_type))
            conn.commit()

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
                face_img = gray[y:y + h, x:x + w]
                img_path = f"student_images/user.{user_id}.{count}.jpg"
                cv2.imwrite(img_path, face_img)
                cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)

            cv2.imshow("Capturing Faces", frame)
            if cv2.waitKey(1) == 27 or count >= 20:
                break

        cap.release()
        cv2.destroyAllWindows()
        messagebox.showinfo("Success", f"{count} face samples saved for {name}.")

    except sqlite3.OperationalError as e:
        messagebox.showerror("Database Error", f"Could not access the database:\n{str(e)}")
    except Exception as ex:
        messagebox.showerror("Error", str(ex))

# ===== UI Frame on Top (Center Form) =====
form_frame = tk.Frame(root, bg="#e0ff13", padx=90, pady=80)
form_frame.place(relx=0.5, rely=0.5, anchor="center")

tk.Label(form_frame, text="User ID", bg="#8b13d0").pack(pady=5)
tk.Entry(form_frame, textvariable=id_var).pack()

tk.Label(form_frame, text="Full Name", bg="#8b13d0").pack(pady=5)
tk.Entry(form_frame, textvariable=name_var).pack()

tk.Label(form_frame, text="User Type", bg="#8b13d0").pack(pady=5)
ttk.Combobox(form_frame, textvariable=type_var, values=["Student", "Teacher"]).pack()

tk.Button(form_frame, text="Register & Capture Faces", command=register_user,
          bg="#007acc", fg="white").pack(pady=20)

# ===== Initialize DB =====
initialize_database()

root.mainloop()
