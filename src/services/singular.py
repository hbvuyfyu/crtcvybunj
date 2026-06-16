import requests
import logging
import random
import string
from typing import Optional, Dict

logger = logging.getLogger(__name__)

SINGULAR_BASE_URL = "https://sdk-api-v1.singular.net/v2/event"

def generate_idfa() -> str:
    return "".join(random.choices(string.hexdigits[:16], k=8)).upper() + "-" + \
           "".join(random.choices(string.hexdigits[:16], k=4)).upper() + "-" + \
           "".join(random.choices(string.hexdigits[:16], k=4)).upper() + "-" + \
           "".join(random.choices(string.hexdigits[:16], k=4)).upper() + "-" + \
           "".join(random.choices(string.hexdigits[:16], k=12)).upper()

def send_s2s_event(app_key: str, package: str, event_name: str,
                   idfa: str = "", idfv: str = "",
                   singular_uid: str = "",
                   ip: str = "", level_value: int = None,
                   event_type: str = "level",
                   extra_params: Dict = None) -> Optional[Dict]:
    params = {
        "k": app_key,
        "i": package,
        "e": event_name if event_type == "event" else "af_level_achieved",
        "n": event_name,
        "idfa": idfa or generate_idfa(),
        "idfv": idfv or generate_idfa(),
        "p": "iOS",
        "tm": str(int(__import__("time").time() * 1000)),
    }
    if singular_uid:
        params["custom_user_id"] = singular_uid
    if ip:
        params["ip"] = ip
    else:
        params["ip"] = f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
    if level_value is not None:
        params["level"] = str(level_value)
    if extra_params:
        params.update(extra_params)
    try:
        resp = requests.get(SINGULAR_BASE_URL, params=params, timeout=30)
        logger.info(f"Singular S2S status={resp.status_code}")
        return {"status_code": resp.status_code, "response": resp.text[:500]}
    except Exception as e:
        logger.error(f"Singular S2S error: {e}")
        return {"status_code": 0, "error": str(e)}
