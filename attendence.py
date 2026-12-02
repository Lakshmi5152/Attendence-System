import sqlite3
import tkinter as tk
from tkinter import ttk, filedialog
import csv

def export_csv():
    file = filedialog.asksaveasfilename(defaultextension=".csv")
    if file:
        conn = sqlite3.connect("attendance.db")
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM attendance")
        data = cursor.fetchall()
        conn.close()

        with open(file, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(["ID", "Name", "User Type", "Date", "Time"])
            writer.writerows(data)

        tk.messagebox.showinfo("Exported", "Attendance exported to CSV successfully!")

root = tk.Tk()
root.title("Attendance Records")

tree = ttk.Treeview(root, columns=("ID", "Name", "User Type", "Date", "Time"), show='headings')
for col in tree["columns"]:
    tree.heading(col, text=col)
tree.pack(fill='both', expand=True)

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()
cursor.execute("SELECT * FROM attendance")
for row in cursor.fetchall():
    tree.insert("", "end", values=row)
conn.close()

tk.Button(root, text="Export to CSV", command=export_csv).pack(pady=10)

root.mainloop()
