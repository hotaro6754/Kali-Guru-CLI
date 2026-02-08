import os
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".kaliguru"
CONFIG_FILE = CONFIG_DIR / "config.json"

def init_config():
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True, exist_ok=True)
    if not CONFIG_FILE.exists():
        with open(CONFIG_FILE, "w") as f:
            json.dump({
                "groq_api_key": None,
                "mentor_type": "groq",
                "n8n_webhook_url": None,
                "ollama_url": "http://localhost:11434/api/chat",
                "ollama_model": "dolphin-llama3",
                "mentor_name": "KaliGuru",
                "is_uncensored": False
            }, f)

def get_config():
    init_config()
    with open(CONFIG_FILE, "r") as f:
        config = json.load(f)
        # Ensure new keys exist for existing configs
        updated = False
        defaults = {
            "mentor_type": "groq",
            "n8n_webhook_url": None,
            "ollama_url": "http://localhost:11434/api/chat",
            "ollama_model": "dolphin-llama3",
            "mentor_name": "KaliGuru",
            "is_uncensored": False
        }
        for key, default in defaults.items():
            if key not in config:
                config[key] = default
                updated = True

        if updated:
            with open(CONFIG_FILE, "w") as f:
                json.dump(config, f)
        return config

def set_config(key, value):
    init_config()
    config = get_config()
    config[key] = value
    with open(CONFIG_FILE, "w") as f:
        json.dump(config, f)

def get_api_key():
    # Priority: Environment variable > Config file
    key = os.environ.get("GROQ_API_KEY")
    if not key:
        config = get_config()
        key = config.get("groq_api_key")
    return key

def get_mentor_type():
    config = get_config()
    return config.get("mentor_type", "groq")

def get_n8n_url():
    url = os.environ.get("N8N_WEBHOOK_URL")
    if not url:
        config = get_config()
        url = config.get("n8n_webhook_url")
    return url

def get_ollama_url():
    config = get_config()
    return config.get("ollama_url", "http://localhost:11434/api/chat")

def get_ollama_model():
    config = get_config()
    return config.get("ollama_model", "dolphin-llama3")

def get_mentor_name():
    config = get_config()
    return config.get("mentor_name", "KaliGuru")

def is_uncensored():
    config = get_config()
    return config.get("is_uncensored", False)
