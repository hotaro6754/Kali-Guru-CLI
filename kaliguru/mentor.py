from groq import Groq
import httpx
from kaliguru.config import get_api_key, get_mentor_type, get_n8n_url
from kaliguru.ui import print_mentor, print_refusal, console
import sys
import json
from abc import ABC, abstractmethod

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

class MentorProvider(ABC):
    @abstractmethod
    def is_available(self):
        pass

    @abstractmethod
    def chat(self, user_input, history):
        pass

    @abstractmethod
    def generate_json(self, prompt):
        pass

class GroqProvider(MentorProvider):
    def __init__(self):
        self.api_key = get_api_key()
        self.client = None
        if self.api_key:
            self.client = Groq(api_key=self.api_key)

    def is_available(self):
        return self.client is not None

    def chat(self, user_input, history):
        if not self.is_available():
            return "Groq API Key not configured."

        history.append({"role": "user", "content": user_input})

        try:
            completion = self.client.chat.completions.create(
                model="llama-3.3-70b-versatile",
                messages=history,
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

            console.print()
            history.append({"role": "assistant", "content": full_response})
            return full_response
        except Exception as e:
            error_msg = f"Error communicating with Groq: {str(e)}"
            print_refusal(error_msg)
            return error_msg

    def generate_json(self, prompt):
        if not self.is_available():
            raise Exception("Groq API Key not configured.")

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
            raise Exception(f"Groq Generation Error: {str(e)}")

class N8NProvider(MentorProvider):
    def __init__(self):
        self.webhook_url = get_n8n_url()

    def is_available(self):
        return self.webhook_url is not None

    def chat(self, user_input, history):
        if not self.is_available():
            return "n8n Webhook URL not configured."

        history.append({"role": "user", "content": user_input})

        try:
            with console.status("[bold blue]KaliGuru is thinking (via n8n)..."):
                response = httpx.post(
                    self.webhook_url,
                    json={"message": user_input, "history": history},
                    timeout=60.0
                )
                response.raise_for_status()
                data = response.json()

            reply = data.get("reply", "No response from n8n.")
            sources = data.get("sources", [])

            print_mentor(reply)

            if sources:
                console.print("\n[bold]Resources Found:[/bold]")
                for s in sources:
                    console.print(f"  - {s['title']} ({s['url']})")

            history.append({"role": "assistant", "content": reply})
            return reply
        except Exception as e:
            error_msg = f"Error communicating with n8n: {str(e)}"
            print_refusal(error_msg)
            return error_msg

    def generate_json(self, prompt):
        # For now, we fallback to Groq for JSON generation if possible,
        # or try n8n with a specific flag.
        # Most users will want the 'chat' to be n8n/Dolphin, but assessments/roadmaps
        # need more structure.
        if not self.is_available():
            raise Exception("n8n Webhook URL not configured.")

        try:
            response = httpx.post(
                self.webhook_url,
                json={"message": prompt, "format": "json"},
                timeout=60.0
            )
            response.raise_for_status()
            return response.text # Expecting raw JSON string or object
        except Exception as e:
            raise Exception(f"n8n Generation Error: {str(e)}")

class Mentor:
    def __init__(self):
        mentor_type = get_mentor_type()
        if mentor_type == "n8n":
            self.provider = N8NProvider()
        else:
            self.provider = GroqProvider()

        self.history = [{"role": "system", "content": SYSTEM_PROMPT}]

    def is_available(self):
        return self.provider.is_available()

    def chat(self, user_input):
        return self.provider.chat(user_input, self.history)

    def generate_json(self, prompt):
        return self.provider.generate_json(prompt)
