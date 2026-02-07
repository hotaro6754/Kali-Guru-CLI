import random
import time
from rich.console import Console
from rich.panel import Panel
from rich.text import Text
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TimeElapsedColumn
from rich.live import Live
from rich.markdown import Markdown

console = Console()

# Colors
KALI_BLUE = "bold #007bff"
SUCCESS = "bold green"
WARNING = "bold yellow"
ERROR = "bold red"
MENTOR = "bold cyan"

KALI_ASCII = """
[bold #007bff]
 ██╗  ██╗ █████╗ ██╗     ██╗ ██████╗ ██╗   ██╗██████╗ ██╗   ██╗
 ██║ ██╔╝██╔══██╗██║     ██║██╔════╝ ██║   ██║██╔══██╗██║   ██║
 █████╔╝ ███████║██║     ██║██║  ███╗██║   ██║██████╔╝██║   ██║
 ██╔═██╗ ██╔══██╗██║     ██║██║   ██║██║   ██║██╔══██╗██║   ██║
 ██║  ██╗██║  ██║███████╗██║╚██████╔╝╚██████╔╝██║  ██║╚██████╔╝
 ╚═╝  ╚═╝╚═╝  ╚═╝╚══════╝╚═╝ ╚═════╝  ╚═════╝ ╚═╝  ╚═╝ ╚═════╝
[/]
[italic white]       — Your Ethical Kali Linux Mentor for Authorized Labs —[/]
"""

JOKES = [
    "Enumeration beats automation — every time.",
    "Write notes now, thank yourself later.",
    "If it works, document it.",
    "A shell in the hand is worth two in the netmask.",
    "Don't pray for easier machines, pray for better enumeration.",
    "The 'Try Harder' spirit isn't just a slogan, it's a way of life.",
    "Metasploit is cool, but have you tried Netcat?",
    "Recon is 90% of the battle. The other 10% is explaining why you took so long.",
    "Pwn first, questions later... in authorized labs only.",
    "Your brain is the most powerful tool in your arsenal."
]

def print_banner():
    console.clear()
    console.print(KALI_ASCII)

def print_header(title):
    console.print(Panel(Text(title, style=KALI_BLUE), border_style=KALI_BLUE))

def print_success(message):
    console.print(f"[{SUCCESS}][+][/] {message}")

def print_warning(message):
    console.print(f"[{WARNING}][!][/] {message}")

def print_error(message):
    console.print(f"[{ERROR}][X][/] {message}")

def print_info(message):
    console.print(f"[bold blue][*][/] {message}")

def loading_screen(task_description, duration=3):
    with Progress(
        SpinnerColumn(),
        TextColumn("[progress.description]{task.description}"),
        BarColumn(),
        TextColumn("[progress.percentage]{task.percentage:>3.0f}%"),
        TimeElapsedColumn(),
        console=console
    ) as progress:
        task = progress.add_task(f"[cyan]{task_description}...", total=100)

        start_time = time.time()
        while not progress.finished:
            elapsed = time.time() - start_time
            if elapsed >= duration:
                progress.update(task, completed=100)
                break

            # Update progress
            progress.update(task, advance=random.uniform(0.5, 2))

            # Periodically print a joke
            if random.random() < 0.05:
                progress.console.print(f"[italic grey50]{random.choice(JOKES)}[/]")

            time.sleep(0.1)

def print_markdown(content):
    console.print(Markdown(content))

def clear_screen():
    console.clear()
