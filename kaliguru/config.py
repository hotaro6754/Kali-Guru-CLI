import os
import json
from pathlib import Path

CONFIG_DIR = Path.home() / ".kaliguru"
CONFIG_FILE = CONFIG_DIR / "config.json"
DB_FILE = CONFIG_DIR / "kaliguru.db"

def init_config():
    if not CONFIG_DIR.exists():
        CONFIG_DIR.mkdir(parents=True)
    if not CONFIG_FILE.exists():
        save_config({})

def load_config():
    init_config()
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

def save_config(config_data):
    init_config()
    with open(CONFIG_FILE, "w") as f:
        json.dump(config_data, f, indent=4)

def get_api_key():
    config = load_config()
    return config.get("GROQ_API_KEY")

def set_api_key(api_key):
    config = load_config()
    config["GROQ_API_KEY"] = api_key
    save_config(config)
