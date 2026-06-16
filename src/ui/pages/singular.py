from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QPushButton,
    QSpinBox, QGroupBox, QTextEdit, QMessageBox, QGridLayout
)
from PyQt6.QtCore import QThread, pyqtSignal
from src.database import queries as db
from src.services.singular import send_s2s_event, generate_idfa
from src.config import CURRENT_USER_ID
from src.middlewares import check_access, check_and_reserve_usage, rollback_usage


class SingularWorker(QThread):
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
                self.error.emit("No response from Singular")
        except Exception as e:
            self.error.emit(str(e))


class SingularPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Singular S2S Events")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        game_group = QGroupBox("Game Selection")
        game_layout = QVBoxLayout(game_group)
        self.game_combo = QComboBox()
        self.game_combo.setPlaceholderText("Select a game...")
        self.game_combo.currentIndexChanged.connect(self.on_game_changed)
        row = QHBoxLayout()
        row.addWidget(QLabel("Game:"))
        row.addWidget(self.game_combo, 1)
        game_layout.addLayout(row)

        self.event_combo = QComboBox()
        self.event_combo.setPlaceholderText("Select an event...")
        event_row = QHBoxLayout()
        event_row.addWidget(QLabel("Event:"))
        event_row.addWidget(self.event_combo, 1)
        game_layout.addLayout(event_row)
        layout.addWidget(game_group)

        device_group = QGroupBox("Device Identifiers (iOS)")
        device_layout = QGridLayout(device_group)
        self.idfa_input = QLineEdit()
        self.idfa_input.setPlaceholderText("IDFA")
        self.idfv_input = QLineEdit()
        self.idfv_input.setPlaceholderText("IDFV")
        self.singular_uid_input = QLineEdit()
        self.singular_uid_input.setPlaceholderText("Singular UID")
        device_layout.addWidget(QLabel("IDFA:"), 0, 0)
        device_layout.addWidget(self.idfa_input, 0, 1)
        device_layout.addWidget(QLabel("IDFV:"), 1, 0)
        device_layout.addWidget(self.idfv_input, 1, 1)
        device_layout.addWidget(QLabel("UID:"), 2, 0)
        device_layout.addWidget(self.singular_uid_input, 2, 1)
        gen_btn = QPushButton("Generate IDs")
        gen_btn.clicked.connect(self.generate_ids)
        device_layout.addWidget(gen_btn, 3, 0, 1, 2)
        layout.addWidget(device_group)

        params_group = QGroupBox("Event Parameters")
        params_layout = QGridLayout(params_group)
        self.level_spin = QSpinBox()
        self.level_spin.setRange(1, 9999)
        self.level_spin.setValue(1)
        params_layout.addWidget(QLabel("Level:"), 0, 0)
        params_layout.addWidget(self.level_spin, 0, 1)
        layout.addWidget(params_group)

        btn_row = QHBoxLayout()
        self.send_btn = QPushButton("Send Event")
        self.send_btn.setObjectName("primaryBtn")
        self.send_btn.clicked.connect(self.send_event)
        btn_row.addWidget(self.send_btn)
        btn_row.addStretch()
        layout.addLayout(btn_row)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(150)
        layout.addWidget(self.log_area)
        layout.addStretch()

        self.load_games()

    def load_games(self):
        self.game_combo.clear()
        try:
            games = db.get_all_games_singular()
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
            events = db.get_singular_events(game["id"])
            for ev in events:
                self.event_combo.addItem(ev.get("display_name", ev.get("event_name", "")), ev)
        except Exception as e:
            self.log(f"Error loading events: {e}")

    def generate_ids(self):
        self.idfa_input.setText(generate_idfa())
        self.idfv_input.setText(generate_idfa())
        self.singular_uid_input.setText(generate_idfa()[:12])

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

        params = {
            "app_key": game.get("app_key", ""),
            "package": game.get("package", ""),
            "event_name": event.get("event_name", ""),
            "event_type": event.get("event_type", "level"),
            "idfa": self.idfa_input.text().strip(),
            "idfv": self.idfv_input.text().strip(),
            "singular_uid": self.singular_uid_input.text().strip(),
            "level_value": self.level_spin.value(),
        }

        self.send_btn.setEnabled(False)
        self.send_btn.setText("Sending...")
        self.worker = SingularWorker(params)
        self.worker.result.connect(self.on_result)
        self.worker.error.connect(self.on_error)
        self.worker.start()
        self.log(f"Sending event: {event.get('event_name', '')}")

    def on_result(self, result):
        self.send_btn.setEnabled(True)
        self.send_btn.setText("Send Event")
        self.log(f"Response: status={result.get('status_code', 0)}")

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
