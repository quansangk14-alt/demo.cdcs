import sqlite3
import re
from ollama import chat
from retrieve_context_v6 import retrieve_context
from pdf_reader import extract_pdf_text

DB_FILE = r"D:\DOAN\database\attack.db"

def get_technique_details(tid):
    """Truy vấn tên kỹ thuật chuẩn từ database để đảm bảo 100% chính xác."""
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    cursor.execute("SELECT name FROM techniques WHERE technique_id = ?", (tid,))
    result = cursor.fetchone()
    conn.close()
    return result[0] if result else "Tên kỹ thuật không xác định"

def process_analysis():

    pdf_path = input("PDF Path: ")

    report = extract_pdf_text(pdf_path)

    print("\n[+] Retrieving context and mapping...")

    top_results = retrieve_context(report)

    # lấy top 10
    filtered = top_results[:10]

    context_str = ""

    for item in filtered:

        score = item[0]
        tid = item[1]
        name = item[2]
        desc = item[3]

        context_str += f"""
Technique ID: {tid}
Name: {name}
Description:
{desc[:500]}

"""

    prompt = f"""
You are an experienced Cyber Threat Intelligence Analyst.

Candidate ATT&CK Techniques:

{context_str}

CTI Report:

{report[:4000]}

Rules:

1. Use ONLY techniques listed above.
2. Never invent new ATT&CK IDs.
3. Include a technique only if evidence exists in the report.
4. Ignore unsupported techniques.
5. Return at most 10 ATT&CK techniques.
6. Confidence must be a number from 0.0 to 1.0.

Output Format:

### IOC Extraction

IP Addresses:
Domains:
URLs:
File Names:
Hashes:

### Behaviors

### ATT&CK Mapping

TID:
Evidence:
Confidence:

"""

    response = chat(
        model="qwen2.5:7b",
        messages=[
            {
                "role": "user",
                "content": prompt
            }
        ]
    )

    content = response["message"]["content"]

    found_tids = re.findall(
        r'T\d{{4}}(?:\.\d{{3}})?',
        content
    )

    final_output = content

    for tid in set(found_tids):

        real_name = get_technique_details(tid)

        final_output = final_output.replace(
            f"TID: {tid}",
            f"TID: {tid} - {real_name}"
        )

    print("\n" + "=" * 50)
    print("FINAL MAPPED RESULT (VALIDATED)")
    print("=" * 50)
    print(final_output)

if __name__ == "__main__":
    process_analysis()