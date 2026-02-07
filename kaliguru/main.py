import typer
from .ui import print_banner, print_header, print_error, print_success, console, clear_screen
from .mentor import chat_stream
from .database import init_db, get_profile
from .config import set_api_key, get_api_key
from .assessment import run_assessment
from .roadmap import generate_roadmap
from .profile import show_profile, edit_profile
from .export import export_roadmap

app = typer.Typer(help="KaliGuru — Your Ethical Kali Linux Mentor for Authorized Labs")

@app.command()
def chat():
    """Start a conversation with KaliGuru."""
    print_banner()
    api_key = get_api_key()
    if not api_key:
        print_error("Groq API Key not found. Run 'kaliguru config' first.")
        return

    profile = get_profile()
    console.print("[bold cyan]KaliGuru:[/] Hi! I’m KaliGuru — your ethical Kali Linux mentor for authorized labs only.")
    console.print("Everything we discuss is strictly for TryHackMe, HTB, VulnHub, self-owned labs, etc.")
    console.print("Which lab, machine, or topic are you working on right now? 😎\n")

    while True:
        user_input = console.input("[bold green]YOU: [/]")
        if user_input.lower() in ["exit", "quit", "bye"]:
            console.print("[bold cyan]KaliGuru:[/] Keep trying harder. See you in the labs!")
            break

        console.print("[bold cyan]KaliGuru: [/]", end="")
        for chunk in chat_stream(user_input, profile):
            console.print(chunk, end="")
        console.print("\n")

@app.command()
def assess():
    """Start a skill assessment."""
    print_banner()
    run_assessment()

@app.command(name="roadmap")
def roadmap_cmd(certification: str = "OSCP"):
    """Generate a learning roadmap for a specific certification."""
    print_banner()
    generate_roadmap(certification)

@app.command()
def profile(
    name: str = typer.Option(None, "--name", help="Update your name"),
    skill: str = typer.Option(None, "--skill", help="Update your skill level (Beginner/Intermediate/Advanced)"),
    goal: str = typer.Option(None, "--goal", help="Update your certification goal")
):
    """View or update your student profile."""
    print_banner()
    if name or skill or goal:
        edit_profile(name, skill, goal)
    else:
        show_profile()

@app.command()
def export(
    cert: str = typer.Option(None, "--cert", help="Certification roadmap to export"),
    format: str = typer.Option("pdf", "--format", help="Format: pdf or markdown")
):
    """Export your latest roadmap."""
    print_banner()
    export_roadmap(cert, format)

@app.command()
def config(key: str = typer.Argument(..., help="Your Groq API Key")):
    """Configure your Groq API Key."""
    set_api_key(key)
    print_success("Groq API Key saved successfully.")

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        print_banner()
        console.print("Use --help to see available commands.")

if __name__ == "__main__":
    init_db()
    app()
