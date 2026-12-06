import re

# Hash identification is heuristic: digest lengths can overlap between algorithms.
PATTERNS = [
    ("bcrypt", re.compile(r"^\$2[aby]\$\d{2}\$[./A-Za-z0-9]{53}$")),
    ("Argon2", re.compile(r"^\$argon2(id|i|d)\$")),
    ("PBKDF2-SHA256 (RFL format)", re.compile(r"^pbkdf2_sha256\$\d+\$[^$]+\$[a-fA-F0-9]+$")),
    ("scrypt", re.compile(r"^\$scrypt\$")),
    ("MD5 (or another 32-char hex digest)", re.compile(r"^[a-fA-F0-9]{32}$")),
    ("SHA-1 (or another 40-char hex digest)", re.compile(r"^[a-fA-F0-9]{40}$")),
    ("SHA-256 (or another 64-char hex digest)", re.compile(r"^[a-fA-F0-9]{64}$")),
    ("SHA-512 (or another 128-char hex digest)", re.compile(r"^[a-fA-F0-9]{128}$")),
]


def identify_hash(value):
    value = value.strip()
    for name, pattern in PATTERNS:
        if pattern.match(value):
            return name
    return "UNKNOWN / AMBIGUOUS"
