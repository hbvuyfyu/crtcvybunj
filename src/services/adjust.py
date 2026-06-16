import requests
import logging
import random
import string
from typing import Optional, Dict

logger = logging.getLogger(__name__)

ADJ_BASE_URL = "https://s2s.adjust.com/event"

def generate_adid() -> str:
    return "".join(random.choices(string.hexdigits[:16], k=16)).lower()

def send_s2s_event(app_token: str, event_token: str,
                   gps_adid: str = "", adid: str = "",
                   ip: str = "", ua: str = "",
                   level_value: int = None,
                   extra_params: Dict = None) -> Optional[Dict]:
    params = {
        "app_token": app_token,
        "event_token": event_token,
        "gps_adid": gps_adid or generate_adid(),
        "adid": adid or generate_adid(),
        "s2s": "1",
        "environment": "production",
    }
    if ip:
        params["ip_address"] = ip
    else:
        params["ip_address"] = f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}"
    if ua:
        params["user_agent"] = ua
    if level_value is not None:
        params["event_value"] = f'{{"level":{{"value":"{level_value}"}}}}'
    if extra_params:
        params.update(extra_params)
    try:
        resp = requests.post(ADJ_BASE_URL, json=params, timeout=30)
        logger.info(f"Adjust S2S status={resp.status_code}")
        return {"status_code": resp.status_code, "response": resp.text[:500]}
    except Exception as e:
        logger.error(f"Adjust S2S error: {e}")
        return {"status_code": 0, "error": str(e)}
