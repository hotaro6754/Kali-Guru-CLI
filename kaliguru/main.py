import typer
from rich.console import Console
from kaliguru.ui import show_banner, print_mentor, print_header, print_warning
from kaliguru.mentor import Mentor
from kaliguru.assessment import Assessment
from kaliguru.roadmap import RoadmapGenerator
from kaliguru.database import init_db, get_profile
from kaliguru.profile import show_profile
from kaliguru.export import export_roadmap
from kaliguru.config import set_config, get_api_key

app = typer.Typer()
console = Console()

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        show_banner()
        console.print("[bold blue]Welcome to KaliGuru![/bold blue]")
        console.print("Run `kaliguru --help` to see available commands.")

@app.command()
def chat():
    """Full conversational AI mentor."""
    show_banner()
    mentor = Mentor()
    if not mentor.is_available():
        print_warning("Groq API Key not found. Please set it with `kaliguru config --key YOUR_KEY`.")
        return

    print_mentor("Hi! I’m KaliGuru — your ethical Kali Linux mentor for authorized labs only.\nEverything we discuss is strictly for TryHackMe, HTB, VulnHub, self-owned labs, etc.\nWhich lab, machine, or topic are you working on right now? 😎")

    while True:
        try:
            user_input = console.input("\n[bold cyan]You:[/bold cyan] ")
            if user_input.lower() in ["exit", "quit", "bye"]:
                print_mentor("Happy hacking! Stay ethical. See you next time. 🫡")
                break
            mentor.chat(user_input)
        except KeyboardInterrupt:
            break

@app.command()
def assess():
    """Start an AI-generated adaptive assessment."""
    show_banner()
    mentor = Mentor()
    if not mentor.is_available():
        print_warning("Groq API Key not found. Please set it with `kaliguru config --key YOUR_KEY`.")
        return

    assessment = Assessment(mentor)
    assessment.run()

@app.command()
def roadmap(cert: str = typer.Argument(..., help="The target certification (OSCP, OSEP, OSWE, OSDA, OSED)")):
    """Generate a certification-specific 1-year roadmap."""
    show_banner()
    mentor = Mentor()
    if not mentor.is_available():
        print_warning("Groq API Key not found. Please set it with `kaliguru config --key YOUR_KEY`.")
        return

    profile = get_profile()
    if not profile:
        print_warning("No profile found. Please run `kaliguru assess` first to build your profile.")
        return

    import json
    generator = RoadmapGenerator(mentor)
    generator.generate(cert.upper(), profile['level'], json.loads(profile['weak_areas']))

@app.command()
def profile():
    """Display your current profile and progress."""
    show_banner()
    show_profile()

@app.command()
def export(format: str = typer.Option("markdown", help="Export format: markdown or pdf")):
    """Export your latest roadmap."""
    show_banner()
    export_roadmap(format.lower())

@app.command()
def config(key: str = typer.Option(None, help="Set your Groq API Key")):
    """Configure KaliGuru settings."""
    if key:
        set_config("groq_api_key", key)
        print_mentor(f"API Key updated successfully. Let's get to work! 🚀")
    else:
        current_key = get_api_key()
        if current_key:
            print_mentor(f"Current API Key: {'*' * 10}{current_key[-4:]}")
        else:
            print_mentor("No API Key configured. Get one from Groq and run `kaliguru config --key YOUR_KEY`.")

def run():
    init_db()
    app()

if __name__ == "__main__":
    run()
