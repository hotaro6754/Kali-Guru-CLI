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
            json.dump({"groq_api_key": None}, f)

def get_config():
    init_config()
    with open(CONFIG_FILE, "r") as f:
        return json.load(f)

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
