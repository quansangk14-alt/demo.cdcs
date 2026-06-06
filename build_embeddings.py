import sqlite3
import json
from ollama import embeddings

DB_FILE = r"D:\DOAN\database\attack.db"

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

# lấy techniques
cursor.execute("""
SELECT technique_id, name, description
FROM techniques
""")

techniques = cursor.fetchall()

count = 0

for technique_id, name, description in techniques:

    # lấy tactics từ bảng tactics
    cursor2 = conn.cursor()
    cursor2.execute("""
        SELECT tactic_name
        FROM tactics
        WHERE technique_id = ?
    """, (technique_id,))

    tactics = cursor2.fetchall()
    tactic_text = ", ".join([t[0] for t in tactics])

    # nếu không có description
    if not description:
        description = ""

    # TEXT CHUẨN HOÁ CHO EMBEDDING
    text = f"""
MITRE ATT&CK Technique

Technique ID:
{technique_id}

Technique Name:
{name}

Attack Stages:
{tactic_text}

Cybersecurity Description:
{description}
"""
    try:
        response = embeddings(
            model="nomic-embed-text",
            prompt=text
        )

        vector = response["embedding"]

        cursor.execute("""
        INSERT OR REPLACE INTO technique_embeddings
        VALUES (?, ?)
        """, (
            technique_id,
            json.dumps(vector)
        ))

        count += 1

        if count % 50 == 0:
            print(f"[+] Embedded {count} techniques")

    except Exception as e:
        print("Error:", technique_id, e)

conn.commit()
conn.close()

print("Embedding build completed")