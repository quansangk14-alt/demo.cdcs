import sqlite3
import json
import ollama
import numpy as np

DB_FILE = r"D:\DOAN\database\attack.db"


# =========================
# CONFIG: TACTIC WEIGHT
# =========================
tactic_weights = {
    "Initial Access": 1.3,
    "Execution": 1.2,
    "Persistence": 1.1,
    "Privilege Escalation": 1.1,
    "Defense Evasion": 1.2,
    "Credential Access": 1.3,
    "Discovery": 1.0,
    "Lateral Movement": 1.2,
    "Collection": 1.1,
    "Command and Control": 1.3,
    "Exfiltration": 1.4,
    "Impact": 1.0,
    "Reconnaissance": 0.5,
    "Resource Development": 0.4
}


# =========================
# COSINE SIM
# =========================
def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


# =========================
# EMBEDDING
# =========================
def get_embedding(text):
    response = ollama.embed(
        model="nomic-embed-text",
        input=text
    )
    return response.embeddings[0]


# =========================
# CHUNKING
# =========================
def chunk_text(text, chunk_size=1500, overlap=300):
    chunks = []
    start = 0

    while start < len(text):
        end = start + chunk_size
        chunks.append(text[start:end])
        start += chunk_size - overlap

    return chunks


# =========================
# MAIN RETRIEVER
# =========================
def retrieve_context(report, top_k=20):

    print("\n[+] USING RETRIEVER V6")

    chunks = chunk_text(report)

    print(f"[+] Total chunks: {len(chunks)}")

    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        te.technique_id,
        t.name,
        t.description,
        te.embedding
    FROM technique_embeddings te
    JOIN techniques t
    ON te.technique_id = t.technique_id
    """)

    techniques = cursor.fetchall()

    all_scores = {}

    # =========================
    # LOOP CHUNKS
    # =========================
    for i, chunk in enumerate(chunks):
        

        print(f"[+] Processing chunk {i+1}/{len(chunks)}")
        clean_chunk = f"""
APT Cyber Intrusion Report (Malware Campaign Analysis)

Focus areas:
- Initial Access
- Execution
- Persistence
- Credential Theft
- C2 Communication
- Data Exfiltration

Raw Text:
{chunk}
"""

        report_vector = get_embedding(clean_chunk)

        for row in techniques:

            technique_id = row[0]
            name = row[1]
            description = row[2] or ""
            vector = json.loads(row[3])

            sim = cosine_similarity(report_vector, vector)

            # =========================
            # GET TACTIC WEIGHT
            # =========================
            cursor2 = conn.cursor()

            cursor2.execute("""
                SELECT tactic_name
                FROM tactics
                WHERE technique_id = ?
            """, (technique_id,))

            tactics = cursor2.fetchall()
            tactic_names = [t[0] for t in tactics]

            weight = 1.0

            for t in tactic_names:
                weight = max(weight, tactic_weights.get(t, 1.0))

            final_score = sim * weight

            if technique_id not in all_scores:
                all_scores[technique_id] = {
                    "name": name,
                    "description": description,
                    "scores": []
                }

            all_scores[technique_id]["scores"].append(final_score)

    conn.close()

    # =========================
    # AGGREGATE
    # =========================
    final_scores = []

    for tid, data in all_scores.items():

        best_score = max(data["scores"])

        final_scores.append((
            best_score,
            tid,
            data["name"],
            data["description"]
        ))

    final_scores.sort(key=lambda x: x[0], reverse=True)

    top_results = final_scores[:top_k]

    # =========================
    # OUTPUT
    # =========================
    context = ""

    print("\n===== TOP RETRIEVED TECHNIQUES =====")

    for rank, (score, tid, name, desc) in enumerate(top_results, 1):

        print(f"{rank}. {tid} | {name} | {score:.4f}")

        context += f"""
[{rank}]
Technique ID: {tid}
Name: {name}
Score: {score:.4f}

Description:
{desc[:400]}

"""

    print("\n==============================\n")

    return top_results