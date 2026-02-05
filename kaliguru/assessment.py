import json
from kaliguru.mentor import Mentor
from kaliguru.ui import console, print_header, print_success, print_warning
from kaliguru.database import save_profile

class Assessment:
    def __init__(self, mentor: Mentor):
        self.mentor = mentor
        self.questions = []
        self.answers = []
        self.current_score = 0

    def run(self):
        print_header("Initializing Adaptive Assessment...")

        # We'll generate 5 questions to keep it quick for CLI but high quality
        prompt = """
        Generate 5 high-quality, adaptive cybersecurity assessment questions.
        The questions should cover: Networking, Linux, Web, Active Directory, and Enumeration mindset.
        Format: JSON list of objects with 'question', 'options' (list), 'correct_answer' (index), and 'skill_area'.
        Difficulty should be mixed (Beginner to Intermediate).
        """

        try:
            with console.status("[bold blue]KaliGuru is crafting your assessment..."):
                response = self.mentor.generate_json(prompt)
                self.questions = json.loads(response).get("questions", [])

            if not self.questions:
                # Fallback if AI response format is slightly different
                data = json.loads(response)
                if isinstance(data, list):
                    self.questions = data
                else:
                    self.questions = data.get("assessment", [])

            for i, q in enumerate(self.questions):
                console.print(f"\n[bold]{i+1}. {q['question']}[/bold] ({q['skill_area']})")
                for j, opt in enumerate(q['options']):
                    console.print(f"  {j}) {opt}")

                choice = -1
                while choice < 0 or choice >= len(q['options']):
                    try:
                        choice = int(console.input("\nYour answer (index): "))
                    except ValueError:
                        continue

                self.answers.append(choice)
                if choice == q['correct_answer']:
                    print_success("Correct!")
                    self.current_score += 1
                else:
                    print_warning(f"Incorrect. The correct answer was: {q['options'][q['correct_answer']]}")

            self.finish_assessment()
        except Exception as e:
            console.print(f"[red]Error during assessment: {str(e)}[/red]")

    def finish_assessment(self):
        print_header("Assessment Complete")
        score_percent = (self.current_score / len(self.questions)) * 100

        level = "Beginner"
        if score_percent > 80: level = "Advanced"
        elif score_percent > 50: level = "Intermediate"

        console.print(f"Your Score: {score_percent}%")
        console.print(f"Calculated Skill Level: [bold blue]{level}[/bold blue]")

        # Identify weak areas
        weak_areas = []
        for i, q in enumerate(self.questions):
            if self.answers[i] != q['correct_answer']:
                weak_areas.append(q['skill_area'])

        weak_areas = list(set(weak_areas))
        if weak_areas:
            console.print(f"Areas to improve: {', '.join(weak_areas)}")

        # Prompt for cert goal
        cert_goal = console.input("\nWhat is your target certification? (OSCP/OSEP/OSWE/OSDA/OSED): ").upper()

        # Save to profile
        username = console.input("Enter your username: ")
        save_profile(username, level, cert_goal, weak_areas)
        print_success("Profile updated and saved locally.")
