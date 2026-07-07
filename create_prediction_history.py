import sqlite3

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS prediction_history(

    id INTEGER PRIMARY KEY AUTOINCREMENT,

    patient_name TEXT,

    disease_type TEXT,

    prediction_result TEXT,

    prediction_date TEXT

)
""")

conn.commit()
conn.close()

print("Prediction History Table Created Successfully")