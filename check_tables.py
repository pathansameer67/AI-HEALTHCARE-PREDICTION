import sqlite3

conn = sqlite3.connect("healthcare.db")
cursor = conn.cursor()

print("USERS TABLE")

cursor.execute("PRAGMA table_info(users)")

for row in cursor.fetchall():
    print(row)

print("\nPATIENTS TABLE")

cursor.execute("PRAGMA table_info(patients)")

for row in cursor.fetchall():
    print(row)

conn.close()