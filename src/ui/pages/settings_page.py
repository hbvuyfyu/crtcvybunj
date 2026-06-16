from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QGroupBox, QMessageBox,
    QGridLayout, QTextEdit
)
from src.config import update_config, reload_config, DATABASE_URL, ADMIN_IDS, CURRENT_USER_ID
from src.database.connection import init_pool, close_pool


class SettingsPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        # Database connection
        db_group = QGroupBox("Database Connection")
        db_layout = QGridLayout(db_group)

        self.db_url_input = QLineEdit()
        self.db_url_input.setPlaceholderText("postgresql://user:pass@host:5432/dbname")
        self.db_url_input.setText(DATABASE_URL)
        db_layout.addWidget(QLabel("Database URL:"), 0, 0)
        db_layout.addWidget(self.db_url_input, 0, 1)

        connect_btn = QPushButton("Connect")
        connect_btn.setObjectName("successBtn")
        connect_btn.clicked.connect(self.connect_db)
        db_layout.addWidget(connect_btn, 1, 0)

        disconnect_btn = QPushButton("Disconnect")
        disconnect_btn.setObjectName("dangerBtn")
        disconnect_btn.clicked.connect(self.disconnect_db)
        db_layout.addWidget(disconnect_btn, 1, 1)

        self.db_status = QLabel("Not Connected")
        self.db_status.setStyleSheet("color: #c0392b; font-size: 12px; background: transparent;")
        db_layout.addWidget(self.db_status, 2, 0, 1, 2)
        layout.addWidget(db_group)

        # User settings
        user_group = QGroupBox("User Settings")
        user_layout = QGridLayout(user_group)

        self.user_id_input = QLineEdit()
        self.user_id_input.setText(str(CURRENT_USER_ID) if CURRENT_USER_ID else "")
        self.user_id_input.setPlaceholderText("Your user ID")
        user_layout.addWidget(QLabel("User ID:"), 0, 0)
        user_layout.addWidget(self.user_id_input, 0, 1)

        self.admin_ids_input = QLineEdit()
        self.admin_ids_input.setText(",".join(str(x) for x in ADMIN_IDS))
        self.admin_ids_input.setPlaceholderText("Admin IDs (comma-separated)")
        user_layout.addWidget(QLabel("Admin IDs:"), 1, 0)
        user_layout.addWidget(self.admin_ids_input, 1, 1)

        save_user_btn = QPushButton("Save User Settings")
        save_user_btn.setObjectName("primaryBtn")
        save_user_btn.clicked.connect(self.save_user_settings)
        user_layout.addWidget(save_user_btn, 2, 0, 1, 2)
        layout.addWidget(user_group)

        # Info
        info_group = QGroupBox("About")
        info_layout = QVBoxLayout(info_group)
        info_layout.addWidget(QLabel("AK Jumper Desktop v1.0"))
        info_layout.addWidget(QLabel("Mobile App Marketing Platform"))
        info_layout.addWidget(QLabel("Supports: AppsFlyer, Adjust, Singular"))
        layout.addWidget(info_group)

        layout.addStretch()

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(80)
        layout.addWidget(self.log_area)

    def connect_db(self):
        url = self.db_url_input.text().strip()
        if not url:
            QMessageBox.warning(self, "Error", "Enter a database URL")
            return
        try:
            close_pool()
            init_pool(url)
            update_config("database_url", url)
            self.db_status.setText("Connected")
            self.db_status.setStyleSheet("color: #27ae60; font-size: 12px; background: transparent;")
            self.log("Connected to database")

            # Try to get main window reference
            from PyQt6.QtWidgets import QApplication
            for w in QApplication.topLevelWidgets():
                if w.objectName() == "MainWindow" or hasattr(w, 'set_connected'):
                    w.set_connected(True)
                    break
        except Exception as e:
            self.db_status.setText(f"Error: {e}")
            self.db_status.setStyleSheet("color: #c0392b; font-size: 12px; background: transparent;")
            self.log(f"Connection error: {e}")

    def disconnect_db(self):
        try:
            close_pool()
            self.db_status.setText("Disconnected")
            self.db_status.setStyleSheet("color: #c0392b; font-size: 12px; background: transparent;")
            self.log("Disconnected from database")

            from PyQt6.QtWidgets import QApplication
            for w in QApplication.topLevelWidgets():
                if hasattr(w, 'set_connected'):
                    w.set_connected(False)
                    break
        except Exception as e:
            self.log(f"Error disconnecting: {e}")

    def save_user_settings(self):
        try:
            uid = int(self.user_id_input.text().strip() or "0")
            admin_str = self.admin_ids_input.text().strip()
            admins = [int(x.strip()) for x in admin_str.split(",") if x.strip().isdigit()]

            update_config("current_user_id", uid)
            update_config("admin_ids", admins)

            reload_config()

            self.log("User settings saved")

            # Update admin visibility in main window
            from PyQt6.QtWidgets import QApplication
            for w in QApplication.topLevelWidgets():
                if hasattr(w, 'update_admin_visibility'):
                    w.update_admin_visibility()
                    break

            QMessageBox.information(self, "Success", "Settings saved successfully")
        except Exception as e:
            QMessageBox.warning(self, "Error", f"Failed to save: {e}")
            self.log(f"Error saving settings: {e}")

    def log(self, msg):
        self.log_area.append(f"[{self._timestamp()}] {msg}")

    def _timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
