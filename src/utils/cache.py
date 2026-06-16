import threading
import time
from typing import Optional, Any

_cache = {}
_lock = threading.Lock()

def cache_get(key: str) -> Optional[Any]:
    with _lock:
        entry = _cache.get(key)
        if entry is None:
            return None
        if time.time() > entry["expires"]:
            del _cache[key]
            return None
        return entry["value"]

def cache_set(key: str, value: Any, ttl: int = 300) -> None:
    with _lock:
        _cache[key] = {"value": value, "expires": time.time() + ttl}

def cache_delete(key: str) -> None:
    with _lock:
        _cache.pop(key, None)

def cache_clear() -> None:
    with _lock:
        _cache.clear()
