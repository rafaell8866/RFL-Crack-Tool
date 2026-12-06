#!/usr/bin/env python3
"""RFL Crack Tool - Offline password security & hash auditing toolkit."""

import argparse
import getpass
import platform
import shlex
import sys
from pathlib import Path

from rich import box
from rich.panel import Panel
from rich.table import Table

from rfl_tool.interface.banner import show_banner, console, CYAN, ICE, MUTED
from rfl_tool.interface.animations import run_animation, run_hacker_loader, run_short_loader
from rfl_tool.core.hash_identifier import identify_hash
from rfl_tool.core.password_analyzer import analyze_password
from rfl_tool.core.hash_engine import load_hashes, count_candidates, candidate_iterator
from rfl_tool.core.wordlist_analyzer import analyze_wordlist
from rfl_tool.core.reporting import save_report

VERSION = "1.0.0"


def note(message):
    console.print(f"[{MUTED}]{message}[/]")


def pause():
    console.input(f"\n[{CYAN}]Press Enter to return to the main menu...[/]")


def show_menu():
    table = Table(
        box=box.ROUNDED,
        border_style=CYAN,
        show_header=True,
        padding=(0, 1),
        expand=True,
    )
    table.add_column("#", style=f"bold {CYAN}", width=4, justify="center")
    table.add_column("Command", style=f"bold {ICE}", width=12)
    table.add_column("Feature", style="bold white", width=20)
    table.add_column("Description", style="white")

    rows = [
        ("1", "identify", "Hash Identifier", "Identify the likely hash format and its limitations."),
        ("2", "analyze", "Password Analyzer", "Advanced strength analysis, patterns & crack-time estimate."),
        ("3", "audit", "Offline Hash Audit", "Compare authorized hashes against a local wordlist."),
        ("4", "wordlist", "Wordlist Analyzer", "Count entries, duplicates, blank lines and lengths."),
        ("5", "reports", "View Reports", "Open the latest audit report or export it as TXT."),
        ("6", "system", "System Information", "View Python, OS and RFL tool details."),
        ("0", "exit", "Exit", "Close RFL Crack Tool."),
    ]
    for row in rows:
        table.add_row(*row)

    console.print(Panel(
        table,
        title=f"[bold {ICE}]MAIN MENU[/]",
        border_style=CYAN,
        padding=(1, 1),
    ))
    note("TIP: Type a number or a command name. Use 'help' for full list, 'exit' to quit.")


def identify_mode(value=None):
    if not value:
        value = console.input(f"\n[{CYAN}]Enter a hash: [/]").strip()
    if not value:
        note("No input was provided.")
        return

    run_short_loader(title="HASH IDENTIFIER", duration=1.0)
    result = identify_hash(value)
    console.print(Panel(
        f"[bold {ICE}]{result}[/]\n\n"
        "Identification is based on format and length. Different algorithms can share "
        "the same digest length, so this result is a guess, not proof.",
        title="HASH IDENTIFICATION",
        border_style=CYAN,
    ))


