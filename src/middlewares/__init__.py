import logging
from src.config import ADMIN_IDS, CURRENT_USER_ID
from src.database import queries as db
from src.utils.cache import cache_get, cache_set

logger = logging.getLogger(__name__)


def check_access(user_id: int = None) -> tuple:
    uid = user_id or CURRENT_USER_ID
    db.upsert_user(uid, "desktop_user", "Desktop User")
    db.ensure_user_platform(uid)
    if uid in ADMIN_IDS:
        db.increment_requests(uid)
        return True, ""
    cache_key = f"banned_{uid}"
    banned = cache_get(cache_key)
    if banned is None:
        banned = db.is_banned(uid)
        cache_set(cache_key, banned)
    if banned:
        return False, "You are banned"
    sub = db.get_active_subscription(uid)
    if sub:
        db.increment_requests(uid)
        return True, ""
    return False, "No active subscription"


def check_and_reserve_usage(user_id: int) -> bool:
    sub = db.get_active_subscription(user_id)
    if not sub:
        return False
    used = sub.get("daily_used", 0)
    limit = sub.get("daily_limit", 0)
    if used >= limit:
        return False
    db.increment_subscription_usage(user_id)
    return True


def confirm_usage(user_id: int) -> None:
    pass


def rollback_usage(user_id: int) -> None:
    db.decrement_subscription_usage(user_id)
