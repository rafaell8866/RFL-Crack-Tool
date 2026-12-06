"""Offline password-hash auditing for hashes the user is authorized to test."""
import hashlib
import hmac

from rfl_tool.core.hash_identifier import identify_hash

DIGESTS = {
    "MD5 (or another 32-char hex digest)": ("md5", 32),
    "SHA-1 (or another 40-char hex digest)": ("sha1", 40),
    "SHA-256 (or another 64-char hex digest)": ("sha256", 64),
    "SHA-512 (or another 128-char hex digest)": ("sha512", 128),
}


def load_hashes(single_hash=None, hash_file=None):
    if single_hash:
        values = [single_hash.strip()]
    elif hash_file:
        with open(hash_file, "r", encoding="utf-8-sig", errors="replace") as file:
            values = [line.strip() for line in file if line.strip()]
    else:
        raise ValueError("Provide a hash or a hash file.")

    hashes = list(dict.fromkeys(values))
    unsupported = [value for value in hashes if not is_supported(value)]
    if unsupported:
        examples = ", ".join(unsupported[:2])
        raise ValueError(
            "Some hashes use an unsupported format: " + examples +
            "\nSupported formats: MD5, SHA-1, SHA-256, SHA-512, bcrypt, Argon2, and RFL PBKDF2-SHA256."
        )
    return hashes


def is_supported(value):
    kind = identify_hash(value)
    if kind in DIGESTS:
        return True
    if kind.startswith("bcrypt"):
        try:
            import bcrypt  # noqa: F401
            return True
        except ImportError:
            return False
    if kind == "Argon2":
        try:
            from argon2 import PasswordHasher  # noqa: F401
            return True
        except ImportError:
            return False
    if kind.startswith("PBKDF2-SHA256"):
        try:
            _, iterations, salt, digest = value.split("$", 3)
            return int(iterations) > 0 and bool(salt) and len(digest) == 64
        except (ValueError, TypeError):
            return False
    return False


def verify_candidate(candidate, stored_hash):
    """Return True only when candidate verifies against the supplied hash."""
    kind = identify_hash(stored_hash)
    if kind in DIGESTS:
        algorithm, _ = DIGESTS[kind]
        try:
            calculated = hashlib.new(algorithm, candidate.encode("utf-8")).hexdigest()
        except (ValueError, UnicodeEncodeError):
            return False
        return hmac.compare_digest(calculated.lower(), stored_hash.lower())

    if kind.startswith("bcrypt"):
        import bcrypt
        try:
            return bcrypt.checkpw(candidate.encode("utf-8"), stored_hash.encode("ascii"))
        except (ValueError, TypeError):
            return False

    if kind == "Argon2":
        from argon2 import PasswordHasher
        from argon2.exceptions import VerifyMismatchError, VerificationError, InvalidHashError
        try:
            return PasswordHasher().verify(stored_hash, candidate)
        except (VerifyMismatchError, VerificationError, InvalidHashError):
            return False

    if kind.startswith("PBKDF2-SHA256"):
        _, iterations, salt, expected = stored_hash.split("$", 3)
        actual = hashlib.pbkdf2_hmac(
            "sha256", candidate.encode("utf-8"), salt.encode("utf-8"), int(iterations)
        ).hex()
        return hmac.compare_digest(actual.lower(), expected.lower())

    return False


def count_candidates(wordlist):
    total = 0
    with open(wordlist, "r", encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            if line.rstrip("\r\n"):
                total += 1
    return total


def candidate_iterator(wordlist, targets, found, stats):
    """Test a local wordlist against a list of supplied hashes."""
    tested = 0
    remaining = set(targets)
    with open(wordlist, "r", encoding="utf-8-sig", errors="replace") as file:
        for line in file:
            candidate = line.rstrip("\r\n")
            if not candidate:
                continue
            tested += 1
            for stored_hash in tuple(remaining):
                if verify_candidate(candidate, stored_hash):
                    found[stored_hash] = candidate
                    remaining.remove(stored_hash)
            stats["tested"] = tested
            yield tested, candidate
            if not remaining:
                break