def analyze_mode():
    password = getpass.getpass("\nEnter a password (input will be hidden): ")

    def _task():
        return analyze_password(password)

    try:
        result = run_hacker_loader(
            _task,
            title="PASSWORD ANALYSIS",
            status_messages=[
                "LOADING ENTROPY ENGINE...",
                "SCANNING CHARACTER SETS...",
                "DETECTING WEAK PATTERNS...",
                "ESTIMATING CRACK TIME...",
                "GENERATING SUGGESTION...",
            ],
            min_duration=1.6,
        )
    except Exception as error:
        console.print(Panel(str(error), title="ANALYZER ERROR", border_style="red"))
        return

    # Main metrics table
    table = Table(title="PASSWORD ANALYSIS", border_style=CYAN, box=box.ROUNDED)
    table.add_column("Metric", style=f"bold {ICE}")
    table.add_column("Result", style="white")
    table.add_row("Strength", f"[bold]{result['level']}[/]")
    table.add_row("Score", f"{result['score']}/100")
    table.add_row("Length", str(result["length"]))
    table.add_row("Charset size", str(result["charset_size"]))
    table.add_row("Estimated entropy", f"{result['entropy']} bits")
    table.add_row("Offline crack time*", result["crack_time"])
    console.print(table)
    note("* Rough estimate assuming ~10 billion guesses/sec (modern GPU). Real time varies.")

    # Detected patterns
    if result["patterns"]:
        console.print(f"\n[bold {CYAN}]Detected patterns / weaknesses:[/]")
        for item in result["patterns"]:
            console.print(f"  [yellow]•[/] {item}")
    else:
        console.print(f"\n[{ICE}]No obvious weak patterns detected.[/]")

    # Improvement suggestions
    console.print(f"\n[bold {CYAN}]Suggestions:[/]")
    for item in result["feedback"]:
        console.print(f"  [{CYAN}]›[/] {item}")

    # Strong password suggestion
    console.print(Panel(
        f"[bold {ICE}]{result['suggestion']}[/]",
        title="SUGGESTED STRONG PASSWORD",
        border_style=CYAN,
        subtitle="[dim]Generated locally – copy if useful[/]",
    ))
    note("This score is an estimate, not a guarantee. Length and genuine randomness matter most.")


def ask_path(prompt, default=None):
    hint = f" [dim](default: {default})[/]" if default else ""
    value = console.input(f"\n[{CYAN}]{prompt}{hint}: [/]").strip().strip('"')
    return value or default


def audit_mode(hash_value=None, hash_file=None, wordlist=None):
    if not hash_value and not hash_file:
        console.print(f"\n[{ICE}]Choose the hash source:[/]")
        console.print("[1] Enter one hash\n[2] Load a file containing multiple hashes")
        source = console.input(f"[{CYAN}]Selection (1/2): [/]").strip()
        if source == "1":
            hash_value = console.input(f"[{CYAN}]Hash: [/]").strip()
        elif source == "2":
            hash_file = ask_path("Path to the hash file")
        else:
            note("Invalid selection. Returning to the menu.")
            return

    if not wordlist:
        wordlist = ask_path("Path to the wordlist", "wordlist.txt")

    def _prepare():
        targets = load_hashes(single_hash=hash_value, hash_file=hash_file)
        total = count_candidates(wordlist)
        return targets, total

    try:
        targets, total = run_hacker_loader(
            _prepare,
            title="AUDIT PREPARE",
            status_messages=[
                "LOADING TARGET HASHES...",
                "INDEXING WORDLIST...",
                "VALIDATING FORMATS...",
                "ENGINE ARMED...",
            ],
            min_duration=1.5,
        )
    except (OSError, ValueError) as error:
        console.print(Panel(str(error), title="INPUT ERROR", border_style="yellow"))
        return

    if total == 0:
        note("The selected wordlist is empty.")
        return

    console.print(
        f"\n[{CYAN}]Hashes:[/] {len(targets)}    "
        f"[{CYAN}]Wordlist candidates:[/] {total:,}"
    )
    note("This operation runs locally and offline. Only test hashes you are authorized to audit.")

    found = {}
    stats = {"tested": 0}
    iterator = candidate_iterator(wordlist, targets, found, stats)
    try:
        run_animation({"total": total, "iterator": iterator})
    except Exception as error:
        console.print(Panel(str(error), title="AUDIT ENGINE ERROR", border_style="red"))
        return

    table = Table(title="RFL AUDIT RESULTS", border_style=CYAN, box=box.ROUNDED)
    table.add_column("Hash", style=MUTED, overflow="fold")
    table.add_column("Algorithm", style=ICE)
    table.add_column("Result", style="white")
    for digest in targets:
        result = f"[bold green]{found[digest]}[/]" if digest in found else "Not found in wordlist"
        table.add_row(digest, identify_hash(digest), result)
    console.print(table)
    console.print(
        f"\n[{CYAN}]Candidates tested:[/] {stats['tested']} / {total}    "
        f"[{CYAN}]Matches:[/] {len(found)}"
    )

    report_data = {
        "tool": "RFL Crack Tool",
        "version": VERSION,
        "operation": "offline_hash_audit",
        "wordlist": str(wordlist),
        "hash_count": len(targets),
        "tested_candidates": stats["tested"],
        "found_count": len(found),
        "results": [
            {
                "hash": digest,
                "algorithm_guess": identify_hash(digest),
                "matched": digest in found,
                "password": found.get(digest),
            }
            for digest in targets
        ],
    }
    try:
        report_path = save_report(report_data, "json")
        note(f"JSON report saved to: {report_path}")
    except OSError as error:
        note(f"Could not save the report: {error}")


