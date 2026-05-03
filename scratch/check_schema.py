import sqlite3
import os

DB_PATH = 'schoolsphere.db'
conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()
cursor.execute("PRAGMA table_info(events)")
cols = cursor.fetchall()
for col in cols:
    print(col)
conn.close()
