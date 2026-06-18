import json
import os


REPORT_DIR = r"D:\DOAN\reports"
REPORT_FILE = os.path.join(REPORT_DIR, "report.json")


def save_report(report_data):
    os.makedirs(REPORT_DIR, exist_ok=True)

    with open(REPORT_FILE, "w", encoding="utf-8") as f:
        json.dump(
            report_data,
            f,
            indent=4,
            ensure_ascii=False
        )

    print(f"[+] Report saved -> {REPORT_FILE}")