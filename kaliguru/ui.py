from rich.console import Console
from rich.theme import Theme
from rich.panel import Panel
from rich.text import Text
import os

# Define Kali theme
KALI_BLUE = "#007fff"
SUCCESS_GREEN = "#00ff00"
WARNING_YELLOW = "#ffff00"
REFUSAL_RED = "#ff0000"

theme = Theme({
    "header": f"bold {KALI_BLUE}",
    "success": f"bold {SUCCESS_GREEN}",
    "warning": f"bold {WARNING_YELLOW}",
    "refusal": f"bold {REFUSAL_RED}",
    "normal": "white",
    "mentor": "italic cyan",
})

console = Console(theme=theme)

ASCII_BANNER = """
[header]
  _  __     _ _  ____
 | |/ /__ _| (_)/ ___| _   _ _ __ _   _
 | ' // _` | | | |  _ | | | | '__| | | |
 | . \\ (_| | | | |_| || |_| | |  | |_| |
 |_|\\_\\__,_|_|_|\\____| \\__,_|_|   \\__,_|
[/header]
"""

TAGLINE = "KaliGuru — Your Ethical Kali Linux Mentor for Authorized Labs"

def clear_terminal():
    os.system('cls' if os.name == 'nt' else 'clear')

def show_banner():
    clear_terminal()
    console.print(ASCII_BANNER)
    console.print(f"[header]{TAGLINE}[/header]")
    console.print("-" * 60)

def print_success(message):
    console.print(f"[success][+][/success] {message}")

def print_warning(message):
    console.print(f"[warning][!][/warning] {message}")

def print_refusal(message):
    console.print(f"[refusal][X][/refusal] {message}")

def print_mentor(message):
    console.print(f"\n[mentor]KaliGuru:[/mentor] {message}")

def print_header(message):
    console.print(f"\n[header]{message}[/header]")

def print_step(step, message):
    console.print(f"[header][Phase {step}][/header] {message}")
