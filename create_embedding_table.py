import sqlite3

DB_FILE = r"D:\DOAN\database\attack.db"

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS technique_embeddings(
    technique_id TEXT PRIMARY KEY,
    embedding TEXT
)
""")

conn.commit()
conn.close()

print("Embedding table created")