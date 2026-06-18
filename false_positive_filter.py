def is_false_positive(block_text):
    bad_phrases = [
        "not explicitly mentioned",
        "evidence: none",
        "no direct evidence",
        "not directly",
        "may",
        "might",
        "possibly",
        "could",
        "potentially",
        "indirectly",
        "similar",
        "related but",
        "confidence: low"
    ]

    text = block_text.lower()

    for phrase in bad_phrases:
        if phrase in text:
            return True

    return False


def filter_false_positives(final_output):
    blocks = final_output.split("Technique ID:")

    kept_blocks = []

    for block in blocks:
        block = block.strip()

        if not block:
            continue

        full_block = "Technique ID: " + block

        if not is_false_positive(full_block):
            kept_blocks.append(full_block)

    return "\n\n".join(kept_blocks)