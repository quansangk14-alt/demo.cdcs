import sqlite3
import re
from ollama import chat

from false_positive_filter import filter_false_positives
from ttp_extractor import extract_ttps
from retrieve_context_v6 import retrieve_context
from pdf_reader import extract_pdf_text
from ioc_extractor import extract_iocs
from risk_scoring import calculate_risk
from report_generator import save_report


DB_FILE = r"D:\DOAN\database\attack.db"


def get_technique_details(tid):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        "SELECT name FROM techniques WHERE technique_id = ?",
        (tid,)
    )

    result = cursor.fetchone()
    conn.close()

    return result[0] if result else "Unknown"


def get_tactics(tid):
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT tactic_name
        FROM tactics
        WHERE technique_id = ?
        """,
        (tid,)
    )

    results = cursor.fetchall()
    conn.close()

    return [row[0] for row in results]


def print_iocs(iocs):
    print("\n===== IOC EXTRACTION =====")

    for key, values in iocs.items():
        print(f"\n{key.upper()}")

        if values:
            for item in values:
                print("-", item)
        else:
            print("None")


def build_candidate_text(top_results):
    candidate_text = ""

    for score, tid, name, desc in top_results:
        candidate_text += f"""
Technique ID: {tid}
Technique Name: {name}
"""

    return candidate_text


def build_candidate_techniques(top_results):
    candidate_techniques = []

    for score, tid, name, desc in top_results:
        candidate_techniques.append({
            "id": tid,
            "name": name,
            "score": round(float(score), 4),
            "tactics": get_tactics(tid)
        })

    return candidate_techniques


def enrich_output_with_tactics(final_output):
    found_tids = re.findall(
        r'T\d{4}(?:\.\d{3})?',
        final_output
    )

    mapped_techniques = []

    for tid in sorted(set(found_tids)):
        technique_name = get_technique_details(tid)
        tactics = get_tactics(tid)

        tactic_text = "\n".join([f"- {t}" for t in tactics])
        if not tactic_text:
            tactic_text = "- Unknown"

        replacement = f"""
Technique ID: {tid}
Technique Name: {technique_name}

Tactics:
{tactic_text}
"""

        final_output = final_output.replace(
            f"Technique ID: {tid}",
            replacement
        )

        mapped_techniques.append({
            "id": tid,
            "name": technique_name,
            "tactics": tactics
        })

    return final_output, mapped_techniques


def process_analysis():
    pdf_path = input("PDF Path: ")

    # 1. Read PDF
    report = extract_pdf_text(pdf_path)

    # 2. IOC Extraction
    iocs = extract_iocs(report)
    print_iocs(iocs)

    # 3. TTP Extraction
    ttps = extract_ttps(report)

    print("\n===== TTP EXTRACTION =====")
    print(ttps)

    # 4. Retrieve candidate ATT&CK techniques from extracted TTPs
    print("\n[+] Retrieving context and mapping...")
    top_results = retrieve_context(ttps)

    # 5. Prepare candidate techniques
    candidate_text = build_candidate_text(top_results)
    candidate_techniques = build_candidate_techniques(top_results)

    prompt = f"""
You are a MITRE ATT&CK analyst.

Candidate ATT&CK techniques:

{candidate_text}

CTI Report:

{report[:12000]}

Extracted TTPs:

{ttps}

Rules:

1. Use ONLY candidate techniques.
2. Evidence MUST be copied from the CTI report.
3. If the report does not explicitly support a technique, exclude it.
4. Never infer.
5. Never explain similarities.
6. Never write:
   - might
   - may
   - could
   - similar
   - indirectly related
   - implied
7. If evidence is absent, do not output the technique.
8. Do not output Low confidence techniques.
9. Output ONLY this format:

Technique ID:
Technique Name:
Evidence:
Confidence:
"""

    # 6. Ask local LLM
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

    # 7. Filter false positives
    filtered_output = filter_false_positives(content)

    # 8. Add official technique name and tactics
    final_output, mapped_techniques = enrich_output_with_tactics(
        filtered_output
    )

    # 9. Risk calculation
    risk = calculate_risk(final_output)

    # 10. Save report.json
    report_data = {
        "source_file": pdf_path,
        "ioc": iocs,
        "ttps": ttps,
        "candidate_techniques": candidate_techniques,
        "mapped_techniques": mapped_techniques,
        "risk": risk,
        "summary": final_output
    }

    save_report(report_data)

    # 11. Print final result
    print("\n" + "=" * 50)
    print("FINAL MAPPED RESULT")
    print("=" * 50)

    if final_output.strip():
        print(final_output)
    else:
        print("No validated ATT&CK techniques found.")

    print("\n" + "=" * 50)
    print("RISK ASSESSMENT")
    print("=" * 50)
    print(f"Risk Score : {risk['score']}")
    print(f"Severity   : {risk['severity']}")


if __name__ == "__main__":
    process_analysis()