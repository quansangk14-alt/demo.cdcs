import sqlite3
import json
import ollama
import numpy as np

DB_FILE = r"D:\DOAN\database\attack.db"


# =========================
# COSINE SIMILARITY
# =========================
def cosine_similarity(a, b):

    a = np.array(a)
    b = np.array(b)

    denominator = (
        np.linalg.norm(a) * np.linalg.norm(b)
    )

    if denominator == 0:
        return 0

    return np.dot(a, b) / denominator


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
def chunk_text(
        text,
        chunk_size=1500,
        overlap=300):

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
def retrieve_context(report, top_k=10):

    print("\n[+] USING RETRIEVER V7")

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
    # PROCESS EACH CHUNK
    # =========================
    for i, chunk in enumerate(chunks):

        print(f"[+] Processing chunk {i+1}/{len(chunks)}")

        report_vector = get_embedding(chunk)

        for row in techniques:

            technique_id = row[0]
            name = row[1]
            description = row[2] or ""

            vector = json.loads(row[3])

            score = cosine_similarity(
                report_vector,
                vector
            )

            if technique_id not in all_scores:

                all_scores[technique_id] = {
                    "name": name,
                    "description": description,
                    "scores": []
                }

            all_scores[technique_id]["scores"].append(score)

    conn.close()

    # =========================
    # AGGREGATE SCORES
    # =========================
    final_scores = []

    for tid, data in all_scores.items():

        scores = sorted(
            data["scores"],
            reverse=True
        )

        top3_scores = scores[:3]

        final_score = (
            sum(top3_scores)
            / len(top3_scores)
        )

        final_scores.append((
            final_score,
            tid,
            data["name"],
            data["description"]
        ))

    final_scores.sort(
        key=lambda x: x[0],
        reverse=True
    )

    top_results = final_scores[:top_k]

    # =========================
    # OUTPUT
    # =========================
    print("\n===== TOP RETRIEVED TECHNIQUES =====")

    for rank, (score, tid, name, desc) in enumerate(top_results, 1):

        print(
            f"{rank}. {tid} | {name} | {score:.4f}"
        )

    print("\n==============================\n")

    return top_results