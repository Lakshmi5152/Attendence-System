import tkinter as tk
from tkinter import messagebox
import os
from PIL import Image, ImageTk
import sqlite3

class LoginApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Admin Login")

        # Get screen width and height
        screen_width = root.winfo_screenwidth()
        screen_height = root.winfo_screenheight()
        self.root.geometry(f"{screen_width}x{screen_height}")
        self.root.resizable(False, False)

        # Load background for login
        try:
            self.bg_image = Image.open("img/bg4.jpg")
            self.bg_image = self.bg_image.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(self.bg_image)
            self.bg_label = tk.Label(root, image=self.bg_photo)
            self.bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load login background:\n{e}")

        # Variables
        self.username_var = tk.StringVar()
        self.password_var = tk.StringVar()

        # Login Form UI
        form_frame = tk.Frame(self.root, bg="#29fbd8", bd=2, relief="ridge")
        form_frame.place(relx=0.5, rely=0.5, anchor="center", width=400, height=320)

        tk.Label(form_frame, text="Admin Login", font=("Arial", 20, "bold"), bg="#decd0e", fg="black").pack(pady=15)
        tk.Label(form_frame, text="Username", font=("Arial", 12), bg="#f43299").pack()
        tk.Entry(form_frame, textvariable=self.username_var, font=("Arial", 12)).pack(pady=5)

        tk.Label(form_frame, text="Password", font=("Arial", 12), bg="#f43299").pack()
        tk.Entry(form_frame, textvariable=self.password_var, show="*", font=("Arial", 12)).pack(pady=5)

        tk.Button(form_frame, text="Login", command=self.login, bg="#007acc", fg="white",
                  font=("Arial", 12, "bold"), width=20).pack(pady=20)

        self.create_admin_if_needed()

    def create_admin_if_needed(self):
        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS admin (username TEXT, password TEXT)")
        cursor.execute("SELECT * FROM admin WHERE username = 'admin'")
        if not cursor.fetchone():
            cursor.execute("INSERT INTO admin VALUES (?, ?)", ("admin", "admin"))
            conn.commit()
        conn.close()

    def login(self):
        user = self.username_var.get()
        pw = self.password_var.get()
        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM admin WHERE username=? AND password=?", (user, pw))
        if cursor.fetchone():
            self.open_dashboard()
        else:
            messagebox.showerror("Login Failed", "Incorrect Username or Password")
        conn.close()

    def open_dashboard(self):
        dash = tk.Toplevel(self.root)
        dash.title("Dashboard")

        # Set fullscreen dashboard
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        dash.geometry(f"{screen_width}x{screen_height}")

        # Background image for dashboard
        try:
            dash_bg_img = Image.open("img/bg8.jpg")
            dash_bg_img = dash_bg_img.resize((screen_width, screen_height), Image.Resampling.LANCZOS)
            dash_bg_photo = ImageTk.PhotoImage(dash_bg_img)
            bg_label = tk.Label(dash, image=dash_bg_photo)
            bg_label.image = dash_bg_photo  # Keep reference
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except Exception as e:
            messagebox.showerror("Error", f"Could not load dashboard background:\n{e}")

        # Buttons on top of background
        button_frame = tk.Frame(dash, bg="white", bd=2, relief="ridge")
        button_frame.place(relx=0.5, rely=0.5, anchor="center")

        buttons = [
            ("Student Registration", "registration.py"),
            ("Train Model", "train.py"),
            ("Face Scan", "face_recognition.py"),
            ("View Attendance", "attendance.py")
        ]

        for text, script in buttons:
            tk.Button(button_frame, text=text, command=lambda s=script: os.system(f"python {s}"),
                      width=30, font=("Arial", 12), bg="#007acc", fg="white").pack(pady=10)

if __name__ == "__main__":
    root = tk.Tk()
    LoginApp(root)
    root.mainloop()
