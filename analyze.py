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
    filtered = [item for item in top_results if float(item[0]) > 0.75]
    context_str = "\n".join([f"- ID: {item[1]} | Name: {item[2]}" for item in filtered])

    prompt = f"""
You are a Cyber Threat Intelligence Analyst.

Use ONLY the ATT&CK techniques below.

ATT&CK Candidate Techniques:
{context_str}

CTI Report:
{report[:8000]}

Tasks:

1. Extract IOCs:
- IP addresses
- Domains
- URLs
- File names
- Hashes

2. Identify attacker behaviors described in the report.

3. ATT&CK Mapping Rules:
- ONLY use techniques from the candidate list.
- Do NOT invent new TIDs.
- Include a technique only if evidence exists.
- Format exactly:

TID: Txxxx
Evidence: ...

4. Confidence:
High / Medium / Low

Return concise results.
"""
    response = chat(model="qwen2.5:3b", messages=[{"role": "user", "content": prompt}])
    content = response["message"]["content"]
    
    # Tự động tìm TID và điền tên chuẩn
    found_tids = re.findall(r'T\d{4}(?:\.\d{3})?', content)
    final_output = content
    
    for tid in set(found_tids):
        real_name = get_technique_details(tid)
        # Thay thế hoặc bổ sung tên chuẩn vào kết quả
        final_output = final_output.replace(f"TID: {tid}", f"TID: {tid} - {real_name}")
    
    print("\n" + "="*50)
    print("FINAL MAPPED RESULT (VALIDATED)")
    print("="*50)
    print(final_output)

if __name__ == "__main__":
    process_analysis()