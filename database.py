import sqlite3

conn = sqlite3.connect("attendance.db")
cursor = conn.cursor()

cursor.execute('''CREATE TABLE IF NOT EXISTS users (
    user_id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    user_type TEXT NOT NULL)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS attendance (
    user_id INTEGER,
    name TEXT,
    user_type TEXT,
    date TEXT,
    time TEXT)''')

cursor.execute('''CREATE TABLE IF NOT EXISTS admin (
    username TEXT,
    password TEXT)''')

conn.commit()
conn.close()
