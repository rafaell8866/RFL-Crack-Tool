from collections import Counter


def analyze_wordlist(path):
    count = 0
    lengths = []
    seen = set()
    duplicates = 0
    empty = 0
    with open(path, "r", encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            value = line.rstrip("\r\n")
            if not value:
                empty += 1
                continue
            count += 1
            lengths.append(len(value))
            if value in seen:
                duplicates += 1
            else:
                seen.add(value)
    return {
        "entries": count,
        "unique": len(seen),
        "duplicates": duplicates,
        "empty_lines": empty,
        "min_length": min(lengths) if lengths else 0,
        "max_length": max(lengths) if lengths else 0,
        "average_length": round(sum(lengths) / len(lengths), 2) if lengths else 0,
    }
