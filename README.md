# RFL Crack Tool

**RFL Crack Tool** is an offline password security and hash auditing toolkit featuring an interactive hacker-style terminal interface.

Designed for password analysis, hash identification, and authorized offline security auditing.

## Installation

### Option 1 — Install with pip (Recommended)

```bash
pip install git+https://github.com/rafaell8866/RFL-Crack-Tool.git
```

After installation, launch the tool:

```bash
rfl
```

### Option 2 — Install with pipx

For an isolated installation:

```bash
pipx install git+https://github.com/rafaell8866/RFL-Crack-Tool.git
```

Launch:

```bash
rfl
```

## Features

- Interactive terminal interface
- Numbered menu and text-based commands
- Heuristic hash format identification
- Advanced Password Analyzer
  - Password length and complexity scoring
  - Sequential pattern detection
  - Keyboard-walk detection
  - Repeated character detection
  - Common-word pattern detection
  - Estimated offline cracking time
  - Automatic strong password suggestions
- Offline wordlist-based hash auditing
- Multiple hash auditing from text files
- Wordlist statistics and analysis
- JSON and TXT audit reports
- Terminal loading animations
- Midnight Cyan terminal theme

## Supported Hash Formats

| Algorithm | Support |
|---|---|
| MD5 | Yes |
| SHA-1 | Yes |
| SHA-256 | Yes |
| SHA-512 | Yes |
| bcrypt | Yes |
| Argon2 | Yes |
| RFL PBKDF2-SHA256 | Yes |

### RFL PBKDF2 Format

```text
pbkdf2_sha256$ITERATIONS$SALT$HEX_DIGEST
```

## Run from Source

Clone the repository:

```bash
git clone https://github.com/rafaell8866/RFL-Crack-Tool.git
```

Enter the project directory:

```bash
cd RFL-Crack-Tool
```

Create a virtual environment:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the application:

```bash
python rfl.py
```

## Main Menu

| # | Command | Description |
|---|---|---|
| 1 | `identify` | Hash Identifier |
| 2 | `analyze` | Password Analyzer |
| 3 | `audit` | Offline Hash Audit |
| 4 | `wordlist` | Wordlist Analyzer |
| 5 | `reports` | View Reports |
| 6 | `system` | System Information |
| 0 | `exit` | Exit Application |

You can use either the menu number or the command name.

Type `help` to display available commands.

## Command Examples

Identify a hash:

```bash
identify 5f4dcc3b5aa765d61d8327deb882cf99
```

Launch the password analyzer:

```bash
analyze
```

Start an offline hash audit:

```bash
audit
```

Audit a single hash:

```bash
audit --hash 5f4dcc3b5aa765d61d8327deb882cf99 --wordlist wordlist.txt
```

Audit multiple hashes:

```bash
audit --hash-file demo_hashes.txt --wordlist demo_wordlist.txt
```

Analyze a wordlist:

```bash
wordlist rockyou.txt
```

## Quick Demo

Run the following command to test the application using the included demonstration files:

```bash
audit --hash-file demo_hashes.txt --wordlist demo_wordlist.txt
```

## Security & Privacy

- Normal application operations are performed locally and offline.
- No network requests are required during normal auditing.
- Only audit passwords and hashes that you own or have explicit permission to test.
- Hashes are not decrypted. The tool compares candidate passwords against stored hash values.
- Password strength scores and cracking-time estimates are approximate.
- Audit reports may contain sensitive information. Do not publish reports containing real passwords or private hashes.

## Legal Disclaimer

RFL Crack Tool is intended for educational purposes, password security assessment, and authorized security auditing.

The developer is not responsible for unauthorized use or any damage resulting from misuse of this software.

By using this tool, you agree to use it responsibly and only on systems and data you are authorized to test.

## License

This project is licensed under the MIT License.
