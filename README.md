# KaliGuru — Your Ethical Kali Linux Mentor for Authorized Labs

![KaliGuru Banner](https://img.shields.io/badge/KaliGuru-OffSec--Mentor-blue?style=for-the-badge&logo=kali-linux)

**KaliGuru** is a terminal-native learning and mentoring tool designed for the Offensive Security community. It serves as the professional CLI companion to the [OffSec-AI-Mentor](https://github.com/hotaro6754/OffSec-AI-Mentor) web project.

## 🎯 Purpose & Philosophy

While the web version provides a rich visual experience, **KaliGuru** brings the mentor directly into the environment where hackers live: the terminal.

- **Terminal-First**: Seamlessly integrated into your Kali Linux workflow.
- **Mentor > Chatbot**: Focuses on teaching the *why* before the *how*.
- **Learning > Automation**: Discourages the "script kiddie" mindset in favor of deep understanding.
- **Labs Only**: Strictly specialized for authorized environments like TryHackMe, Hack The Box, Proving Grounds, and VulnHub.

## 🔒 Ethical Guardrails

KaliGuru operates under strict ethical boundaries:
1. **Authorized Environments Only**: Support is limited to explicitly permitted labs.
2. **No Real-World Targeting**: Any mention of real-world targets results in immediate refusal and redirection.
3. **Manual Mastery**: Emphasizes manual enumeration and reporting over automated exploitation.

## 🚀 Commands

### `kaliguru chat`
Engage in a free-form conversation with your AI mentor. Get guidance on lab machines, networking concepts, or Active Directory attacks.

### `kaliguru assess`
Take an adaptive, AI-generated assessment to evaluate your current skills in Networking, Linux, Web, and AD.

### `kaliguru roadmap <certification>`
Generate a unique, 1-year learning roadmap for certifications like **OSCP, OSEP, OSWE, OSDA, or OSED**. Includes 12 phases, tool lists, and lab recommendations.

### `kaliguru profile`
View your calculated skill level, target certification, and identified weak areas.

### `kaliguru export`
Export your latest roadmap to **Markdown** or **PDF** for offline study or tracking.

### `kaliguru config`
Configure your Groq API Key (BYOK) for AI functionality.

## 🛠️ Installation

1. Clone the repository:
   ```bash
   git clone https://github.com/your-repo/kaliguru
   cd kaliguru
   ```
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
3. Configure your API key:
   ```bash
   python -m kaliguru.main config --key YOUR_GROQ_API_KEY
   ```

## 🧑‍🏫 Demo Flow

1. **Assess**: `kaliguru assess` (Answer questions to build your profile)
2. **Generate**: `kaliguru roadmap oscp` (Create your custom path)
3. **Study**: `kaliguru chat` (Ask questions as you work through the roadmap)
4. **Export**: `kaliguru export --format pdf` (Take your roadmap to go)

---

*“Enumeration beats automation — every time.”* — **KaliGuru**

## 🔗 n8n & Ollama Integration

KaliGuru now supports custom AI backends via **n8n**. This allows you to use local models like **Dolphin (uncensored)** via Ollama and enhance responses with real-time web and YouTube searches.

1. **Import the Workflow**: Use `kaliguru/n8n_mentor_workflow.json` in your n8n instance.
2. **Configure KaliGuru**:
   ```bash
   kaliguru config --type n8n --n8n-url YOUR_N8N_WEBHOOK_URL
   ```
3. **Run Ollama**: Ensure Ollama is running with your desired model (e.g., `dolphin-llama3`).

## 🤖 Advanced AI Configuration

### Direct Ollama Support
You can now use local models directly without n8n.
```bash
kaliguru config --type ollama --ollama-url http://localhost:11434/api/chat --ollama-model dolphin-llama3
```

### Shannon Mode (Uncensored)
For those who need an unfiltered mentor experience, KaliGuru includes the **Shannon** persona.
- Run it once: `kaliguru chat --uncensored` or `kaliguru shannon`
- Enable it globally: `kaliguru config --uncensored`

### Custom AI Setup
Use the interactive wizard to "make" your AI mentor:
```bash
kaliguru make-ai
```
Choose your AI's name, provider (Groq, Ollama, n8n), and persona.
