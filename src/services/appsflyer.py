import requests
import logging
import random
import string
import time
from typing import Optional, Dict

logger = logging.getLogger(__name__)

AF_BASE_URL = "https://hq1.appsflyer.com/gadgets/v1.0"

def generate_device_id() -> str:
    return "".join(random.choices(string.hexdigits[:16], k=16)).lower()

def send_s2s_event(dev_key: str, app_id: str, event_name: str,
                   bundle_id: str = "", af_uid: str = "",
                   gaid: str = "", aifa: str = "",
                   ip: str = "", agent: str = "",
                   revenue: float = None, level_value: int = None,
                   extra_params: Dict = None) -> Optional[Dict]:
    url = f"https://hq1.appsflyer.com/gadgets/v1.0/{app_id}"
    device_id = aifa or generate_device_id()
    payload = {
        "appsflyer_id": af_uid or device_id,
        "bundleIdentifier": bundle_id or app_id,
        "eventName": event_name,
        "ip": ip or f"{random.randint(1,255)}.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(0,255)}",
        "bundleVersion": "1.0",
        "platform": "android",
        "advertisingId": gaid or generate_device_id(),
        "android_id": device_id,
        "app_version": "1.0",
        "af_events_api": "1",
        "eventValue": "",
        "eventCurrency": "USD",
    }
    if revenue is not None:
        payload["eventValue"] = f'{{"af_revenue": "{revenue}"}}'
        payload["af_revenue"] = str(revenue)
    if level_value is not None:
        ev = payload.get("eventValue", "") or "{}"
        payload["eventValue"] = f'{{"af_level": "{level_value}"}}'
    if extra_params:
        payload.update(extra_params)
    headers = {
        "authentication": dev_key,
        "Content-Type": "application/json",
    }
    if agent:
        headers["User-Agent"] = agent
    try:
        resp = requests.post(url, json=payload, headers=headers, timeout=30)
        logger.info(f"AppsFlyer S2S [{event_name}] status={resp.status_code}")
        return {"status_code": resp.status_code, "response": resp.text[:500]}
    except Exception as e:
        logger.error(f"AppsFlyer S2S error: {e}")
        return {"status_code": 0, "error": str(e)}
