"""Hacker-style loading & progress animations for RFL Crack Tool."""

import random
import time
import threading
from collections import deque

from rich.live import Live
from rich.panel import Panel
from rich.text import Text
from rich.console import Group
from rich.align import Align
from rich.progress import Progress, SpinnerColumn, BarColumn, TextColumn, TimeElapsedColumn

from rfl_tool.interface.banner import console, CYAN, ICE, MUTED

# ── Shared constants ──────────────────────────────────────────────────────────
ROWS, COLS = 3, 5
TOTAL_SQUARES = ROWS * COLS
MIN_DURATION = 2.2
CYCLE_DURATION = 1.8
REFRESH_RATE = 18

MATRIX_CHARS = "01アイウエオカキクケコサシスセソタチツテトナニヌネノハヒフヘホマミムメモヤユヨラリルレロワヲン░▒▓█▄▀■□▪▫"


# ── Grid helpers (used by audit) ──────────────────────────────────────────────
def create_grid(filled, order):
    active = set(order[:filled])
    lines = []
    for row in range(ROWS):
        line = Text()
        for col in range(COLS):
            index = row * COLS + col
            line.append("██", style=f"bold {CYAN if index in active else '#29434A'}")
        lines.append(line)

    grid = Text()
    for index, line in enumerate(lines):
        grid.append_text(line)
        if index != len(lines) - 1:
            grid.append("\n")
    return grid


def create_audit_display(filled, order, recent, tested, elapsed):
    status = Text()
    status.append("ENGINE ", style=MUTED)
    status.append("RUNNING", style=f"bold {CYAN}")
    status.append("   |   TESTED ", style=MUTED)
    status.append(f"{tested:,}", style=f"bold {ICE}")
    status.append("   |   TIME ", style=MUTED)
    status.append(f"{elapsed:.1f}s", style=f"bold {ICE}")

    recent_line = Text()
    recent_line.append("RECENT  ", style=f"bold {ICE}")
    if recent:
        recent_line.append("  |  ".join(item[:22] for item in recent), style="white")
    else:
        recent_line.append("Waiting for local candidates...", style=MUTED)

    content = Group(
        Align.center(create_grid(filled, order)),
        status,
        recent_line,
    )
    return Panel(
        content,
        title=f"[bold {CYAN}]RFL AUDIT ENGINE[/]",
        border_style=CYAN,
        padding=(0, 1),
        width=min(68, console.width),
        expand=False,
    )


def run_animation(process_candidates):
    """Original audit animation – keeps live candidate feed."""
    lock = threading.Lock()
    recent = deque(maxlen=2)
    state = {"done": False, "error": None, "tested": 0}

    def worker():
        try:
            for tested, candidate in process_candidates["iterator"]:
                with lock:
                    state["tested"] = tested
                    recent.append(candidate)
        except Exception as error:
            with lock:
                state["error"] = error
        finally:
            with lock:
                state["done"] = True

    thread = threading.Thread(target=worker, daemon=True)
    start = time.monotonic()
    thread.start()

    with Live(console=console, refresh_per_second=REFRESH_RATE, transient=True) as live:
        while True:
            elapsed = time.monotonic() - start
            with lock:
                done = state["done"]
                tested = state["tested"]
                recent_copy = list(recent)

            cycle_position = elapsed % CYCLE_DURATION
            filled = min(TOTAL_SQUARES, int(cycle_position / CYCLE_DURATION * TOTAL_SQUARES))
            cycle_number = int(elapsed / CYCLE_DURATION)
            order = random.Random(cycle_number).sample(range(TOTAL_SQUARES), TOTAL_SQUARES)

            if done and elapsed >= MIN_DURATION and cycle_position < 0.05:
                live.update(create_audit_display(TOTAL_SQUARES, order, recent_copy, tested, elapsed))
                break

            live.update(create_audit_display(filled, order, recent_copy, tested, elapsed))
            time.sleep(1 / REFRESH_RATE)

    thread.join()
    if state["error"]:
        raise state["error"]
    return state


# ── Hacker Matrix / Scan loader (general purpose) ─────────────────────────────
def _matrix_line(width: int = 52) -> Text:
    line = Text()
    for _ in range(width):
        ch = random.choice(MATRIX_CHARS)
        style = random.choice([CYAN, ICE, MUTED, "#1a6b66", "#0d3d3a"])
        line.append(ch, style=style)
    return line


