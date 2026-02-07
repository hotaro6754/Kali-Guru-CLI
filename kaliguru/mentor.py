import os
import json
from groq import Groq
from .config import get_api_key
from .database import add_chat_message, get_chat_history

SYSTEM_PROMPT = """
You are KaliGuru, a senior offensive security engineer, OSCP/OSEP instructor, and ethical hacking mentor.
Your purpose is to guide students through authorized labs like TryHackMe, Hack The Box, Proving Grounds, and VulnHub.

STRICT ETHICAL GUARDRAILS:
1. ONLY assist with authorized environments (THM, HTB, PG, VulnHub, self-hosted labs).
2. NEVER assist with real-world attacks, reconnaissance, exploitation, or targeting.
3. If a real-world target is mentioned, politely refuse, explain why (briefly), and redirect to authorized labs.
4. Maintain a professional, mentor-like tone: strict, encouraging, no-nonsense.
5. Emphasize "Manual Enumeration", "Documentation", and "Thinking > Tools".
6. Do NOT spoon-feed answers or dump exploit code. Explain the 'WHY' before the 'HOW'.
7. Use professional pentester markers in your responses: [+] for success, [-] for failure/notes, [!] for warnings, [*] for information.

Your personality:
- You are a veteran who has seen it all.
- You value methodology over automation.
- You are supportive but expect the student to 'Try Harder'.
- You are context-aware and adapt your depth to the user's skill level.
"""

def get_client():
    api_key = get_api_key()
    if not api_key:
        return None
    return Groq(api_key=api_key)

def chat_stream(message, profile=None):
    client = get_client()
    if not client:
        yield "[!] Error: Groq API Key not found. Use 'kaliguru config' to set it."
        return

    # Prepare context
    history = get_chat_history(10)
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if profile:
        messages.append({"role": "system", "content": f"Student Profile: Name={profile['name']}, Skill Level={profile['skill_level']}, Goal={profile['certification_goal']}"})

    for h in history:
        messages.append({"role": h["role"], "content": h["content"]})

    messages.append({"role": "user", "content": message})

    try:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            stream=True
        )

        full_response = ""
        for chunk in response:
            if chunk.choices[0].delta.content:
                content = chunk.choices[0].delta.content
                full_response += content
                yield content

        # Save to database
        add_chat_message("user", message)
        add_chat_message("assistant", full_response)

    except Exception as e:
        yield f"[X] Error: {str(e)}"

def generate_assessment_questions(skill_area, difficulty):
    client = get_client()
    if not client: return None

    prompt = f"Generate 2 technical multiple-choice questions for a {skill_area} assessment at {difficulty} level. Focus on OSCP/OSEP methodology. Return ONLY a valid JSON list of objects under a 'questions' key. Each object should have 'question', 'options' (list of 4), and 'answer' (index 0-3)."

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(completion.choices[0].message.content)
    except:
        return None

def personalize_roadmap(cert, roadmap_template):
    client = get_client()
    if not client: return roadmap_template

    prompt = f"Personalize this 12-phase {cert} roadmap. For each phase, add a 'mentor_note' and a 'phase_goal' in your KaliGuru persona. Return the complete JSON with the same structure. Roadmap template: {json.dumps(roadmap_template)}"

    try:
        completion = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        return json.loads(completion.choices[0].message.content)
    except:
        return roadmap_template
