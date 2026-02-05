import json
from kaliguru.mentor import Mentor
from kaliguru.ui import console, print_header, print_step, print_success, KALI_BLUE
from kaliguru.database import save_roadmap

class RoadmapGenerator:
    def __init__(self, mentor: Mentor):
        self.mentor = mentor

    def generate(self, cert: str, level: str, weak_areas: list):
        print_header(f"Generating your {cert} Roadmap...")

        prompt = f"""
        Generate a professional, mentor-grade 1-year learning roadmap for {cert}.
        User's current level: {level}.
        Weak areas to focus on: {', '.join(weak_areas)}.

        REQUIREMENTS:
        - Exactly 12 phases.
        - Each phase MUST include:
          - phase_name
          - goal (mentor explanation)
          - skills (list)
          - tools (list)
          - labs (list of objects with name, platform)
          - resources (list of objects with name, type, url)
          - mentor_mindset (a short tip)

        Respond with valid JSON.
        """

        try:
            with console.status(f"[bold blue]KaliGuru is architecting your {cert} path..."):
                response = self.mentor.generate_json(prompt)
                roadmap_data = json.loads(response)

            # Save to DB
            save_roadmap(cert, roadmap_data)

            self.display_roadmap(roadmap_data)
        except Exception as e:
            console.print(f"[red]Error generating roadmap: {str(e)}[/red]")

    def display_roadmap(self, data):
        phases = data.get("roadmap", data.get("phases", []))
        print_header(f"ROADMAP: {data.get('targetCertification', 'Professional Path')}")

        for i, phase in enumerate(phases):
            print_step(i + 1, phase['phase_name'])
            console.print(f"  [italic]{phase['goal']}[/italic]")
            console.print(f"  [bold]Skills:[/bold] {', '.join(phase['skills'])}")
            console.print(f"  [bold]Tools:[/bold] {', '.join(phase['tools'])}")
            console.print("  [bold]Labs:[/bold]")
            for lab in phase['labs']:
                console.print(f"    - {lab['name']} ({lab['platform']})")
            console.print(f"  [mentor]Mindset:[/mentor] {phase['mentor_mindset']}")
            console.print("-" * 40)

        self.render_constellation(phases)

    def render_constellation(self, phases):
        print_header("SKILL CONSTELLATION")
        # Simple ASCII representation of skills grouped by domain
        constellation = """
             (AD)-------(Exploit Dev)
              |           |
        (Networking)---(Linux)---(Red Team)
              |           |
            (Web)-------(Defense)
        """
        console.print(constellation, style=f"bold {KALI_BLUE}")
        print_success("You have achieved mastery in the foundational domains.")
