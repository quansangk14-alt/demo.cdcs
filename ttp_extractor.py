from ollama import chat


def extract_ttps(report):

    prompt = f"""
Extract attacker behaviors from CTI report.

Examples:

- phishing email
- command execution
- dll injection
- registry modification
- persistence
- lateral movement

Report:

{report[:10000]}

Return only behaviors.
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

    return response["message"]["content"]