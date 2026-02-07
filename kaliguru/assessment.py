import typer
from rich.prompt import Prompt
from .mentor import generate_assessment_questions
from .database import add_assessment, get_profile
from .ui import console, print_header, print_success, print_error, loading_screen, KALI_BLUE

def run_assessment():
    profile = get_profile()
    if not profile:
        print_error("No profile found. Please set up your profile first.")
        return

    print_header(f"ASSESSMENT MODE - {profile['certification_goal']}")

    skill_areas = ["Networking", "Linux", "Web", "Active Directory", "Enumeration Mindset"]

    total_score = 0
    results = []

    for area in skill_areas:
        loading_screen(f"Generating {area} questions", duration=2)

        # Difficulty based on profile or hardcoded for now
        difficulty = profile['skill_level'] or "Intermediate"

        data = generate_assessment_questions(area, difficulty)
        if not data or 'questions' not in data:
            print_error(f"Failed to generate questions for {area}.")
            continue

        questions = data['questions'][:2] # 2 questions per area for a total of 10

        area_score = 0
        for q in questions:
            console.print(f"\n[bold]{q['question']}[/]")
            for i, option in enumerate(q['options']):
                console.print(f"  {i}) {option}")

            choice = Prompt.ask("Your answer", choices=[str(i) for i in range(len(q['options']))])

            if int(choice) == q['answer']:
                print_success("Correct!")
                area_score += 1
            else:
                print_error(f"Incorrect. The correct answer was: {q['options'][q['answer']]}")

            results.append({
                "question": q['question'],
                "user_answer": q['options'][int(choice)],
                "correct_answer": q['options'][q['answer']],
                "is_correct": int(choice) == q['answer']
            })

        total_score += area_score
        print_success(f"Completed {area}. Score: {area_score}/{len(questions)}")

    final_score = (total_score / 10) * 100
    print_header("ASSESSMENT COMPLETE")
    console.print(f"\nFinal Score: [bold]{final_score}%[/]")

    # Save to DB
    add_assessment(final_score, "Comprehensive", results)

    if final_score >= 70:
        print_success("Excellent work! You have a solid foundation.")
    elif final_score >= 40:
        console.print("[yellow][!] Good effort, but there are areas to improve.[/]")
    else:
        print_error("You need to go back to the basics. 'Try Harder'.")
