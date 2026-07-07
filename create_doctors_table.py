import sqlite3

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS doctors(

    doctor_id INTEGER PRIMARY KEY AUTOINCREMENT,

    name TEXT,
    specialization TEXT,
    experience INTEGER,
    availability TEXT

)
""")

conn.commit()
conn.close()

print("Doctors Table Created Successfully")