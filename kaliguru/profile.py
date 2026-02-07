from .database import get_profile, update_profile
from .ui import console, print_header, print_info, print_success

def show_profile():
    profile = get_profile()
    if not profile:
        print_info("No profile found. Creating a new one...")
        update_profile()
        profile = get_profile()

    print_header("USER PROFILE")
    console.print(f"  [bold cyan]Name:[/] {profile['name']}")
    console.print(f"  [bold cyan]Skill Level:[/] {profile['skill_level']}")
    console.print(f"  [bold cyan]Target Cert:[/] {profile['certification_goal']}")
    console.print(f"  [bold cyan]Joined:[/] {profile['created_at']}")

def edit_profile(name: str = None, skill: str = None, goal: str = None):
    update_profile(name, skill, goal)
    print_success("Profile updated successfully!")