def wordlist_mode(path=None):
    path = path or ask_path("Path to the wordlist", "wordlist.txt")

    def _task():
        return analyze_wordlist(path)

    try:
        result = run_hacker_loader(
            _task,
            title="WORDLIST SCANNER",
            status_messages=[
                "OPENING DATA STREAM...",
                "INDEXING ENTRIES...",
                "DETECTING DUPLICATES...",
                "CALCULATING LENGTH STATS...",
                "COMPILING REPORT...",
            ],
            min_duration=1.8,
        )
    except OSError as error:
        console.print(f"[yellow]Could not open the file: {error}[/]")
        return
    except Exception as error:
        console.print(Panel(str(error), title="WORDLIST ERROR", border_style="red"))
        return

    table = Table(title="WORDLIST OVERVIEW", border_style=CYAN, box=box.ROUNDED)
    table.add_column("Metric", style=f"bold {ICE}")
    table.add_column("Value", style="white")
    labels = {
        "entries": "Non-empty entries",
        "unique": "Unique entries",
        "duplicates": "Duplicate entries",
        "empty_lines": "Blank lines",
        "min_length": "Shortest entry",
        "max_length": "Longest entry",
        "average_length": "Average length",
    }
    for key, label in labels.items():
        table.add_row(label, str(result[key]))
    console.print(table)


def reports_mode():
    folder = Path("reports")
    files = sorted(
        folder.glob("rfl_report_*.json"),
        key=lambda path: path.stat().st_mtime,
        reverse=True,
    ) if folder.exists() else []
    if not files:
        note("No reports found yet. Run an Offline Hash Audit to create a report.")
        return

    latest = files[0]
    import json

    def _task():
        return json.loads(latest.read_text(encoding="utf-8"))

    try:
        data = run_hacker_loader(
            _task,
            title="REPORT LOADER",
            status_messages=[
                "LOCATING REPORT FILES...",
                "DECRYPTING JSON STREAM...",
                "PARSING AUDIT DATA...",
                "READY.",
            ],
            min_duration=1.3,
        )
    except (OSError, json.JSONDecodeError) as error:
        note(f"Could not read the report: {error}")
        return

    console.print(Panel(
        f"[bold {ICE}]File:[/] {latest}\n"
        f"[bold {ICE}]Operation:[/] {data.get('operation', '-')}\n"
        f"[bold {ICE}]Hashes:[/] {data.get('hash_count', '-')}\n"
        f"[bold {ICE}]Candidates tested:[/] {data.get('tested_candidates', '-')}\n"
        f"[bold {ICE}]Matches:[/] {data.get('found_count', '-')}",
        title="LATEST REPORT",
        border_style=CYAN,
    ))
    choice = console.input(f"[{CYAN}]Also export this report as TXT? (y/n): [/]").strip().lower()
    if choice == "y":
        try:
            path = save_report(data, "txt")
            note(f"Text report saved to: {path}")
        except OSError as error:
            note(f"Could not save the report: {error}")


def system_mode():
    run_short_loader(title="SYSTEM PROBE", duration=0.9)
    table = Table(title="SYSTEM INFORMATION", border_style=CYAN, box=box.ROUNDED)
    table.add_column("Item", style=f"bold {ICE}")
    table.add_column("Value", style="white")
    table.add_row("RFL version", VERSION)
    table.add_row("Operating system", platform.platform())
    table.add_row("Python", sys.version.split()[0])
    table.add_row("Architecture", platform.machine())
    table.add_row("Mode", "Offline / Local files")
    console.print(table)


