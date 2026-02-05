import json
from kaliguru.database import get_profile, get_latest_roadmap
from kaliguru.ui import console, print_header, print_success, KALI_BLUE

def show_profile():
    profile = get_profile()
    if not profile:
        console.print("[warning][!][/warning] No profile found. Run `kaliguru assess` to build your profile.")
        return

    print_header(f"USER PROFILE: {profile['username']}")
    console.print(f"Current Level: [bold blue]{profile['level']}[/bold blue]")
    console.print(f"Target Certification: [bold green]{profile['cert_goal']}[/bold green]")

    weak_areas = json.loads(profile['weak_areas'])
    if weak_areas:
        console.print(f"Weak Areas: {', '.join(weak_areas)}")

    roadmap = get_latest_roadmap()
    if roadmap:
        console.print(f"Latest Roadmap: {roadmap['cert']} (Generated on {roadmap['created_at']})")
    else:
        console.print("Roadmap: [italic]Not yet generated.[/italic]")

    console.print("-" * 40)
