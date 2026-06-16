import psycopg2
import psycopg2.extras
from psycopg2 import pool
import logging
import threading

logger = logging.getLogger(__name__)

_pool = None
_lock = threading.Lock()

def init_pool(dsn: str, min_conn=2, max_conn=10):
    global _pool
    with _lock:
        if _pool:
            try:
                _pool.closeall()
            except Exception:
                pass
        _pool = pool.ThreadedConnectionPool(min_conn, max_conn, dsn)
    return _pool

def get_db():
    if _pool is None:
        raise RuntimeError("Connection pool not initialized. Call init_pool first.")
    return _pool.getconn()

def put_db(conn):
    if _pool and conn:
        _pool.putconn(conn)

def execute(query, params=None, fetch=None):
    conn = None
    try:
        conn = get_db()
        with conn.cursor(cursor_factory=psycopg2.extras.RealDictCursor) as cur:
            cur.execute(query, params)
            result = None
            if fetch == "one":
                result = cur.fetchone()
            elif fetch == "all":
                result = cur.fetchall()
            conn.commit()
            return result
    except Exception as e:
        if conn:
            try:
                conn.rollback()
            except Exception:
                pass
        logger.error(f"DB error: {e}")
        return None
    finally:
        if conn:
            put_db(conn)

def close_pool():
    global _pool
    if _pool:
        try:
            _pool.closeall()
        except Exception:
            pass
        _pool = None
