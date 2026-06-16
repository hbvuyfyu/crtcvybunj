from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QGroupBox,
    QTextEdit, QMessageBox, QGridLayout
)
from src.database import queries as db
from src.config import CURRENT_USER_ID


class ProxyPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Proxy Configuration")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        group = QGroupBox("Proxy Settings")
        grid = QGridLayout(group)

        self.type_combo = QComboBox()
        self.type_combo.addItems(["HTTP", "HTTPS", "SOCKS5"])
        grid.addWidget(QLabel("Type:"), 0, 0)
        grid.addWidget(self.type_combo, 0, 1)

        self.host_input = QLineEdit()
        self.host_input.setPlaceholderText("e.g. 192.168.1.1")
        grid.addWidget(QLabel("Host:"), 1, 0)
        grid.addWidget(self.host_input, 1, 1)

        self.port_input = QLineEdit()
        self.port_input.setPlaceholderText("e.g. 8080")
        grid.addWidget(QLabel("Port:"), 2, 0)
        grid.addWidget(self.port_input, 2, 1)

        self.user_input = QLineEdit()
        self.user_input.setPlaceholderText("Username (optional)")
        grid.addWidget(QLabel("Username:"), 3, 0)
        grid.addWidget(self.user_input, 3, 1)

        self.pass_input = QLineEdit()
        self.pass_input.setPlaceholderText("Password (optional)")
        self.pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        grid.addWidget(QLabel("Password:"), 4, 0)
        grid.addWidget(self.pass_input, 4, 1)

        btn_row = QHBoxLayout()
        save_btn = QPushButton("Save Proxy")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.save_proxy)
        btn_row.addWidget(save_btn)

        test_btn = QPushButton("Test Connection")
        test_btn.setObjectName("successBtn")
        test_btn.clicked.connect(self.test_proxy)
        btn_row.addWidget(test_btn)

        delete_btn = QPushButton("Delete Proxy")
        delete_btn.setObjectName("dangerBtn")
        delete_btn.clicked.connect(self.delete_proxy)
        btn_row.addWidget(delete_btn)

        grid.addLayout(btn_row, 5, 0, 1, 2)
        layout.addWidget(group)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(100)
        layout.addWidget(self.log_area)
        layout.addStretch()

        self.load_proxy()

    def load_proxy(self):
        try:
            proxy = db.get_proxy_for_user(CURRENT_USER_ID)
            if proxy:
                idx = self.type_combo.findText(proxy.get("proxy_type", "HTTP").upper())
                if idx >= 0:
                    self.type_combo.setCurrentIndex(idx)
                self.host_input.setText(proxy.get("host", ""))
                self.port_input.setText(str(proxy.get("port", "")))
                self.user_input.setText(proxy.get("username", ""))
                self.pass_input.setText(proxy.get("password", ""))
        except Exception as e:
            self.log(f"Error loading proxy: {e}")

    def save_proxy(self):
        try:
            port = int(self.port_input.text().strip() or "0")
            db.save_proxy(
                user_id=CURRENT_USER_ID,
                proxy_type=self.type_combo.currentText().lower(),
                host=self.host_input.text().strip(),
                port=port,
                username=self.user_input.text().strip(),
                password=self.pass_input.text().strip(),
            )
            self.log("Proxy saved successfully")
            QMessageBox.information(self, "Success", "Proxy configuration saved")
        except Exception as e:
            self.log(f"Error saving proxy: {e}")
            QMessageBox.warning(self, "Error", f"Failed to save proxy: {e}")

    def test_proxy(self):
        host = self.host_input.text().strip()
        if not host:
            QMessageBox.warning(self, "Error", "Enter a proxy host first")
            return
        self.log("Testing proxy connection... (feature requires proxy library)")

    def delete_proxy(self):
        try:
            db.delete_proxy(CURRENT_USER_ID)
            self.host_input.clear()
            self.port_input.clear()
            self.user_input.clear()
            self.pass_input.clear()
            self.log("Proxy deleted")
        except Exception as e:
            self.log(f"Error deleting proxy: {e}")

    def log(self, msg):
        self.log_area.append(f"[{self._timestamp()}] {msg}")

    def _timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
