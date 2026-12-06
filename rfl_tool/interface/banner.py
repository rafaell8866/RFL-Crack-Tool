from rich.console import Console, Group
from rich.panel import Panel
from rich.align import Align
from rich.text import Text

try:
    from pyfiglet import Figlet
except ImportError:
    Figlet = None

console = Console()

CYAN = "#48D9D0"
ICE = "#B8F3F0"
MUTED = "#78949B"


def show_banner():
    if Figlet is not None:
        logo_text = Figlet(font="slant", width=90).renderText("RFL")
    else:
        logo_text = "R F L\n"
    logo = Text(logo_text, style=f"bold {CYAN}")
    subtitle = Text("RFL CRACK TOOL  |  OFFLINE SECURITY LAB", style=f"bold {ICE}")
    content = Group(Align.center(logo), Align.center(subtitle))
    console.print(Panel(
        content,
        border_style=CYAN,
        padding=(1, 2),
        title=f"[bold {ICE}]RFL CRACK TOOL[/]",
        subtitle=f"[{MUTED}]VERSION 1.0.0[/]",
    ))
    console.print(Align.center(
        f"[{CYAN}]●[/] [{ICE}]ENGINE READY[/]   "
        f"[{CYAN}]●[/] [{ICE}]LOCAL AUDIT MODE[/]"
    ))
    console.print()
