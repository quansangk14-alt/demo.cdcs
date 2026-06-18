import re


def extract_iocs(text):

    # IPv4
    ips = list(set(re.findall(
        r'\b(?:\d{1,3}\.){3}\d{1,3}\b',
        text
    )))

    # Domain
    domains = list(set(re.findall(
        r'\b(?:[a-zA-Z0-9-]+\.)+[a-zA-Z]{2,}\b',
        text
    )))
    file_exts = (
    ".exe", ".dll", ".sys", ".bat", ".ps1", ".vbs",
    ".doc", ".docx", ".pdf", ".dat", ".hlp", ".pptx",
    ".html", ".aspx", ".php"
)

    domains = [
    d for d in domains
    if not d.lower().endswith(file_exts)
    ]

    # URL
    urls = list(set(re.findall(
        r'https?://[^\s]+',
        text
    )))

    # MD5
    md5 = list(set(re.findall(
        r'\b[a-fA-F0-9]{32}\b',
        text
    )))

    # SHA1
    sha1 = list(set(re.findall(
        r'\b[a-fA-F0-9]{40}\b',
        text
    )))

    # SHA256
    sha256 = list(set(re.findall(
        r'\b[a-fA-F0-9]{64}\b',
        text
    )))

    # File names
    files = list(set(re.findall(
    r'\b[\w\-.]+\.(?:exe|dll|sys|bat|ps1|vbs|doc|docx|pdf|dat|hlp|pptx)\b',
    text,
    re.IGNORECASE
    )))

    return {
        "ips": ips,
        "domains": domains,
        "urls": urls,
        "md5": md5,
        "sha1": sha1,
        "sha256": sha256,
        "files": files
    }