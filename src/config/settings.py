import json
import os

CONFIG_PATH = os.path.join(os.path.dirname(__file__), "..", "..", "config.json")

DEFAULT_CONFIG = {
    "database_url": "",
    "admin_ids": [],
    "current_user_id": 0,
}

def _load_config():
    try:
        with open(CONFIG_PATH, "r") as f:
            return json.load(f)
    except Exception:
        return dict(DEFAULT_CONFIG)

def _save_config(cfg):
    os.makedirs(os.path.dirname(CONFIG_PATH), exist_ok=True)
    with open(CONFIG_PATH, "w") as f:
        json.dump(cfg, f, indent=2)

_config = _load_config()

DATABASE_URL = _config.get("database_url", "")
ADMIN_IDS = _config.get("admin_ids", [])
CURRENT_USER_ID = _config.get("current_user_id", 0)
IS_ADMIN = CURRENT_USER_ID in ADMIN_IDS

def update_config(key, value):
    global DATABASE_URL, ADMIN_IDS, CURRENT_USER_ID, IS_ADMIN
    _config[key] = value
    _save_config(_config)
    if key == "database_url":
        DATABASE_URL = value
    elif key == "admin_ids":
        ADMIN_IDS = value
        IS_ADMIN = CURRENT_USER_ID in ADMIN_IDS
    elif key == "current_user_id":
        CURRENT_USER_ID = value
        IS_ADMIN = value in ADMIN_IDS

def reload_config():
    global _config, DATABASE_URL, ADMIN_IDS, CURRENT_USER_ID, IS_ADMIN
    _config = _load_config()
    DATABASE_URL = _config.get("database_url", "")
    ADMIN_IDS = _config.get("admin_ids", [])
    CURRENT_USER_ID = _config.get("current_user_id", 0)
    IS_ADMIN = CURRENT_USER_ID in ADMIN_IDS
