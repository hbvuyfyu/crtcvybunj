from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QComboBox, QLineEdit, QPushButton,
    QSpinBox, QGroupBox, QTextEdit, QMessageBox, QGridLayout
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from src.database import queries as db
from src.services.appsflyer import send_s2s_event, generate_device_id
from src.config import CURRENT_USER_ID
from src.middlewares import check_access, check_and_reserve_usage, rollback_usage


class EventWorker(QThread):
    result = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, params):
        super().__init__()
        self.params = params

    def run(self):
        try:
            result = send_s2s_event(**self.params)
            if result:
                self.result.emit(result)
            else:
                self.error.emit("No response from AppsFlyer")
        except Exception as e:
            self.error.emit(str(e))


class AppsFlyerPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("AppsFlyer S2S Events")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        # Game selection
        game_group = QGroupBox("Game Selection")
        game_layout = QVBoxLayout(game_group)
        game_row = QHBoxLayout()
        self.game_combo = QComboBox()
        self.game_combo.setPlaceholderText("Select a game...")
        self.game_combo.currentIndexChanged.connect(self.on_game_changed)
        game_row.addWidget(QLabel("Game:"))
        game_row.addWidget(self.game_combo, 1)
        game_layout.addLayout(game_row)

        self.event_combo = QComboBox()
        self.event_combo.setPlaceholderText("Select an event...")
        event_row = QHBoxLayout()
        event_row.addWidget(QLabel("Event:"))
        event_row.addWidget(self.event_combo, 1)
        game_layout.addLayout(event_row)
        layout.addWidget(game_group)

        # Device IDs
        device_group = QGroupBox("Device Identifiers")
        device_layout = QGridLayout(device_group)
        self.aifa_input = QLineEdit()
        self.aifa_input.setPlaceholderText("AIFA (Android ID)")
        self.gaid_input = QLineEdit()
        self.gaid_input.setPlaceholderText("GAID (Google Advertising ID)")
        self.af_uid_input = QLineEdit()
        self.af_uid_input.setPlaceholderText("AppsFlyer UID")
        device_layout.addWidget(QLabel("AIFA:"), 0, 0)
        device_layout.addWidget(self.aifa_input, 0, 1)
        device_layout.addWidget(QLabel("GAID:"), 1, 0)
        device_layout.addWidget(self.gaid_input, 1, 1)
        device_layout.addWidget(QLabel("AF UID:"), 2, 0)
        device_layout.addWidget(self.af_uid_input, 2, 1)

        gen_btn = QPushButton("Generate IDs")
        gen_btn.clicked.connect(self.generate_ids)
        device_layout.addWidget(gen_btn, 3, 0, 1, 2)
        layout.addWidget(device_group)

        # Event params
        params_group = QGroupBox("Event Parameters")
        params_layout = QGridLayout(params_group)
        self.level_spin = QSpinBox()
        self.level_spin.setRange(1, 9999)
        self.level_spin.setValue(1)
        self.revenue_input = QLineEdit()
        self.revenue_input.setPlaceholderText("Revenue (optional)")
        params_layout.addWidget(QLabel("Level:"), 0, 0)
        params_layout.addWidget(self.level_spin, 0, 1)
        params_layout.addWidget(QLabel("Revenue:"), 1, 0)
        params_layout.addWidget(self.revenue_input, 1, 1)
        layout.addWidget(params_group)

        # Send button
        btn_row = QHBoxLayout()
        self.send_btn = QPushButton("Send Event")
        self.send_btn.setObjectName("primaryBtn")
        self.send_btn.clicked.connect(self.send_event)
        btn_row.addWidget(self.send_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        # Log
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(150)
        layout.addWidget(self.log_area)
        layout.addStretch()

        self.load_games()

    def load_games(self):
        self.game_combo.clear()
        try:
            games = db.get_all_games_af()
            for g in games:
                emoji = g.get("emoji", "")
                name = g.get("display_name", g.get("name", ""))
                self.game_combo.addItem(f"{emoji} {name}", g)
        except Exception as e:
            self.log(f"Error loading games: {e}")

    def on_game_changed(self, index):
        self.event_combo.clear()
        game = self.game_combo.currentData()
        if not game:
            return
        try:
            events = db.get_af_events(game["id"])
            for ev in events:
                self.event_combo.addItem(ev.get("display_name", ev.get("event_name", "")), ev)
        except Exception as e:
            self.log(f"Error loading events: {e}")

    def generate_ids(self):
        self.aifa_input.setText(generate_device_id())
        self.gaid_input.setText(generate_device_id())
        af_uid = generate_device_id() + "-" + generate_device_id()
        self.af_uid_input.setText(af_uid)

    def send_event(self):
        game = self.game_combo.currentData()
        event = self.event_combo.currentData()
        if not game or not event:
            QMessageBox.warning(self, "Error", "Select a game and event first")
            return

        ok, msg = check_access(CURRENT_USER_ID)
        if not ok:
            QMessageBox.warning(self, "Access Denied", msg)
            return

        if not check_and_reserve_usage(CURRENT_USER_ID):
            QMessageBox.warning(self, "Limit Reached", "Daily usage limit reached")
            return

        revenue = None
        if self.revenue_input.text().strip():
            try:
                revenue = float(self.revenue_input.text().strip())
            except ValueError:
                pass

        params = {
            "dev_key": game.get("dev_key", ""),
            "app_id": game.get("package", ""),
            "event_name": event.get("event_name", ""),
            "bundle_id": game.get("package", ""),
            "af_uid": self.af_uid_input.text().strip(),
            "gaid": self.gaid_input.text().strip(),
            "aifa": self.aifa_input.text().strip(),
            "revenue": revenue,
            "level_value": self.level_spin.value() if event.get("event_type") == "level" else None,
        }

        self.send_btn.setEnabled(False)
        self.send_btn.setText("Sending...")
        self.worker = EventWorker(params)
        self.worker.result.connect(self.on_result)
        self.worker.error.connect(self.on_error)
        self.worker.start()
        self.log(f"Sending event: {event.get('event_name', '')} for {game.get('name', '')}")

    def on_result(self, result):
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send Event")
        status = result.get("status_code", 0)
        self.log(f"Response: status={status}")

    def on_error(self, err):
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send Event")
        rollback_usage(CURRENT_USER_ID)
        self.log(f"Error: {err}")

    def log(self, msg):
        self.log_area.append(f"[{self._timestamp()}] {msg}")

    def _timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
