import sqlite3
import json
import ollama
import numpy as np

DB_FILE = r"D:\DOAN\database\attack.db"


def cosine_similarity(a, b):
    a = np.array(a)
    b = np.array(b)

    return np.dot(a, b) / (
        np.linalg.norm(a) * np.linalg.norm(b)
    )


def get_embedding(text):

    response = ollama.embed(
        model="nomic-embed-text",
        input=text
    )

    return response.embeddings[0]


def chunk_text(text, chunk_size=4000, overlap=500):

    chunks = []

    start = 0

    while start < len(text):

        end = start + chunk_size

        chunks.append(text[start:end])

        start += (chunk_size - overlap)

    return chunks


def retrieve_context(report, top_k=10):

    print("\n[+] USING RETRIEVER V8")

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

    rows = cursor.fetchall()

    techniques = []

    for row in rows:

        techniques.append({
            "tid": row[0],
            "name": row[1],
            "desc": row[2] or "",
            "vector": json.loads(row[3])
        })

    conn.close()

    all_scores = {}

    for i, chunk in enumerate(chunks):

        print(f"[+] Processing chunk {i+1}/{len(chunks)}")

        report_vector = get_embedding(chunk)

        for tech in techniques:

            score = cosine_similarity(
                report_vector,
                tech["vector"]
            )

            tid = tech["tid"]

            if tid not in all_scores:

                all_scores[tid] = {
                    "name": tech["name"],
                    "desc": tech["desc"],
                    "scores": []
                }

            all_scores[tid]["scores"].append(score)

    final_scores = []

    for tid, data in all_scores.items():

        best_score = max(data["scores"])

        final_scores.append((
            best_score,
            tid,
            data["name"],
            data["desc"]
        ))

    final_scores.sort(
        key=lambda x: x[0],
        reverse=True
    )

    top_results = final_scores[:top_k]

    print("\n===== TOP RETRIEVED TECHNIQUES =====")

    for rank, (score, tid, name, _) in enumerate(top_results, 1):

        print(
            f"{rank}. {tid} | {name} | {score:.4f}"
        )

    print("\n==============================\n")

    return top_results