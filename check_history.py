import sqlite3

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()

cursor.execute("SELECT * FROM prediction_history")

print(cursor.fetchall())

conn.close()