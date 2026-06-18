import re


def calculate_risk(report_text):

    score = 0

    high_count = len(re.findall(
        r"Confidence:\s*High",
        report_text,
        re.IGNORECASE
    ))

    medium_count = len(re.findall(
        r"Confidence:\s*Medium",
        report_text,
        re.IGNORECASE
    ))

    low_count = len(re.findall(
        r"Confidence:\s*Low",
        report_text,
        re.IGNORECASE
    ))

    score += high_count * 3
    score += medium_count * 2
    score += low_count * 1

    if score >= 7:
        severity = "High"

    elif score >= 4:
        severity = "Medium"

    else:
        severity = "Low"

    return {
        "score": score,
        "severity": severity
    }