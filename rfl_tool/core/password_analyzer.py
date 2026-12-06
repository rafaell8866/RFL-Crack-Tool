import math
import re
import secrets
import string


COMMON_PASSWORDS = {
    "password", "123456", "12345678", "qwerty", "abc123", "monkey", "1234567",
    "letmein", "trustno1", "dragon", "baseball", "111111", "iloveyou", "master",
    "sunshine", "ashley", "bailey", "passw0rd", "shadow", "123123", "654321",
    "superman", "qazwsx", "michael", "football", "admin", "welcome", "login",
    "princess", "solo", "qwerty123", "starwars", "password1", "hello", "test",
}

KEYBOARD_ROWS = [
    "qwertyuiop",
    "asdfghjkl",
    "zxcvbnm",
    "1234567890",
]

SEQUENTIAL_PATTERNS = [
    "abcdefghijklmnopqrstuvwxyz",
    "zyxwvutsrqponmlkjihgfedcba",
    "0123456789",
    "9876543210",
]


def _has_sequential(password: str, min_len: int = 3) -> bool:
    lower = password.lower()
    for seq in SEQUENTIAL_PATTERNS:
        for i in range(len(seq) - min_len + 1):
            chunk = seq[i : i + min_len]
            if chunk in lower:
                return True
    return False


def _has_keyboard_walk(password: str, min_len: int = 3) -> bool:
    lower = password.lower()
    for row in KEYBOARD_ROWS:
        for i in range(len(row) - min_len + 1):
            chunk = row[i : i + min_len]
            if chunk in lower or chunk[::-1] in lower:
                return True
    return False


def _has_repeated_chars(password: str, min_repeat: int = 3) -> bool:
    return bool(re.search(r"(.)\1{" + str(min_repeat - 1) + r",}", password))


def _has_year_pattern(password: str) -> bool:
    return bool(re.search(r"(19|20)\d{2}", password))


def _detect_patterns(password: str) -> list:
    findings = []
    lower = password.lower()

    if lower in COMMON_PASSWORDS:
        findings.append("Exact match with a very common password.")
    else:
        for common in COMMON_PASSWORDS:
            if len(common) >= 4 and common in lower:
                findings.append(f"Contains common word/fragment: '{common}'.")
                break

    if _has_sequential(password):
        findings.append("Contains sequential characters (e.g. 123, abc).")

    if _has_keyboard_walk(password):
        findings.append("Contains keyboard walk patterns (e.g. qwerty, asdf).")

    if _has_repeated_chars(password):
        findings.append("Contains repeated characters (e.g. aaa, 111).")

    if _has_year_pattern(password):
        findings.append("Contains a year-like pattern (19xx / 20xx).")

    if password.isdigit():
        findings.append("Password is entirely numeric.")

    if password.isalpha():
        findings.append("Password is entirely alphabetic.")

    if len(set(password)) <= max(3, len(password) // 4):
        findings.append("Very low unique character variety.")

    return findings


def _estimate_charset(password: str) -> int:
    charset = 0
    if any(c.islower() for c in password):
        charset += 26
    if any(c.isupper() for c in password):
        charset += 26
    if any(c.isdigit() for c in password):
        charset += 10
    if any(c in string.punctuation for c in password):
        charset += len(string.punctuation)
    if any(not c.isalnum() and c not in string.punctuation for c in password):
        charset += 20
    return charset or 1


def _estimate_crack_time(entropy: float) -> str:
    """Rough offline crack-time estimate assuming ~1e10 guesses/sec (modern GPU)."""
    if entropy <= 0:
        return "Instant"

    guesses = 2 ** entropy
    seconds = guesses / 1e10

    if seconds < 1:
        return "Instant (< 1 second)"
    if seconds < 60:
        return f"~{seconds:.1f} seconds"
    if seconds < 3600:
        return f"~{seconds / 60:.1f} minutes"
    if seconds < 86400:
        return f"~{seconds / 3600:.1f} hours"
    if seconds < 31536000:
        return f"~{seconds / 86400:.1f} days"
    if seconds < 31536000 * 100:
        return f"~{seconds / 31536000:.1f} years"
    if seconds < 31536000 * 1000:
        return f"~{seconds / 31536000:.0f} years"
    return "Centuries+ (practically infeasible offline)"


def _generate_strong_password(length: int = 16) -> str:
    alphabet = string.ascii_letters + string.digits + "!@#$%^&*()-_=+[]{}"
    while True:
        pwd = "".join(secrets.choice(alphabet) for _ in range(length))
        if (
            any(c.islower() for c in pwd)
            and any(c.isupper() for c in pwd)
            and any(c.isdigit() for c in pwd)
            and any(c in string.punctuation for c in pwd)
        ):
            return pwd


def _suggest_improvements(password: str, patterns: list) -> list:
    suggestions = []
    if len(password) < 12:
        suggestions.append("Increase length to at least 12–16 characters.")
    if not any(c.isupper() for c in password):
        suggestions.append("Add uppercase letters.")
    if not any(c.islower() for c in password):
        suggestions.append("Add lowercase letters.")
    if not any(c.isdigit() for c in password):
        suggestions.append("Add numbers.")
    if not any(c in string.punctuation for c in password):
        suggestions.append("Add special symbols (!@#$%^&* etc.).")
    if patterns:
        suggestions.append("Avoid sequential, keyboard, repeated, and common dictionary patterns.")
    if not suggestions:
        suggestions.append("Password looks solid. Consider a unique passphrase or a password manager.")
    return suggestions


def analyze_password(password: str) -> dict:
    if not password:
        return {
            "score": 0,
            "level": "EMPTY",
            "entropy": 0.0,
            "charset_size": 0,
            "length": 0,
            "patterns": ["Password is empty."],
            "crack_time": "Instant",
            "feedback": ["Provide a non-empty password."],
            "suggestion": _generate_strong_password(16),
        }

    charset = _estimate_charset(password)
    entropy = len(password) * math.log2(charset) if charset else 0.0
    patterns = _detect_patterns(password)

    score = 0
    if len(password) >= 8:
        score += 10
    if len(password) >= 12:
        score += 20
    if len(password) >= 16:
        score += 15
    if len(password) >= 20:
        score += 10

    groups = sum([
        any(c.islower() for c in password),
        any(c.isupper() for c in password),
        any(c.isdigit() for c in password),
        any(c in string.punctuation for c in password),
    ])
    score += groups * 10

    if entropy >= 40:
        score += 10
    if entropy >= 60:
        score += 10
    if entropy >= 80:
        score += 10

    penalty = 0
    if patterns:
        penalty += min(40, len(patterns) * 12)
    if len(set(password)) <= 3:
        penalty += 25
    if password.lower() in COMMON_PASSWORDS:
        penalty += 40

    score = max(0, min(100, score - penalty))

    if score >= 80:
        level = "STRONG"
    elif score >= 55:
        level = "MEDIUM"
    elif score >= 30:
        level = "WEAK"
    else:
        level = "VERY WEAK"

    feedback = _suggest_improvements(password, patterns)
    crack_time = _estimate_crack_time(entropy)
    suggestion = _generate_strong_password(max(16, len(password) + 2))

    return {
        "score": score,
        "level": level,
        "entropy": round(entropy, 2),
        "charset_size": charset,
        "length": len(password),
        "patterns": patterns,
        "crack_time": crack_time,
        "feedback": feedback,
        "suggestion": suggestion,
    }
