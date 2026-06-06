import json
import sqlite3

ATTACK_FILE = r"D:\DOAN\cti\enterprise-attack\enterprise-attack.json"
DB_FILE = r"D:\DOAN\database\attack.db"

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

with open(ATTACK_FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

count = 0

for obj in data["objects"]:

    if obj.get("type") != "attack-pattern":
        continue

    technique_id = None

    for ref in obj.get("external_references", []):

        if ref.get("source_name") == "mitre-attack":
            technique_id = ref.get("external_id")
            break

    if not technique_id:
        continue

    cursor.execute("""
        INSERT OR REPLACE INTO techniques(
            technique_id,
            name,
            description,
            detection,
            platforms,
            created,
            modified
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        technique_id,
        obj.get("name"),
        obj.get("description", ""),
        obj.get("x_mitre_detection", ""),
        ",".join(obj.get("x_mitre_platforms", [])),
        obj.get("created", ""),
        obj.get("modified", "")
    ))

    for phase in obj.get("kill_chain_phases", []):

        cursor.execute("""
            INSERT INTO tactics(
                technique_id,
                tactic_name
            )
            VALUES (?, ?)
        """, (
            technique_id,
            phase.get("phase_name")
        ))

    count += 1

conn.commit()
conn.close()

print(f"Imported {count} techniques")