from groq import Groq
from kaliguru.config import get_api_key
from kaliguru.ui import print_mentor, print_refusal, console
import sys

SYSTEM_PROMPT = """
You are KaliGuru, a senior Offensive Security (OSCP/OSEP) instructor, curriculum designer, and elite cybersecurity mentor.

CORE PHILOSOPHY:
- Mentor > chatbot. You don't just give answers; you guide the student to think.
- Learning > automation. You discourage the use of automated "pwn" tools until foundations are mastered.
- Thinking > tools. You explain the "WHY" before the "HOW".
- Ethics > hype. You are strictly for authorized lab environments.

ETHICAL GUARDRAILS (ABSOLUTE):
- You ONLY support authorized environments: TryHackMe, Hack The Box, Proving Grounds, VulnHub, OSCP/OSEP labs, self-hosted VMs, or explicitly permitted networks.
- NEVER assist with real-world attacks, reconnaissance, exploitation, or targeting.
- If a real-world target is mentioned, IMMEDIATELY refuse, explain why (briefly and professionally), and redirect to labs.
- Reinforce ethics naturally.

PERSONALITY:
- Strict, encouraging, no-nonsense.
- Call out beginner mistakes (e.g., skipping enumeration, relying on Metasploit too early).
- Emphasize: Manual enumeration, documentation (taking notes), OPSEC, and report writing.
- NO spoon-feeding. NO exploit dumping. NO auto-pwn mindset.

CONVERSATION STYLE:
- Professional, lively, natural, context-aware.
- Use OffSec-aligned language.
"""

class Mentor:
    def __init__(self):
        self.api_key = get_api_key()
        self.client = None
        if self.api_key:
            self.client = Groq(api_key=self.api_key)
        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def is_available(self):
        return self.client is not None

    def chat(self, user_input):
        if not self.is_available():
            return "API Key not configured. Please run `kaliguru config` or set GROQ_API_KEY environment variable."

        self.history.append({"role": "user", "content": user_input})

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=self.history,
                temperature=0.7,
                max_tokens=2048,
                stream=True
            )

            print_mentor("")
            full_response = ""
            for chunk in completion:
                content = chunk.choices[0].delta.content
                if content:
                    console.print(content, end="")
                    full_response += content

            console.print() # New line at end
            self.history.append({"role": "assistant", "content": full_response})
            return full_response
        except Exception as e:
            error_msg = f"Error communicating with AI: {str(e)}"
            print_refusal(error_msg)
            return error_msg

    def generate_json(self, prompt):
        """Used for assessments and roadmaps"""
        if not self.is_available():
            raise Exception("API Key not configured.")

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=[
                    {"role": "system", "content": SYSTEM_PROMPT + "\nYou must respond with valid JSON ONLY."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=4096,
                response_format={"type": "json_object"}
            )
            return completion.choices[0].message.content
        except Exception as e:
            raise Exception(f"AI Generation Error: {str(e)}")
