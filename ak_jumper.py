#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AK Jumper Desktop - تطبيق سطح مكتب كامل
ملف واحد يعمل مباشرة بدون تعقيد
"""

import sys
import os
import sqlite3
import threading
import time
import random
import uuid
from datetime import datetime
from typing import Dict, Any, Optional, Tuple, List
from functools import lru_cache

# PyQt6 imports
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QScrollArea,
    QGridLayout, QLineEdit, QComboBox, QSpinBox, QMessageBox,
    QGroupBox, QTextEdit, QTableWidget, QTableWidgetItem,
    QHeaderView, QTabWidget, QListWidget, QListWidgetItem,
    QDialog, QDialogButtonBox, QCheckBox
)
from PyQt6.QtCore import Qt, QTimer
from PyQt6.QtGui import QFont

# استيراد requests للإرسال
try:
    import requests
except ImportError:
    print("جاري تثبيت requests...")
    os.system("pip install requests")
    import requests

# ==================== ثوابت ====================
ADMIN_IDS = [6075014046, 5697155314, 8114043468]
DB_TIMEOUT = 30
CACHE_TTL = 300

# ==================== ستايل التطبيق ====================
STYLESHEET = """
QMainWindow { background-color: #1a1a2e; }
QWidget { color: #eaeaea; font-family: 'Segoe UI', Arial; font-size: 13px; }
QPushButton {
    background-color: #16213e;
    border: 1px solid #0f3460;
    border-radius: 8px;
    padding: 10px;
    color: #eaeaea;
    font-size: 13px;
}
QPushButton:hover { background-color: #0f3460; border-color: #e94560; }
QPushButton:pressed { background-color: #e94560; }
QPushButton#primaryBtn { background-color: #e94560; font-weight: bold; }
QPushButton#primaryBtn:hover { background-color: #ff6b6b; }
QLabel { color: #eaeaea; }
QLabel#title { font-size: 24px; font-weight: bold; color: #e94560; }
QLineEdit {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    padding: 8px;
    color: #eaeaea;
    font-size: 13px;
}
QLineEdit:focus { border-color: #e94560; }
QComboBox {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    padding: 8px;
    color: #eaeaea;
}
QComboBox:hover { border-color: #e94560; }
QSpinBox {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    padding: 8px;
    color: #eaeaea;
}
QTableWidget {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    color: #eaeaea;
    gridline-color: #0f3460;
}
QTableWidget::item { padding: 5px; }
QTableWidget::item:selected { background-color: #e94560; }
QHeaderView::section {
    background-color: #0f3460;
    color: #eaeaea;
    padding: 8px;
    border: 1px solid #16213e;
    font-weight: bold;
}
QScrollArea { background-color: transparent; border: none; }
QTabWidget::pane {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
}
QTabBar::tab {
    background-color: #0f3460;
    color: #eaeaea;
    padding: 10px 20px;
    border-top-left-radius: 8px;
    border-top-right-radius: 8px;
}
QTabBar::tab:selected { background-color: #e94560; }
QGroupBox {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    margin-top: 10px;
    padding-top: 10px;
    color: #e94560;
    font-weight: bold;
}
QTextEdit {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    color: #eaeaea;
}
QListWidget {
    background-color: #16213e;
    border: 2px solid #0f3460;
    border-radius: 8px;
    color: #eaeaea;
}
QListWidget::item { padding: 8px; border-bottom: 1px solid #0f3460; }
QListWidget::item:selected { background-color: #e94560; }
QListWidget::item:hover { background-color: #0f3460; }
"""

# ==================== قاعدة البيانات ====================
class Database:
    def __init__(self, db_path='ak_jumper.db'):
        self.db_path = db_path
        self.conn = sqlite3.connect(db_path, check_same_thread=False, timeout=DB_TIMEOUT)
        self.conn.row_factory = sqlite3.Row
        self.cursor = self.conn.cursor
        self.cache = {}
        self.cache_lock = threading.Lock()
        self.init_tables()

    def init_tables(self):
        """إنشاء الجداول"""
        c = self.conn.cursor()

        c.execute('''CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            username TEXT,
            name TEXT,
            last_use TEXT,
            banned INTEGER DEFAULT 0,
            admin INTEGER DEFAULT 0,
            allowed INTEGER DEFAULT 0,
            created_at TEXT,
            total_requests INTEGER DEFAULT 0
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS games_af (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            display_name TEXT,
            package TEXT,
            dev_key TEXT,
            emoji TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS games_singular (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            display_name TEXT,
            package TEXT,
            app_key TEXT,
            emoji TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS games_adj (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT UNIQUE,
            display_name TEXT,
            app_token TEXT,
            emoji TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS events_af (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER,
            event_name TEXT,
            display_name TEXT,
            event_type TEXT,
            is_purchase INTEGER DEFAULT 0
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS events_singular (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER,
            event_name TEXT,
            display_name TEXT,
            event_type TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS events_adj (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            game_id INTEGER,
            event_name TEXT,
            event_token TEXT,
            display_name TEXT,
            level_value INTEGER
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS proxies (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER UNIQUE,
            proxy_type TEXT,
            proxy_host TEXT,
            proxy_port INTEGER,
            proxy_user TEXT,
            proxy_pass TEXT,
            created_date TEXT
        )''')

        c.execute('''CREATE TABLE IF NOT EXISTS farm_tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            task_name TEXT UNIQUE,
            platform TEXT,
            game_id INTEGER,
            game_name TEXT,
            start_level INTEGER,
            end_level INTEGER,
            total_days INTEGER,
            mode TEXT,
            current_day INTEGER,
            current_level INTEGER,
            status TEXT,
            created_date TEXT,
            aifa TEXT,
            gaid TEXT,
            uid TEXT,
            af_uid TEXT,
            gps_adid TEXT
        )''')

        self.conn.commit()
        self.add_initial_data()

    def add_initial_data(self):
        """إضافة البيانات الأولية"""
        c = self.conn.cursor()

        # ألعاب AppsFlyer
        af_games = [
            ("dice_dream", "Dice Dreams", "com.superplaystudios.dicedreams", "Hn5qYjVAaRNJYDcwF4LaWF", "🎲"),
            ("royal_match", "Royal Match", "com.dreamgames.royalmatch", "B27HnbGEcbWC2fv79DDhcb", "👑"),
            ("coin_master", "Coin Master", "com.moonactive.coinmaster", "H3KjoCRVTiVgA5mWSAHtCe", "🎲"),
            ("domino_dreams", "Domino Dreams", "com.screenshake.dominodreams", "Hn5qYjVAaRNJYDcwF4LaWF", "🃏"),
            ("merge_gardens", "Merge Gardens", "com.futureplay.mergematch", "nr8SibwpFjcKGBQNpDdttd", "🌺"),
        ]

        for game in af_games:
            try:
                c.execute("INSERT OR IGNORE INTO games_af (name, display_name, package, dev_key, emoji) VALUES (?, ?, ?, ?, ?)", game)
            except:
                pass

        # ألعاب Singular
        sg_games = [
            ("animals_coins", "Animals & Coins", "com.innplaylabs.animalkingdomraid", "innplay_labs_33d87c9b", "🦁"),
            ("pop_slots", "POP Slots", "com.playstudios.popslots", "playstudios_3852f898", "🎰"),
            ("mgm_slots", "MGM Slots", "com.playstudios.showstar", "playstudios_3852f898", "🎰"),
        ]

        for game in sg_games:
            try:
                c.execute("INSERT OR IGNORE INTO games_singular (name, display_name, package, app_key, emoji) VALUES (?, ?, ?, ?, ?)", game)
            except:
                pass

        # ألعاب Adjust
        adj_games = [
            ("get_color", "Get Color", "367kicwptj5s", "🎨"),
            ("clock_maker", "Clock Maker", "367kicwptj5s", "⏰"),
            ("merge_blocks", "2048 Merge Blocks", "367kicwptj5s", "🔲"),
        ]

        for game in adj_games:
            try:
                c.execute("INSERT OR IGNORE INTO games_adj (name, display_name, app_token, emoji) VALUES (?, ?, ?, ?)", game)
            except:
                pass

        # أحداث AppsFlyer
        c.execute("SELECT id FROM games_af WHERE name = 'dice_dream'")
        dd = c.fetchone()
        if dd:
            c.execute("INSERT OR IGNORE INTO events_af (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (dd[0], "af_kingdom_3_restored", "Kingdom 3", "kingdom"))
            c.execute("INSERT OR IGNORE INTO events_af (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (dd[0], "af_kingdom_18_restored", "Kingdom 18", "kingdom"))

        c.execute("SELECT id FROM games_af WHERE name = 'royal_match'")
        rm = c.fetchone()
        if rm:
            c.execute("INSERT OR IGNORE INTO events_af (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (rm[0], "level_3", "Level 3", "level"))
            c.execute("INSERT OR IGNORE INTO events_af (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (rm[0], "area_2", "Area 2", "area"))

        # أحداث Singular
        c.execute("SELECT id FROM games_singular WHERE name = 'animals_coins'")
        ac = c.fetchone()
        if ac:
            c.execute("INSERT OR IGNORE INTO events_singular (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (ac[0], "Reach Level 3", "Level 3", "level"))

        # أحداث Adjust
        c.execute("SELECT id FROM games_adj WHERE name = 'get_color'")
        gc = c.fetchone()
        if gc:
            events = [(15, "8t8nb3"), (30, "uwq9v8"), (50, "fdlgyk"), (100, "txq8if")]
            for lvl, token in events:
                c.execute("INSERT OR IGNORE INTO events_adj (game_id, event_name, event_token, display_name, level_value) VALUES (?, ?, ?, ?, ?)",
                         (gc[0], f"level_{lvl}", token, f"Level {lvl}", lvl))

        self.conn.commit()

    def get_games_af(self):
        c = self.conn.cursor()
        return c.execute("SELECT id, name, display_name, package, dev_key, emoji FROM games_af").fetchall()

    def get_games_singular(self):
        c = self.conn.cursor()
        return c.execute("SELECT id, name, display_name, package, app_key, emoji FROM games_singular").fetchall()

    def get_games_adj(self):
        c = self.conn.cursor()
        return c.execute("SELECT id, name, display_name, app_token, emoji FROM games_adj").fetchall()

    def get_events_af(self, game_id):
        c = self.conn.cursor()
        return c.execute("SELECT id, event_name, display_name FROM events_af WHERE game_id = ? AND is_purchase = 0", (game_id,)).fetchall()

    def get_events_singular(self, game_id):
        c = self.conn.cursor()
        return c.execute("SELECT id, event_name, display_name FROM events_singular WHERE game_id = ?", (game_id,)).fetchall()

    def get_events_adj(self, game_id):
        c = self.conn.cursor()
        return c.execute("SELECT id, event_name, event_token, display_name FROM events_adj WHERE game_id = ?", (game_id,)).fetchall()

    def get_proxy(self, user_id=1):
        c = self.conn.cursor()
        return c.execute("SELECT proxy_type, proxy_host, proxy_port, proxy_user, proxy_pass FROM proxies WHERE user_id = ?", (user_id,)).fetchone()

    def save_proxy(self, user_id, ptype, host, port, user, pwd):
        c = self.conn.cursor()
        c.execute("INSERT OR REPLACE INTO proxies (user_id, proxy_type, proxy_host, proxy_port, proxy_user, proxy_pass, created_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                 (user_id, ptype, host, port, user, pwd, datetime.now().isoformat()))
        self.conn.commit()

    def delete_proxy(self, user_id):
        c = self.conn.cursor()
        c.execute("DELETE FROM proxies WHERE user_id = ?", (user_id,))
        self.conn.commit()

    def add_game(self, platform, name, display, package, key, emoji):
        c = self.conn.cursor()
        if platform == "af":
            c.execute("INSERT INTO games_af (name, display_name, package, dev_key, emoji) VALUES (?, ?, ?, ?, ?)",
                     (name, display, package, key, emoji))
        elif platform == "adj":
            c.execute("INSERT INTO games_adj (name, display_name, app_token, emoji) VALUES (?, ?, ?, ?)",
                     (name, display, key, emoji))
        else:
            c.execute("INSERT INTO games_singular (name, display_name, package, app_key, emoji) VALUES (?, ?, ?, ?, ?)",
                     (name, display, package, key, emoji))
        self.conn.commit()

    def add_event(self, platform, game_id, event_name, display, token=None):
        c = self.conn.cursor()
        if platform == "af":
            c.execute("INSERT INTO events_af (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (game_id, event_name, display, "custom"))
        elif platform == "adj":
            c.execute("INSERT INTO events_adj (game_id, event_name, event_token, display_name, level_value) VALUES (?, ?, ?, ?, ?)",
                     (game_id, event_name, token, display, 0))
        else:
            c.execute("INSERT INTO events_singular (game_id, event_name, display_name, event_type) VALUES (?, ?, ?, ?)",
                     (game_id, event_name, display, "custom"))
        self.conn.commit()

    def create_farm(self, user_id, platform, game_id, game_name, start, end, days, mode, gaid, af_uid):
        c = self.conn.cursor()
        task_name = f"Farm_{int(datetime.now().timestamp())}"
        c.execute("""INSERT INTO farm_tasks
            (user_id, task_name, platform, game_id, game_name, start_level, end_level, total_days, mode, current_day, current_level, status, created_date, gaid, af_uid, aifa, gps_adid)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
                 (user_id, task_name, platform, game_id, game_name, start, end, days, mode, 1, start, "running",
                  datetime.now().isoformat(), gaid if platform == "af" else "", af_uid if platform == "af" else "",
                  gaid if platform in ["adj", "singular"] else "", gaid if platform == "adj" else ""))
        self.conn.commit()
        return task_name

    def get_farms(self, user_id=1):
        c = self.conn.cursor()
        return c.execute("SELECT id, task_name, game_name, current_level, end_level, mode, status FROM farm_tasks WHERE user_id = ? AND status = 'running'", (user_id,)).fetchall()

# ==================== وظائف الإرسال ====================
def send_af(pkg, dev_key, gaid, af_uid, event_name, revenue=None, proxy=None):
    """إرسال إلى AppsFlyer"""
    if not pkg or not dev_key:
        return 400, "Package and Dev Key required"

    url = f"https://api2.appsflyer.com/inappevent/{pkg}"
    current_ts = int(time.time() * 1000)

    payload = {
        "appsflyer_id": af_uid,
        "advertising_id": gaid,
        "eventName": event_name,
        "eventTime": current_ts,
        "eventValue": {},
        "device_model": "SM-S911B",
        "os_version": "Android 14",
        "sdk_version": "6.15.0",
        "app_version_name": "2.3.0",
        "network": "WiFi",
        "language": "en-US",
        "timezone": "Asia/Riyadh"
    }

    if revenue:
        payload["eventRevenue"] = str(revenue)
        payload["eventCurrency"] = "USD"
        payload["eventValue"] = {
            "af_content_id": f"combo_{random.randint(1,50)}",
            "af_content_type": "purchase",
            "af_receipt_id": str(uuid.uuid4()),
            "af_transaction_id": str(uuid.uuid4()),
            "af_currency": "USD",
            "af_price": str(revenue)
        }
    else:
        level_num = ''.join(filter(str.isdigit, event_name))
        if level_num:
            payload["eventValue"] = {
                "af_level": level_num,
                "af_score": str(random.randint(1000, 50000)),
                "af_duration": str(random.randint(30, 300))
            }

    headers = {
        "Authentication": dev_key,
        "User-Agent": "AppsFlyer-Android-SDK/6.15.0 (Linux; Android 14; SM-S911B)",
        "Content-Type": "application/json",
        "Accept": "*/*"
    }

    try:
        if proxy:
            r = requests.post(url, json=payload, headers=headers, timeout=30, proxies=proxy)
        else:
            r = requests.post(url, json=payload, headers=headers, timeout=30)
        return r.status_code, r.text
    except Exception as e:
        return 500, str(e)

def send_adj(app_token, event_token, gps_adid, proxy=None):
    """إرسال إلى Adjust"""
    url = "https://s2s.adjust.com/event"

    params = {
        "app_token": app_token,
        "event_token": event_token,
        "gps_adid": gps_adid,
        "s2s": "1",
        "created_at": int(time.time())
    }

    headers = {
        "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
        "Accept": "application/json"
    }

    try:
        if proxy:
            r = requests.get(url, params=params, headers=headers, timeout=30, proxies=proxy)
        else:
            r = requests.get(url, params=params, headers=headers, timeout=30)
        return r.status_code, r.text
    except Exception as e:
        return 500, str(e)

def send_singular(event_name, aifa, uid, package, app_key, proxy=None):
    """إرسال إلى Singular"""
    url = "https://s2s.singular.net/api/v1/evt"

    params = {
        "a": app_key,
        "p": "Android",
        "i": package,
        "aifa": aifa,
        "u": uid or "",
        "utime": int(time.time()),
        "n": event_name
    }

    params = {k: v for k, v in params.items() if v}

    headers = {
        "User-Agent": "SingularS2S/1.0",
        "Accept": "application/json"
    }

    try:
        if proxy:
            r = requests.get(url, params=params, headers=headers, timeout=30, proxies=proxy)
        else:
            r = requests.get(url, params=params, headers=headers, timeout=30)
        return r.status_code, r.text
    except Exception as e:
        return 500, str(e)

# ==================== واجهة المستخدم ====================
class SidebarButton(QPushButton):
    def __init__(self, text, icon="", parent=None):
        super().__init__(f"{icon} {text}" if icon else text, parent)
        self.setMinimumHeight(45)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

class CardWidget(QFrame):
    def __init__(self, title, icon="", parent=None):
        super().__init__(parent)
        self.setStyleSheet("QFrame { background-color: #16213e; border: 2px solid #0f3460; border-radius: 12px; } QFrame:hover { border-color: #e94560; }")

        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        title_layout = QHBoxLayout()
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 32px;")
        title_layout.addWidget(icon_label)

        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 18px; font-weight: bold;")
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        layout.addLayout(title_layout)

        self.content_widget = QWidget()
        self.content_layout = QVBoxLayout(self.content_widget)
        self.content_layout.setContentsMargins(0, 0, 0, 0)
        layout.addWidget(self.content_widget)

# ==================== صفحة Dashboard ====================
class DashboardPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        title_layout = QHBoxLayout()
        title_label = QLabel("لوحة التحكم")
        title_label.setObjectName("title")
        title_layout.addWidget(title_label)
        title_layout.addStretch()
        layout.addLayout(title_layout)

        grid = QGridLayout()
        grid.setSpacing(15)

        cards = [
            ("AppsFlyer", "📱", "af"),
            ("Adjust", "📊", "adj"),
            ("Singular", "🌟", "singular"),
            ("المزرعة", "🌾", "farm"),
            ("البروكسي", "🔧", "proxy"),
            ("المدير", "👑", "admin"),
        ]

        for i, (title, icon, page) in enumerate(cards):
            card = CardWidget(title, icon)
            btn = QPushButton("فتح")
            btn.setObjectName("primaryBtn")
            btn.clicked.connect(lambda checked, p=page: self.main_window.switch_page(p))
            card.content_layout.addWidget(btn)
            grid.addWidget(card, i // 2, i % 2)

        layout.addLayout(grid)
        layout.addStretch()

# ==================== صفحة AppsFlyer ====================
class AppsFlyerPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.current_game = None
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.setFixedWidth(100)
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("AppsFlyer")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("بحث...")
        self.search_input.setFixedWidth(250)
        self.search_input.textChanged.connect(self.filter_games)
        header.addWidget(self.search_input)

        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        self.games_layout = QVBoxLayout(scroll_widget)
        self.games_layout.setSpacing(10)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        self.send_widget = QWidget()
        send_layout = QVBoxLayout(self.send_widget)

        self.game_info_label = QLabel()
        self.game_info_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #e94560;")
        send_layout.addWidget(self.game_info_label)

        data_group = QGroupBox("بيانات الإرسال")
        data_layout = QGridLayout(data_group)

        data_layout.addWidget(QLabel("GAID:"), 0, 0)
        self.gaid_input = QLineEdit()
        self.gaid_input.setPlaceholderText("8de8604d-1318-4fd0-907c-402ea9de2529")
        data_layout.addWidget(self.gaid_input, 0, 1)

        data_layout.addWidget(QLabel("AF UID:"), 1, 0)
        self.afuid_input = QLineEdit()
        self.afuid_input.setPlaceholderText("1777078015955-4325801374339884483")
        data_layout.addWidget(self.afuid_input, 1, 1)

        send_layout.addWidget(data_group)

        events_group = QGroupBox("اختر الحدث")
        events_layout = QVBoxLayout(events_group)
        self.events_list = QListWidget()
        events_layout.addWidget(self.events_list)

        self.custom_event = QLineEdit()
        self.custom_event.setPlaceholderText("حدث مخصص...")
        events_layout.addWidget(self.custom_event)
        send_layout.addWidget(events_group)

        purchase_group = QGroupBox("قيمة الشراء (اختياري)")
        purchase_layout = QHBoxLayout(purchase_group)
        self.revenue_input = QLineEdit()
        self.revenue_input.setPlaceholderText("0.99")
        purchase_layout.addWidget(self.revenue_input)
        send_layout.addWidget(purchase_group)

        self.send_btn = QPushButton("إرسال الحدث")
        self.send_btn.setObjectName("primaryBtn")
        self.send_btn.clicked.connect(self.send_event)
        send_layout.addWidget(self.send_btn)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        send_layout.addWidget(self.result_label)

        layout.addWidget(self.send_widget)
        self.send_widget.hide()

        self.load_games()

    def load_games(self):
        games = self.main_window.db.get_games_af()
        self.game_buttons = []
        for game in games:
            btn = QPushButton(f"{game[5]} {game[2]}")
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, g=game: self.select_game(g))
            self.games_layout.addWidget(btn)
            self.game_buttons.append((btn, game[2]))

    def filter_games(self, text):
        for btn, name in self.game_buttons:
            btn.setVisible(text.lower() in name.lower())

    def select_game(self, game):
        self.current_game = {
            'id': game[0], 'name': game[1], 'display': game[2],
            'package': game[3], 'dev_key': game[4], 'emoji': game[5]
        }
        self.game_info_label.setText(f"{game[5]} {game[2]}")

        self.events_list.clear()
        events = self.main_window.db.get_events_af(game[0])
        for ev in events:
            item = QListWidgetItem(f"🎯 {ev[2]}")
            item.setData(Qt.ItemDataRole.UserRole, ev[1])
            self.events_list.addItem(item)

        self.send_widget.show()

    def send_event(self):
        if not self.current_game:
            QMessageBox.warning(self, "خطأ", "اختر لعبة")
            return

        gaid = self.gaid_input.text().strip()
        afuid = self.afuid_input.text().strip()

        if not gaid or not afuid:
            QMessageBox.warning(self, "خطأ", "أدخل GAID و AF UID")
            return

        current = self.events_list.currentItem()
        event_name = current.data(Qt.ItemDataRole.UserRole) if current else self.custom_event.text().strip()

        if not event_name:
            QMessageBox.warning(self, "خطأ", "اختر حدث")
            return

        revenue = None
        if self.revenue_input.text().strip():
            try:
                revenue = float(self.revenue_input.text())
            except:
                QMessageBox.warning(self, "خطأ", "قيمة الشراء غير صالحة")
                return

        proxy = self.get_proxy()

        self.send_btn.setEnabled(False)
        self.send_btn.setText("جاري الإرسال...")

        status, resp = send_af(self.current_game['package'], self.current_game['dev_key'], gaid, afuid, event_name, revenue, proxy)

        self.send_btn.setEnabled(True)
        self.send_btn.setText("إرسال الحدث")

        if status == 200:
            self.result_label.setText(f"✅ تم الإرسال بنجاح!\n{event_name}")
            self.result_label.setStyleSheet("color: #4CAF50; padding: 10px;")
        else:
            self.result_label.setText(f"❌ فشل ({status})\n{resp[:200]}")
            self.result_label.setStyleSheet("color: #f44336; padding: 10px;")

    def get_proxy(self):
        proxy_info = self.main_window.db.get_proxy()
        if not proxy_info:
            return None

        ptype, host, port, user, pwd = proxy_info
        auth = f"{user}:{pwd}@" if user and pwd else ""

        if ptype == "socks5":
            return {"socks5": f"socks5://{auth}{host}:{port}", "http": f"socks5://{auth}{host}:{port}"}
        return {"http": f"http://{auth}{host}:{port}", "https": f"http://{auth}{host}:{port}"}

# ==================== صفحة Adjust ====================
class AdjustPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.current_game = None
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.setFixedWidth(100)
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("Adjust")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        self.games_layout = QVBoxLayout(scroll_widget)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        self.send_widget = QWidget()
        send_layout = QVBoxLayout(self.send_widget)

        self.game_info_label = QLabel()
        self.game_info_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #e94560;")
        send_layout.addWidget(self.game_info_label)

        data_group = QGroupBox("بيانات الإرسال")
        data_layout = QGridLayout(data_group)

        data_layout.addWidget(QLabel("GPS ADID:"), 0, 0)
        self.gps_input = QLineEdit()
        data_layout.addWidget(self.gps_input, 0, 1)
        send_layout.addWidget(data_group)

        events_group = QGroupBox("اختر الحدث")
        events_layout = QVBoxLayout(events_group)
        self.events_list = QListWidget()
        events_layout.addWidget(self.events_list)
        send_layout.addWidget(events_group)

        self.send_btn = QPushButton("إرسال")
        self.send_btn.setObjectName("primaryBtn")
        self.send_btn.clicked.connect(self.send_event)
        send_layout.addWidget(self.send_btn)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        send_layout.addWidget(self.result_label)

        layout.addWidget(self.send_widget)
        self.send_widget.hide()

        self.load_games()

    def load_games(self):
        games = self.main_window.db.get_games_adj()
        self.game_buttons = []
        for game in games:
            btn = QPushButton(f"{game[4]} {game[2]}")
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, g=game: self.select_game(g))
            self.games_layout.addWidget(btn)
            self.game_buttons.append((btn, game[2]))

    def select_game(self, game):
        self.current_game = {'id': game[0], 'display': game[2], 'token': game[3], 'emoji': game[4]}
        self.game_info_label.setText(f"{game[4]} {game[2]}")

        self.events_list.clear()
        events = self.main_window.db.get_events_adj(game[0])
        for ev in events:
            item = QListWidgetItem(f"📊 {ev[3]}")
            item.setData(Qt.ItemDataRole.UserRole, ev[2])
            self.events_list.addItem(item)

        self.send_widget.show()

    def send_event(self):
        if not self.current_game:
            return

        gps = self.gps_input.text().strip()
        if not gps:
            QMessageBox.warning(self, "خطأ", "أدخل GPS ADID")
            return

        current = self.events_list.currentItem()
        if not current:
            QMessageBox.warning(self, "خطأ", "اختر حدث")
            return

        event_token = current.data(Qt.ItemDataRole.UserRole)
        proxy = self.get_proxy()

        self.send_btn.setEnabled(False)
        status, resp = send_adj(self.current_game['token'], event_token, gps, proxy)
        self.send_btn.setEnabled(True)

        if status == 200:
            self.result_label.setText(f"✅ تم الإرسال!")
            self.result_label.setStyleSheet("color: #4CAF50;")
        else:
            self.result_label.setText(f"❌ فشل ({status})")
            self.result_label.setStyleSheet("color: #f44336;")

    def get_proxy(self):
        proxy_info = self.main_window.db.get_proxy()
        if not proxy_info:
            return None
        ptype, host, port, user, pwd = proxy_info
        auth = f"{user}:{pwd}@" if user and pwd else ""
        if ptype == "socks5":
            return {"socks5": f"socks5://{auth}{host}:{port}"}
        return {"http": f"http://{auth}{host}:{port}"}

# ==================== صفحة Singular ====================
class SingularPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.current_game = None
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("Singular")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll_widget = QWidget()
        self.games_layout = QVBoxLayout(scroll_widget)
        scroll.setWidget(scroll_widget)
        layout.addWidget(scroll)

        self.send_widget = QWidget()
        send_layout = QVBoxLayout(self.send_widget)

        self.game_info_label = QLabel()
        self.game_info_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #e94560;")
        send_layout.addWidget(self.game_info_label)

        data_group = QGroupBox("بيانات الإرسال")
        data_layout = QGridLayout(data_group)

        data_layout.addWidget(QLabel("AIFA:"), 0, 0)
        self.aifa_input = QLineEdit()
        data_layout.addWidget(self.aifa_input, 0, 1)

        data_layout.addWidget(QLabel("User ID:"), 1, 0)
        self.uid_input = QLineEdit()
        data_layout.addWidget(self.uid_input, 1, 1)
        send_layout.addWidget(data_group)

        events_group = QGroupBox("اختر الحدث")
        events_layout = QVBoxLayout(events_group)
        self.events_list = QListWidget()
        events_layout.addWidget(self.events_list)

        self.custom_event = QLineEdit()
        self.custom_event.setPlaceholderText("حدث مخصص...")
        events_layout.addWidget(self.custom_event)
        send_layout.addWidget(events_group)

        self.send_btn = QPushButton("إرسال")
        self.send_btn.setObjectName("primaryBtn")
        self.send_btn.clicked.connect(self.send_event)
        send_layout.addWidget(self.send_btn)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        send_layout.addWidget(self.result_label)

        layout.addWidget(self.send_widget)
        self.send_widget.hide()

        self.load_games()

    def load_games(self):
        games = self.main_window.db.get_games_singular()
        self.game_buttons = []
        for game in games:
            btn = QPushButton(f"{game[5]} {game[2]}")
            btn.setMinimumHeight(50)
            btn.clicked.connect(lambda checked, g=game: self.select_game(g))
            self.games_layout.addWidget(btn)
            self.game_buttons.append((btn, game[2]))

    def select_game(self, game):
        self.current_game = {'id': game[0], 'display': game[2], 'package': game[3], 'app_key': game[4], 'emoji': game[5]}
        self.game_info_label.setText(f"{game[5]} {game[2]}")

        self.events_list.clear()
        events = self.main_window.db.get_events_singular(game[0])
        for ev in events:
            item = QListWidgetItem(f"🌟 {ev[2]}")
            item.setData(Qt.ItemDataRole.UserRole, ev[1])
            self.events_list.addItem(item)

        self.send_widget.show()

    def send_event(self):
        if not self.current_game:
            return

        aifa = self.aifa_input.text().strip()
        if not aifa:
            QMessageBox.warning(self, "خطأ", "أدخل AIFA")
            return

        current = self.events_list.currentItem()
        event_name = current.data(Qt.ItemDataRole.UserRole) if current else self.custom_event.text().strip()

        if not event_name:
            QMessageBox.warning(self, "خطأ", "اختر حدث")
            return

        uid = self.uid_input.text().strip()
        proxy = self.get_proxy()

        self.send_btn.setEnabled(False)
        status, resp = send_singular(event_name, aifa, uid, self.current_game['package'], self.current_game['app_key'], proxy)
        self.send_btn.setEnabled(True)

        if status == 200:
            self.result_label.setText("✅ تم الإرسال!")
            self.result_label.setStyleSheet("color: #4CAF50;")
        else:
            self.result_label.setText(f"❌ فشل ({status})")
            self.result_label.setStyleSheet("color: #f44336;")

    def get_proxy(self):
        proxy_info = self.main_window.db.get_proxy()
        if not proxy_info:
            return None
        ptype, host, port, user, pwd = proxy_info
        auth = f"{user}:{pwd}@" if user and pwd else ""
        if ptype == "socks5":
            return {"socks5": f"socks5://{auth}{host}:{port}"}
        return {"http": f"http://{auth}{host}:{port}"}

# ==================== صفحة المزرعة ====================
class FarmPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("مزرعة الجمبرة")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        tabs = QTabWidget()

        # تبويب إنشاء مزرعة
        create_tab = QWidget()
        create_layout = QVBoxLayout(create_tab)

        platform_group = QGroupBox("المنصة")
        platform_layout = QVBoxLayout(platform_group)
        self.platform_combo = QComboBox()
        self.platform_combo.addItem("AppsFlyer", "af")
        self.platform_combo.addItem("Adjust", "adj")
        self.platform_combo.addItem("Singular", "singular")
        platform_layout.addWidget(self.platform_combo)
        create_layout.addWidget(platform_group)

        game_group = QGroupBox("اللعبة")
        game_layout = QVBoxLayout(game_group)
        self.game_combo = QComboBox()
        self.load_games("af")
        self.platform_combo.currentIndexChanged.connect(self.on_platform_changed)
        game_layout.addWidget(self.game_combo)
        create_layout.addWidget(game_group)

        data_group = QGroupBox("البيانات")
        data_layout = QGridLayout(data_group)

        data_layout.addWidget(QLabel("GAID/AIFA:"), 0, 0)
        self.farm_id_input = QLineEdit()
        data_layout.addWidget(self.farm_id_input, 0, 1)

        data_layout.addWidget(QLabel("AF UID:"), 1, 0)
        self.farm_afuid_input = QLineEdit()
        data_layout.addWidget(self.farm_afuid_input, 1, 1)

        data_layout.addWidget(QLabel("مستوى البداية:"), 2, 0)
        self.start_spin = QSpinBox()
        self.start_spin.setRange(1, 10000)
        data_layout.addWidget(self.start_spin, 2, 1)

        data_layout.addWidget(QLabel("مستوى النهاية:"), 3, 0)
        self.end_spin = QSpinBox()
        self.end_spin.setRange(1, 10000)
        self.end_spin.setValue(50)
        data_layout.addWidget(self.end_spin, 3, 1)

        data_layout.addWidget(QLabel("عدد الأيام:"), 4, 0)
        self.days_spin = QSpinBox()
        self.days_spin.setRange(1, 365)
        self.days_spin.setValue(30)
        data_layout.addWidget(self.days_spin, 4, 1)
        create_layout.addWidget(data_group)

        mode_group = QGroupBox("الوضع")
        mode_layout = QVBoxLayout(mode_group)
        self.mode_combo = QComboBox()
        self.mode_combo.addItem("🛡️ آمن (1 لفل/يوم)", "safe")
        self.mode_combo.addItem("⚡ عادي (3 لفل/يوم)", "normal")
        self.mode_combo.addItem("🚀 سريع (5 لفل/يوم)", "fast")
        mode_layout.addWidget(self.mode_combo)
        create_layout.addWidget(mode_group)

        self.create_btn = QPushButton("🌾 إنشاء المزرعة")
        self.create_btn.setObjectName("primaryBtn")
        self.create_btn.clicked.connect(self.create_farm)
        create_layout.addWidget(self.create_btn)

        tabs.addTab(create_tab, "إنشاء")

        # تبويب المزارع
        farms_tab = QWidget()
        farms_layout = QVBoxLayout(farms_tab)

        self.farms_table = QTableWidget()
        self.farms_table.setColumnCount(5)
        self.farms_table.setHorizontalHeaderLabels(["المهمة", "اللعبة", "الحالي", "النهاية", "الحالة"])
        self.farms_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        farms_layout.addWidget(self.farms_table)

        refresh_btn = QPushButton("🔄 تحديث")
        refresh_btn.clicked.connect(self.load_farms)
        farms_layout.addWidget(refresh_btn)

        tabs.addTab(farms_tab, "المزارع")

        layout.addWidget(tabs)
        self.load_farms()

    def load_games(self, platform):
        self.game_combo.clear()
        if platform == "af":
            games = self.main_window.db.get_games_af()
            for g in games:
                self.game_combo.addItem(f"{g[5]} {g[2]}", (g[0], g[2]))
        elif platform == "adj":
            games = self.main_window.db.get_games_adj()
            for g in games:
                self.game_combo.addItem(f"{g[4]} {g[2]}", (g[0], g[2]))
        else:
            games = self.main_window.db.get_games_singular()
            for g in games:
                self.game_combo.addItem(f"{g[5]} {g[2]}", (g[0], g[2]))

    def on_platform_changed(self):
        self.load_games(self.platform_combo.currentData())

    def create_farm(self):
        proxy = self.main_window.db.get_proxy()
        if not proxy:
            QMessageBox.warning(self, "خطأ", "أضف بروكسي أولاً")
            return

        farm_id = self.farm_id_input.text().strip()
        if not farm_id:
            QMessageBox.warning(self, "خطأ", "أدخل GAID/AIFA")
            return

        game_data = self.game_combo.currentData()
        if not game_data:
            return

        game_id, game_name = game_data
        platform = self.platform_combo.currentData()
        start = self.start_spin.value()
        end = self.end_spin.value()
        days = self.days_spin.value()

        if end <= start:
            QMessageBox.warning(self, "خطأ", "النهاية أكبر من البداية")
            return

        task_name = self.main_window.db.create_farm(
            1, platform, game_id, game_name, start, end, days,
            self.mode_combo.currentData(), farm_id, self.farm_afuid_input.text().strip()
        )

        QMessageBox.information(self, "تم", f"تم إنشاء المزرعة\n{task_name}")
        self.load_farms()

    def load_farms(self):
        farms = self.main_window.db.get_farms()
        self.farms_table.setRowCount(len(farms))
        for i, farm in enumerate(farms):
            for j, val in enumerate(farm[1:]):  # تخطي ID
                self.farms_table.setItem(i, j, QTableWidgetItem(str(val)))

# ==================== صفحة البروكسي ====================
class ProxyPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("إعدادات البروكسي")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        status_group = QGroupBox("البروكسي الحالي")
        status_layout = QVBoxLayout(status_group)
        self.status_label = QLabel("❌ لا يوجد بروكسي")
        self.status_label.setStyleSheet("font-size: 16px; padding: 20px;")
        status_layout.addWidget(self.status_label)
        layout.addWidget(status_group)

        add_group = QGroupBox("إضافة بروكسي")
        add_layout = QGridLayout(add_group)

        add_layout.addWidget(QLabel("النوع:"), 0, 0)
        self.type_combo = QComboBox()
        self.type_combo.addItems(["HTTP", "SOCKS5"])
        add_layout.addWidget(self.type_combo, 0, 1)

        add_layout.addWidget(QLabel("IP:"), 1, 0)
        self.host_input = QLineEdit()
        add_layout.addWidget(self.host_input, 1, 1)

        add_layout.addWidget(QLabel("المنفذ:"), 1, 2)
        self.port_input = QLineEdit()
        add_layout.addWidget(self.port_input, 1, 3)

        add_layout.addWidget(QLabel("المستخدم:"), 2, 0)
        self.user_input = QLineEdit()
        add_layout.addWidget(self.user_input, 2, 1)

        add_layout.addWidget(QLabel("كلمة المرور:"), 2, 2)
        self.pass_input = QLineEdit()
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        add_layout.addWidget(self.pass_input, 2, 3)
        layout.addWidget(add_group)

        buttons_layout = QHBoxLayout()
        save_btn = QPushButton("💾 حفظ")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.save)
        buttons_layout.addWidget(save_btn)

        test_btn = QPushButton("🧪 اختبار")
        test_btn.clicked.connect(self.test)
        buttons_layout.addWidget(test_btn)

        delete_btn = QPushButton("🗑️ حذف")
        delete_btn.clicked.connect(self.delete)
        buttons_layout.addWidget(delete_btn)

        layout.addLayout(buttons_layout)

        self.result_label = QLabel()
        self.result_label.setWordWrap(True)
        layout.addWidget(self.result_label)

        layout.addStretch()
        self.load()

    def load(self):
        proxy = self.main_window.db.get_proxy()
        if proxy:
            ptype, host, port, user, pwd = proxy
            self.status_label.setText(f"✅ {ptype.upper()} | {host}:{port}")
            self.status_label.setStyleSheet("font-size: 16px; padding: 20px; color: #4CAF50;")
            self.host_input.setText(host)
            self.port_input.setText(str(port))
            self.user_input.setText(user or "")
            self.pass_input.setText(pwd or "")
            self.type_combo.setCurrentIndex(0 if ptype == "http" else 1)

    def save(self):
        ptype = "http" if self.type_combo.currentIndex() == 0 else "socks5"
        host = self.host_input.text().strip()
        port = self.port_input.text().strip()

        if not host or not port:
            QMessageBox.warning(self, "خطأ", "أدخل IP والمنفذ")
            return

        try:
            port_int = int(port)
        except:
            QMessageBox.warning(self, "خطأ", "المنفذ يجب أن يكون رقماً")
            return

        self.main_window.db.save_proxy(1, ptype, host, port_int, self.user_input.text(), self.pass_input.text())
        QMessageBox.information(self, "تم", "تم الحفظ")
        self.load()

    def test(self):
        proxy = self.main_window.db.get_proxy()
        if not proxy:
            self.result_label.setText("❌ لا يوجد بروكسي")
            return

        ptype, host, port, user, pwd = proxy
        auth = f"{user}:{pwd}@" if user and pwd else ""
        if ptype == "socks5":
            proxies = {"socks5": f"socks5://{auth}{host}:{port}"}
        else:
            proxies = {"http": f"http://{auth}{host}:{port}"}

        try:
            r = requests.get("https://api.ipify.org?format=json", proxies=proxies, timeout=15)
            if r.status_code == 200:
                ip = r.json().get('ip', 'Unknown')
                self.result_label.setText(f"✅ يعمل! IP: {ip}")
                self.result_label.setStyleSheet("color: #4CAF50;")
            else:
                self.result_label.setText("❌ لا يعمل")
        except Exception as e:
            self.result_label.setText(f"❌ خطأ: {str(e)}")

    def delete(self):
        self.main_window.db.delete_proxy(1)
        self.status_label.setText("❌ لا يوجد بروكسي")
        self.host_input.clear()
        self.port_input.clear()
        self.user_input.clear()
        self.pass_input.clear()
        QMessageBox.information(self, "تم", "تم الحذف")

# ==================== صفحة المدير ====================
class AdminPage(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.main_window = parent
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)

        header = QHBoxLayout()
        back_btn = QPushButton("رجوع")
        back_btn.clicked.connect(lambda: self.main_window.switch_page("dashboard"))
        header.addWidget(back_btn)

        title = QLabel("لوحة المدير")
        title.setObjectName("title")
        header.addWidget(title)
        header.addStretch()
        layout.addLayout(header)

        tabs = QTabWidget()

        # تبويب الإحصائيات
        stats_tab = QWidget()
        stats_layout = QVBoxLayout(stats_tab)
        self.stats_text = QTextEdit()
        self.stats_text.setReadOnly(True)
        stats_layout.addWidget(self.stats_text)

        refresh_btn = QPushButton("🔄 تحديث")
        refresh_btn.clicked.connect(self.load_stats)
        stats_layout.addWidget(refresh_btn)
        tabs.addTab(stats_tab, "الإحصائيات")

        # تبويب إضافة لعبة
        game_tab = QWidget()
        game_layout = QVBoxLayout(game_tab)

        game_group = QGroupBox("إضافة لعبة")
        game_form = QGridLayout(game_group)

        game_form.addWidget(QLabel("المنصة:"), 0, 0)
        self.game_platform = QComboBox()
        self.game_platform.addItems(["AppsFlyer", "Adjust", "Singular"])
        game_form.addWidget(self.game_platform, 0, 1)

        game_form.addWidget(QLabel("الاسم الداخلي:"), 1, 0)
        self.game_name = QLineEdit()
        game_form.addWidget(self.game_name, 1, 1)

        game_form.addWidget(QLabel("الاسم الظاهر:"), 2, 0)
        self.game_display = QLineEdit()
        game_form.addWidget(self.game_display, 2, 1)

        game_form.addWidget(QLabel("Package:"), 3, 0)
        self.game_package = QLineEdit()
        game_form.addWidget(self.game_package, 3, 1)

        game_form.addWidget(QLabel("المفتاح:"), 4, 0)
        self.game_key = QLineEdit()
        game_form.addWidget(self.game_key, 4, 1)

        game_form.addWidget(QLabel("الإيموجي:"), 5, 0)
        self.game_emoji = QLineEdit("🎮")
        game_form.addWidget(self.game_emoji, 5, 1)

        add_game_btn = QPushButton("➕ إضافة")
        add_game_btn.setObjectName("primaryBtn")
        add_game_btn.clicked.connect(self.add_game)
        game_layout.addWidget(game_group)
        game_layout.addWidget(add_game_btn)

        tabs.addTab(game_tab, "إضافة لعبة")

        # تبويب إضافة حدث
        event_tab = QWidget()
        event_layout = QVBoxLayout(event_tab)

        event_group = QGroupBox("إضافة حدث")
        event_form = QGridLayout(event_group)

        event_form.addWidget(QLabel("اللعبة:"), 0, 0)
        self.event_game = QComboBox()
        self.load_all_games()
        event_form.addWidget(self.event_game, 0, 1)

        event_form.addWidget(QLabel("اسم الحدث:"), 1, 0)
        self.event_name = QLineEdit()
        event_form.addWidget(self.event_name, 1, 1)

        event_form.addWidget(QLabel("الاسم الظاهر:"), 2, 0)
        self.event_display = QLineEdit()
        event_form.addWidget(self.event_display, 2, 1)

        event_form.addWidget(QLabel("Token (Adjust):"), 3, 0)
        self.event_token = QLineEdit()
        event_form.addWidget(self.event_token, 3, 1)

        add_event_btn = QPushButton("🎯 إضافة")
        add_event_btn.setObjectName("primaryBtn")
        add_event_btn.clicked.connect(self.add_event)
        event_layout.addWidget(event_group)
        event_layout.addWidget(add_event_btn)

        tabs.addTab(event_tab, "إضافة حدث")

        layout.addWidget(tabs)
        self.load_stats()

    def load_stats(self):
        af = len(self.main_window.db.get_games_af())
        adj = len(self.main_window.db.get_games_adj())
        sg = len(self.main_window.db.get_games_singular())
        farms = len(self.main_window.db.get_farms())

        text = f"""
╭━━━━━━━━━━━━━━━━━━━━━╮
┃ 📊 إحصائيات النظام
╰━━━━━━━━━━━━━━━━━━━━━╯

🎮 الألعاب:
┣ 📱 AppsFlyer: {af}
┣ 📊 Adjust: {adj}
┗ 🌟 Singular: {sg}

🌾 مزارع نشطة: {farms}
        """
        self.stats_text.setText(text)

    def load_all_games(self):
        self.event_game.clear()
        for g in self.main_window.db.get_games_af():
            self.event_game.addItem(f"[AF] {g[2]}", ("af", g[0]))
        for g in self.main_window.db.get_games_adj():
            self.event_game.addItem(f"[ADJ] {g[2]}", ("adj", g[0]))
        for g in self.main_window.db.get_games_singular():
            self.event_game.addItem(f"[SG] {g[2]}", ("singular", g[0]))

    def add_game(self):
        platform = ["af", "adj", "singular"][self.game_platform.currentIndex()]
        name = self.game_name.text().strip()
        display = self.game_display.text().strip()
        package = self.game_package.text().strip()
        key = self.game_key.text().strip()
        emoji = self.game_emoji.text().strip() or "🎮"

        if not name or not display or not key:
            QMessageBox.warning(self, "خطأ", "أدخل البيانات كاملة")
            return

        try:
            self.main_window.db.add_game(platform, name, display, package, key, emoji)
            QMessageBox.information(self, "تم", f"تم إضافة {display}")
            self.game_name.clear()
            self.game_display.clear()
            self.game_package.clear()
            self.game_key.clear()
        except Exception as e:
            QMessageBox.warning(self, "خطأ", str(e))

    def add_event(self):
        data = self.event_game.currentData()
        if not data:
            return

        platform, game_id = data
        name = self.event_name.text().strip()
        display = self.event_display.text().strip()
        token = self.event_token.text().strip()

        if not name or not display:
            QMessageBox.warning(self, "خطأ", "أدخل البيانات")
            return

        try:
            self.main_window.db.add_event(platform, game_id, name, display, token if platform == "adj" else None)
            QMessageBox.information(self, "تم", f"تم إضافة {display}")
            self.event_name.clear()
            self.event_display.clear()
            self.event_token.clear()
        except Exception as e:
            QMessageBox.warning(self, "خطأ", str(e))

# ==================== النافذة الرئيسية ====================
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AK Jumper Desktop")
        self.setGeometry(100, 100, 1200, 800)
        self.setMinimumSize(1000, 600)
        self.setStyleSheet(STYLESHEET)

        # قاعدة البيانات
        self.db = Database()

        # الواجهة
        central = QWidget()
        self.setCentralWidget(central)

        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # الشريط الجانبي
        sidebar = self.create_sidebar()
        main_layout.addWidget(sidebar)

        # المحتوى
        self.stack = QStackedWidget()
        main_layout.addWidget(self.stack, stretch=1)

        # الصفحات
        self.pages = {}
        self.pages["dashboard"] = DashboardPage(self)
        self.pages["af"] = AppsFlyerPage(self)
        self.pages["adj"] = AdjustPage(self)
        self.pages["singular"] = SingularPage(self)
        self.pages["farm"] = FarmPage(self)
        self.pages["proxy"] = ProxyPage(self)
        self.pages["admin"] = AdminPage(self)

        for page in self.pages.values():
            self.stack.addWidget(page)

        self.switch_page("dashboard")

    def create_sidebar(self):
        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setStyleSheet("QFrame { background-color: #0f3460; }")

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(10, 20, 10, 20)
        layout.setSpacing(5)

        title = QLabel("AK Jumper")
        title.setStyleSheet("font-size: 20px; font-weight: bold; color: #e94560; padding: 10px;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        layout.addSpacing(20)

        menu = [
            ("الرئيسية", "🏠", "dashboard"),
            ("AppsFlyer", "📱", "af"),
            ("Adjust", "📊", "adj"),
            ("Singular", "🌟", "singular"),
            ("المزرعة", "🌾", "farm"),
            ("البروكسي", "🔧", "proxy"),
            ("المدير", "👑", "admin"),
        ]

        self.menu_buttons = {}
        for text, icon, key in menu:
            btn = SidebarButton(text, icon)
            btn.clicked.connect(lambda checked, k=key: self.switch_page(k))
            layout.addWidget(btn)
            self.menu_buttons[key] = btn

        layout.addStretch()

        version = QLabel("v1.0.0")
        version.setStyleSheet("color: #666; font-size: 11px;")
        version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(version)

        return sidebar

    def switch_page(self, key):
        if key in self.pages:
            self.stack.setCurrentWidget(self.pages[key])
            for k, btn in self.menu_buttons.items():
                if k == key:
                    btn.setStyleSheet("background-color: #e94560;")
                else:
                    btn.setStyleSheet("")

# ==================== نقطة الدخول ====================
def main():
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    window = MainWindow()
    window.show()
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
