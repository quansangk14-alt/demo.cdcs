import sqlite3
import os

# =========================

# Tạo thư mục database

# =========================

os.makedirs(r"D:\DOAN\database", exist_ok=True)

db_path = r"D:\DOAN\database\attack.db"

# =========================

# Kết nối SQLite

# =========================

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# =========================

# 1. TECHNIQUES

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS techniques (
technique_id TEXT PRIMARY KEY,
name TEXT NOT NULL,
description TEXT,
detection TEXT,
platforms TEXT,
created TEXT,
modified TEXT
)
""")

# =========================

# 2. TACTICS

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS tactics (
id INTEGER PRIMARY KEY AUTOINCREMENT,
technique_id TEXT,
tactic_name TEXT,
FOREIGN KEY (technique_id)
REFERENCES techniques(technique_id)
)
""")

# =========================

# 3. MITIGATIONS

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS mitigations (
mitigation_id TEXT PRIMARY KEY,
name TEXT,
description TEXT
)
""")

# =========================

# 4. THREAT GROUPS

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS groups_attack (
group_id TEXT PRIMARY KEY,
name TEXT,
description TEXT
)
""")

# =========================

# 5. SOFTWARE

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS software (
software_id TEXT PRIMARY KEY,
name TEXT,
type TEXT,
description TEXT
)
""")

# =========================

# 6. RELATIONSHIPS

# =========================

cursor.execute("""
CREATE TABLE IF NOT EXISTS relationships (
relationship_id TEXT PRIMARY KEY,
source_ref TEXT,
target_ref TEXT,
relationship_type TEXT,
description TEXT
)
""")

# =========================

# Commit & Close

# =========================

conn.commit()
conn.close()

print("ATT&CK Database created successfully!")
print(f"Database location: {db_path}")
