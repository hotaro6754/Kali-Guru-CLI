import typer
from rich.console import Console
from rich.prompt import Prompt, Confirm
from kaliguru.ui import show_banner, print_mentor, print_header, print_warning, print_success, console
from kaliguru.mentor import Mentor
from kaliguru.assessment import Assessment
from kaliguru.roadmap import RoadmapGenerator
from kaliguru.database import init_db, get_profile
from kaliguru.profile import show_profile
from kaliguru.export import export_roadmap
from kaliguru.config import (
    set_config, get_api_key, get_mentor_type, get_n8n_url,
    get_ollama_url, get_ollama_model, get_mentor_name, is_uncensored
)

app = typer.Typer()

@app.callback(invoke_without_command=True)
def main(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        show_banner()
        console.print("[bold blue]Welcome to KaliGuru![/bold blue]")
        console.print("Run `kaliguru --help` to see available commands.")

@app.command()
def chat(uncensored: bool = typer.Option(None, "--uncensored", help="Enable uncensored (Shannon) mode")):
    """Full conversational AI mentor."""
    show_banner()

    # Use explicit flag if provided, otherwise fallback to config
    mentor = Mentor(uncensored=uncensored)
    mentor_type = get_mentor_type()
    mentor_name = get_mentor_name() if not (uncensored or is_uncensored()) else "Shannon"

    if not mentor.is_available():
        if mentor_type == "groq":
            print_warning("Groq API Key not found. Please set it with `kaliguru config --key YOUR_KEY`.")
        elif mentor_type == "ollama":
            print_warning(f"Ollama is not responding at {get_ollama_url()}. Is it running?")
        else:
            print_warning("n8n Webhook URL not found. Please set it with `kaliguru config --n8n-url YOUR_URL`.")
        return

    mode_info = f" (Mode: {mentor_type.upper()})"
    print_mentor(f"Hi! I’m {mentor_name} — your AI mentor{mode_info}.\nWhat are we working on today? 😎")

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
def shannon():
    """Shortcut for uncensored Shannon AI mode."""
    chat(uncensored=True)

@app.command()
def make_ai():
    """Interactive wizard to configure your AI mentor."""
    show_banner()
    print_header("AI Setup Wizard")

    name = Prompt.ask("What do you want to call your AI?", default="KaliGuru")
    set_config("mentor_name", name)

    m_type = Prompt.ask("Choose provider", choices=["groq", "ollama", "n8n"], default="groq")
    set_config("mentor_type", m_type)

    if m_type == "groq":
        key = Prompt.ask("Enter your Groq API Key")
        set_config("groq_api_key", key)
    elif m_type == "ollama":
        url = Prompt.ask("Ollama API URL", default="http://localhost:11434/api/chat")
        model = Prompt.ask("Ollama Model", default="dolphin-llama3")
        set_config("ollama_url", url)
        set_config("ollama_model", model)
    elif m_type == "n8n":
        url = Prompt.ask("n8n Webhook URL")
        set_config("n8n_webhook_url", url)

    uncensored = Confirm.ask("Enable uncensored mode (Shannon persona)?", default=False)
    set_config("is_uncensored", uncensored)

    print_success(f"AI Mentor '{name}' configured successfully!")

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
    type: str = typer.Option(None, "--type", help="Set mentor type (groq, ollama, or n8n)"),
    n8n_url: str = typer.Option(None, "--n8n-url", help="Set n8n webhook URL"),
    ollama_url: str = typer.Option(None, "--ollama-url", help="Set Ollama API URL"),
    ollama_model: str = typer.Option(None, "--ollama-model", help="Set Ollama model"),
    name: str = typer.Option(None, "--name", help="Set AI name"),
    uncensored: bool = typer.Option(None, "--uncensored/--censored", help="Enable/Disable uncensored mode")
):
    """Configure KaliGuru settings."""
    if key:
        set_config("groq_api_key", key)
        print_success("Groq API Key updated.")

    if type:
        if type.lower() in ["groq", "n8n", "ollama"]:
            set_config("mentor_type", type.lower())
            print_success(f"Mentor type set to {type.lower()}.")
        else:
            print_warning("Invalid mentor type. Choose 'groq', 'ollama' or 'n8n'.")

    if n8n_url:
        set_config("n8n_webhook_url", n8n_url)
        print_success("n8n Webhook URL updated.")

    if ollama_url:
        set_config("ollama_url", ollama_url)
        print_success("Ollama URL updated.")

    if ollama_model:
        set_config("ollama_model", ollama_model)
        print_success("Ollama model updated.")

    if name:
        set_config("mentor_name", name)
        print_success("AI name updated.")

    if uncensored is not None:
        set_config("is_uncensored", uncensored)
        print_success(f"Uncensored mode {'enabled' if uncensored else 'disabled'}.")

    if not any([key, type, n8n_url, ollama_url, ollama_model, name, uncensored is not None]):
        # Show current config
        print_header("Current Configuration")
        m_name = get_mentor_name()
        console.print(f"AI Name: [bold blue]{m_name}[/bold blue]")

        m_type = get_mentor_type()
        console.print(f"Mentor Type: [bold blue]{m_type}[/bold blue]")

        m_uncensored = is_uncensored()
        console.print(f"Uncensored Mode: [bold {'green' if m_uncensored else 'red'}]{m_uncensored}[/]")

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

        o_url = get_ollama_url()
        console.print(f"Ollama URL: {o_url}")

        o_model = get_ollama_model()
        console.print(f"Ollama Model: {o_model}")

def run():
    init_db()
    app()

if __name__ == "__main__":
    run()
