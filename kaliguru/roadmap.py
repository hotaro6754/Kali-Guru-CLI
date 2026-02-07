import json
import os
from pathlib import Path
from .mentor import personalize_roadmap
from .database import save_roadmap, get_latest_roadmap
from .ui import console, print_header, print_success, print_error, loading_screen, KALI_BLUE, MENTOR

ROADMAP_TEMPLATES_FILE = Path(__file__).parent / "data" / "roadmaps.json"

def get_templates():
    with open(ROADMAP_TEMPLATES_FILE, "r") as f:
        return json.load(f)

def generate_roadmap(cert_type):
    cert_type = cert_type.upper()
    templates = get_templates()

    if cert_type not in templates:
        print_error(f"Roadmap for {cert_type} not available yet.")
        return

    loading_screen(f"Designing {cert_type} Roadmap", duration=3)

    template = templates[cert_type]
    # In a real app, we'd personalize with AI here
    # personalized = personalize_roadmap(cert_type, template)
    # For now, we'll use the template and add mock mentor notes

    roadmap = []
    for phase in template:
        phase['mentor_note'] = f"Focus on mastering the {phase['skills'][0]} before moving to {phase['tools'][0]}."
        phase['phase_goal'] = f"Demonstrate competency in {phase['name']}."
        roadmap.append(phase)

    save_roadmap(cert_type, roadmap)
    display_roadmap(roadmap, cert_type)
    display_constellation(roadmap)

def display_roadmap(roadmap, cert_type):
    print_header(f"{cert_type} LEARNING ROADMAP")
    for phase in roadmap:
        console.print(f"\n[bold yellow]Phase {phase['phase']}: {phase['name']}[/]")
        console.print(f"  [cyan]Goal:[/] {phase['phase_goal']}")
        console.print(f"  [cyan]Skills:[/] {', '.join(phase['skills'])}")
        console.print(f"  [cyan]Tools:[/] {', '.join(phase['tools'])}")
        console.print(f"  [cyan]Labs:[/] {', '.join(phase['labs'])}")
        console.print(f"  [italic white]Mentor Note:[/] {phase['mentor_note']}")
        console.print("-" * 40)

def display_constellation(roadmap):
    print_header("SKILL CONSTELLATION")
    constellation = """
       (Networking) ---- (Linux) ---- (Web)
            |             |            |
       (Enum Mindset) -- (AD) -- (Exploitation)
            |             |            |
       (PrivEsc) ------- (Reporting) -- (Goal)
    """
    console.print(constellation, style="bold blue")
    print_success("Roadmap generated and saved. Use 'kaliguru export' to save as PDF.")
