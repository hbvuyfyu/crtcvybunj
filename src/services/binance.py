import requests
import hashlib
import hmac
import time
import logging
from typing import Optional, List, Dict

logger = logging.getLogger(__name__)

BINANCE_API_BASE = "https://api.binance.com"

def verify_usdt_deposit(api_key: str, api_secret: str, tx_id: str, expected_amount: float = None) -> Optional[Dict]:
    try:
        timestamp = int(time.time() * 1000)
        query_string = f"timestamp={timestamp}"
        signature = hmac.new(
            api_secret.encode(), query_string.encode(), hashlib.sha256
        ).hexdigest()
        url = f"{BINANCE_API_BASE}/sapi/v1/capital/deposit/hisrec?{query_string}&signature={signature}"
        headers = {"X-MBX-APIKEY": api_key}
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code != 200:
            logger.error(f"Binance API error: {resp.status_code} {resp.text[:200]}")
            return None
        deposits = resp.json()
        for dep in deposits:
            if dep.get("txId") == tx_id:
                amount = float(dep.get("amount", 0))
                coin = dep.get("coin", "")
                status = dep.get("status", "")
                confirmed = status == "1" or status == 1
                if expected_amount and amount < expected_amount:
                    return {"found": True, "confirmed": confirmed, "amount": amount,
                            "coin": coin, "match": False, "tx_id": tx_id}
                return {"found": True, "confirmed": confirmed, "amount": amount,
                        "coin": coin, "match": True, "tx_id": tx_id}
        return {"found": False, "tx_id": tx_id}
    except Exception as e:
        logger.error(f"Binance verification error: {e}")
        return {"found": False, "error": str(e)}

def get_recent_deposits(api_key: str, api_secret: str, coin: str = "USDT") -> List[Dict]:
    try:
        timestamp = int(time.time() * 1000)
        query_string = f"timestamp={timestamp}&coin={coin}"
        signature = hmac.new(
            api_secret.encode(), query_string.encode(), hashlib.sha256
        ).hexdigest()
        url = f"{BINANCE_API_BASE}/sapi/v1/capital/deposit/hisrec?{query_string}&signature={signature}"
        headers = {"X-MBX-APIKEY": api_key}
        resp = requests.get(url, headers=headers, timeout=30)
        if resp.status_code != 200:
            return []
        return resp.json()
    except Exception as e:
        logger.error(f"Binance deposits error: {e}")
        return []
