import sqlite3

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS appointments(

    appointment_id INTEGER PRIMARY KEY AUTOINCREMENT,

    patient_name TEXT,
    doctor_name TEXT,
    appointment_date TEXT,
    status TEXT

)
""")

conn.commit()
conn.close()

print("Appointments Table Created Successfully")