def show_help():
    help_text = (
        f"[bold {CYAN}]AVAILABLE COMMANDS[/]\n"
        "[bold]help[/]                                  Show this help page\n"
        "[bold]menu[/]                                  Show the main menu\n"
        "[bold]identify HASH[/]                         Identify a likely hash format\n"
        "[bold]analyze[/]                               Advanced password strength analysis\n"
        "[bold]audit[/]                                 Start the guided offline audit\n"
        "[bold]audit --hash HASH --wordlist FILE[/]     Audit one hash\n"
        "[bold]audit --hash-file FILE --wordlist FILE[/] Audit multiple hashes\n"
        "[bold]wordlist[/]                              Analyze a wordlist file\n"
        "[bold]reports[/]                               View saved reports\n"
        "[bold]system[/]                                Show system information\n"
        "[bold]clear[/]                                 Clear the terminal\n"
        "[bold]exit[/]                                  Close RFL Crack Tool\n\n"
        "[dim]Supported audit formats: MD5, SHA-1, SHA-256, SHA-512, bcrypt, Argon2, "
        "and RFL PBKDF2-SHA256 format. Plain hexadecimal hashes are identified "
        "heuristically by length; identification is not definitive.[/dim]"
    )
    console.print(Panel(help_text, title="QUICK HELP", border_style=CYAN))


def execute_command(command):
    if not command.strip():
        return True
    try:
        parts = shlex.split(command)
    except ValueError as error:
        note(f"Could not parse that command: {error}")
        return True

    action = parts[0].lower()
    if action in ("help", "-h", "--help"):
        show_help()
    elif action in ("menu", "home"):
        show_menu()
    elif action == "identify":
        identify_mode(parts[1] if len(parts) > 1 else None)
    elif action == "analyze":
        analyze_mode()
    elif action == "audit":
        parser = argparse.ArgumentParser(prog="audit", add_help=False)
        source = parser.add_mutually_exclusive_group()
        source.add_argument("--hash")
        source.add_argument("--hash-file")
        parser.add_argument("--wordlist")
        try:
            args = parser.parse_args(parts[1:])
            audit_mode(args.hash, args.hash_file, args.wordlist)
        except SystemExit:
            note("Example: audit --hash HASH --wordlist wordlist.txt")
    elif action == "wordlist":
        wordlist_mode(parts[1] if len(parts) > 1 else None)
    elif action in ("reports", "report"):
        reports_mode()
    elif action == "system":
        system_mode()
    elif action == "clear":
        console.clear()
        show_banner()
        show_menu()
    elif action in ("exit", "quit", "0"):
        console.print(f"[{CYAN}]RFL session closed. See you next time.[/]")
        return False
    else:
        note(f"Unknown command: '{action}'. Type 'help' to see available commands.")
    return True


def interactive_console():
    show_banner()
    console.print(f"[{ICE}]Welcome! Choose an option from the menu below.[/]")
    show_menu()
    while True:
        try:
            command = console.input(f"\n[bold {CYAN}]RFL[/] [white]›[/] ").strip()
            if command == "0":
                break
            if command in {"1", "2", "3", "4", "5", "6"}:
                if command == "1":
                    identify_mode()
                elif command == "2":
                    analyze_mode()
                elif command == "3":
                    audit_mode()
                elif command == "4":
                    wordlist_mode()
                elif command == "5":
                    reports_mode()
                elif command == "6":
                    system_mode()
            elif not execute_command(command):
                break
        except KeyboardInterrupt:
            console.print(f"\n[{MUTED}]Operation cancelled. Type 'exit' to close RFL.[/]")
        except EOFError:
            break
        except Exception as error:
            console.print(Panel(str(error), title="UNEXPECTED ERROR", border_style="red"))


def main():
    if len(sys.argv) > 1:
        execute_command(" ".join(shlex.quote(arg) for arg in sys.argv[1:]))
    else:
        interactive_console()


if __name__ == "__main__":
    main()
