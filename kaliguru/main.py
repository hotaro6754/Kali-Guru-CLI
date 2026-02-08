import typer
from rich.console import Console
from kaliguru.ui import show_banner, print_mentor, print_header, print_warning, print_success
from kaliguru.mentor import Mentor
from kaliguru.assessment import Assessment
from kaliguru.roadmap import RoadmapGenerator
from kaliguru.database import init_db, get_profile
from kaliguru.profile import show_profile
from kaliguru.export import export_roadmap
from kaliguru.config import set_config, get_api_key, get_mentor_type, get_n8n_url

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
    mentor_type = get_mentor_type()

    if not mentor.is_available():
        if mentor_type == "groq":
            print_warning("Groq API Key not found. Please set it with `kaliguru config --key YOUR_KEY`.")
        else:
            print_warning("n8n Webhook URL not found. Please set it with `kaliguru config --n8n-url YOUR_URL`.")
        return

    mode_info = " (Mode: Groq)" if mentor_type == "groq" else " (Mode: n8n/Dolphin)"
    print_mentor(f"Hi! I’m KaliGuru — your ethical Kali Linux mentor{mode_info}.\nEverything we discuss is strictly for authorized labs.\nWhich lab, machine, or topic are you working on right now? 😎")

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
        print_warning("AI Mentor not available. Check your config.")
        return

    assessment = Assessment(mentor)
    assessment.run()

@app.command()
def roadmap(cert: str = typer.Argument(..., help="The target certification (OSCP, OSEP, OSWE, OSDA, OSED)")):
    """Generate a certification-specific 1-year roadmap."""
    show_banner()
    mentor = Mentor()
    if not mentor.is_available():
        print_warning("AI Mentor not available. Check your config.")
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
def config(
    key: str = typer.Option(None, "--key", help="Set your Groq API Key"),
    type: str = typer.Option(None, "--type", help="Set mentor type (groq or n8n)"),
    n8n_url: str = typer.Option(None, "--n8n-url", help="Set n8n webhook URL")
):
    """Configure KaliGuru settings."""
    if key:
        set_config("groq_api_key", key)
        print_success("Groq API Key updated.")

    if type:
        if type.lower() in ["groq", "n8n"]:
            set_config("mentor_type", type.lower())
            print_success(f"Mentor type set to {type.lower()}.")
        else:
            print_warning("Invalid mentor type. Choose 'groq' or 'n8n'.")

    if n8n_url:
        set_config("n8n_webhook_url", n8n_url)
        print_success("n8n Webhook URL updated.")

    if not any([key, type, n8n_url]):
        # Show current config
        print_header("Current Configuration")
        m_type = get_mentor_type()
        console.print(f"Mentor Type: [bold blue]{m_type}[/bold blue]")

        g_key = get_api_key()
        if g_key:
            console.print(f"Groq API Key: {'*' * 10}{g_key[-4:]}")
        else:
            console.print("Groq API Key: [red]Not set[/red]")

        n_url = get_n8n_url()
        if n_url:
            console.print(f"n8n URL: {n_url}")
        else:
            console.print("n8n URL: [red]Not set[/red]")

def run():
    init_db()
    app()

if __name__ == "__main__":
    run()