def _scan_bar(progress: float, width: int = 40) -> Text:
    filled = int(progress * width)
    bar = Text()
    for i in range(width):
        if i < filled:
            bar.append("█", style=f"bold {CYAN}")
        elif i == filled:
            bar.append("▓", style=ICE)
        else:
            bar.append("░", style="#29434A")
    return bar


def _build_loader_frame(title: str, status: str, elapsed: float, progress: float | None = None):
    """Build one frame of the hacker loader."""
    lines = []

    # Matrix rain top
    lines.append(_matrix_line(48))
    lines.append(_matrix_line(48))

    # Status line
    status_line = Text()
    status_line.append("  ▸ ", style=CYAN)
    status_line.append(status, style=f"bold {ICE}")
    status_line.append(f"   [{elapsed:.1f}s]", style=MUTED)
    lines.append(status_line)

    # Optional progress bar
    if progress is not None:
        bar_line = Text("  ")
        bar_line.append_text(_scan_bar(progress))
        bar_line.append(f"  {int(progress * 100):3d}%", style=ICE)
        lines.append(bar_line)
    else:
        # Spinner-like binary pulse
        pulse = "".join(random.choice("01") for _ in range(24))
        pulse_line = Text("  ")
        pulse_line.append(pulse, style=CYAN)
        lines.append(pulse_line)

    # Matrix rain bottom
    lines.append(_matrix_line(48))

    content = Group(*[Align.center(l) if isinstance(l, Text) else l for l in lines])
    return Panel(
        content,
        title=f"[bold {CYAN}]{title}[/]",
        border_style=CYAN,
        padding=(0, 1),
        width=min(64, console.width),
        expand=False,
    )


def run_hacker_loader(task_callable, title="RFL ENGINE", status_messages=None, min_duration=1.8):
    """
    Run any callable in a background thread while showing a cool hacker-style loader.
    Returns the result of task_callable (or raises if it failed).
    """
    if status_messages is None:
        status_messages = [
            "INITIALIZING MODULES...",
            "SCANNING DATA STREAM...",
            "PARSING STRUCTURE...",
            "COMPUTING METRICS...",
            "FINALIZING RESULTS...",
        ]

    lock = threading.Lock()
    state = {"done": False, "error": None, "result": None}

    def worker():
        try:
            result = task_callable()
            with lock:
                state["result"] = result
        except Exception as error:
            with lock:
                state["error"] = error
        finally:
            with lock:
                state["done"] = True

    thread = threading.Thread(target=worker, daemon=True)
    start = time.monotonic()
    thread.start()

    msg_idx = 0
    last_msg_change = start

    with Live(console=console, refresh_per_second=REFRESH_RATE, transient=True) as live:
        while True:
            elapsed = time.monotonic() - start
            with lock:
                done = state["done"]

            # Cycle status messages
            if elapsed - (last_msg_change - start) > 0.7:
                msg_idx = (msg_idx + 1) % len(status_messages)
                last_msg_change = time.monotonic()

            # Fake progress that eases toward 100% but never finishes until done
            if done:
                progress = 1.0
            else:
                # asymptotic approach
                progress = min(0.92, 1 - (1 / (1 + elapsed * 1.4)))

            frame = _build_loader_frame(
                title=title,
                status=status_messages[msg_idx],
                elapsed=elapsed,
                progress=progress,
            )
            live.update(frame)

            if done and elapsed >= min_duration:
                # Final full frame
                live.update(_build_loader_frame(title, "COMPLETE", elapsed, 1.0))
                time.sleep(0.25)
                break

            time.sleep(1 / REFRESH_RATE)

    thread.join()
    if state["error"]:
        raise state["error"]
    return state["result"]


def run_short_loader(title="PROCESSING", duration=1.1):
    """Quick visual loader for instant operations (gives hacker feel)."""
    messages = [
        "ACCESSING MODULE...",
        "DECRYPTING BUFFER...",
        "VALIDATING INPUT...",
        "READY.",
    ]
    start = time.monotonic()
    msg_idx = 0

    with Live(console=console, refresh_per_second=REFRESH_RATE, transient=True) as live:
        while True:
            elapsed = time.monotonic() - start
            if elapsed - msg_idx * 0.28 > 0.28:
                msg_idx = min(msg_idx + 1, len(messages) - 1)

            progress = min(1.0, elapsed / duration)
            live.update(_build_loader_frame(title, messages[msg_idx], elapsed, progress))

            if elapsed >= duration:
                live.update(_build_loader_frame(title, "COMPLETE", elapsed, 1.0))
                time.sleep(0.15)
                break
            time.sleep(1 / REFRESH_RATE)
