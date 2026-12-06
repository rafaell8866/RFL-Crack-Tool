# RFL Crack Tool

Offline password security and hash-auditing toolkit with a hacker-style terminal UI.

## One-command install (recommended)

```bash
pip install git+https://github.com/YOUR_USERNAME/RFL-Crack-Tool.git
```

After install just run:

```bash
rfl
```

### Alternative with pipx (isolated, cleaner)

```bash
pipx install git+https://github.com/rafaell8866/RFL-Crack-Tool.git
rfl
```

---

## Features

- Interactive numbered menu + text commands
- Hash format identification (heuristic)
- **Advanced Password Analyzer**
  - Length & complexity scoring
  - Detection of sequential, keyboard-walk, repeated and common-word patterns
  - Estimated offline crack time
  - Automatic strong password suggestion
- Offline wordlist auditing (MD5, SHA-1/256/512, bcrypt, Argon2, RFL PBKDF2)
- Multiple hashes from a text file
- Wordlist statistics
- JSON / TXT audit reports
- Cool hacker-style loading animations
- Midnight Cyan terminal theme

## Supported audit formats

- MD5
- SHA-1
- SHA-256
- SHA-512
- bcrypt
- Argon2
- RFL PBKDF2-SHA256 format: `pbkdf2_sha256$ITERATIONS$SALT$HEX_DIGEST`

## Run without installing (from source)

```bash
git clone https://github.com/rafaell8866/RFL-Crack-Tool.git
cd RFL-Crack-Tool
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python rfl.py
```

## Main menu

| # | Command   | Feature              |
|---|-----------|----------------------|
| 1 | identify  | Hash Identifier      |
| 2 | analyze   | Password Analyzer    |
| 3 | audit     | Offline Hash Audit   |
| 4 | wordlist  | Wordlist Analyzer    |
| 5 | reports   | View Reports         |
| 6 | system    | System Information   |
| 0 | exit      | Exit                 |

You can type either the number or the command name. Type `help` for the full list.

## Command examples

```text
identify 5f4dcc3b5aa765d61d8327deb882cf99
analyze
audit
audit --hash 5f4dcc3b5aa765d61d8327deb882cf99 --wordlist wordlist.txt
audit --hash-file demo_hashes.txt --wordlist demo_wordlist.txt
wordlist rockyou.txt
```

## Quick demo

```text
audit --hash-file demo_hashes.txt --wordlist demo_wordlist.txt
```

## Important notes

- Everything runs **locally and offline**. No network requests.
- Only audit hashes you own or are explicitly authorized to test.
- A hash is never “decrypted”. The tool tests candidate passwords from a wordlist.
- Password strength scores and crack-time estimates are approximate.

## License

MIT
