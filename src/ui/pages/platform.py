from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QPushButton, QGroupBox, QMessageBox
)
from PyQt6.QtCore import Qt
from src.database import queries as db
from src.config import CURRENT_USER_ID


class PlatformPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Platform Selection")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        desc = QLabel("Choose your mobile platform for device identifier generation")
        desc.setStyleSheet("color: #888; font-size: 13px; background: transparent;")
        layout.addWidget(desc)

        group = QGroupBox("Platform")
        group_layout = QHBoxLayout(group)

        self.android_btn = QPushButton("Android")
        self.android_btn.setObjectName("primaryBtn")
        self.android_btn.setCheckable(True)
        self.android_btn.setMinimumHeight(80)
        self.android_btn.clicked.connect(lambda: self.select_platform("android"))
        group_layout.addWidget(self.android_btn)

        self.ios_btn = QPushButton("iOS")
        self.ios_btn.setObjectName("primaryBtn")
        self.ios_btn.setCheckable(True)
        self.ios_btn.setMinimumHeight(80)
        self.ios_btn.clicked.connect(lambda: self.select_platform("ios"))
        group_layout.addWidget(self.ios_btn)

        layout.addWidget(group)

        # Info cards
        info_android = QGroupBox("Android Identifiers")
        ia_layout = QVBoxLayout(info_android)
        ia_layout.addWidget(QLabel("GAID - Google Advertising ID"))
        ia_layout.addWidget(QLabel("AIFA - Android ID"))
        ia_layout.addWidget(QLabel("GPS ADID - Google Play Services"))
        layout.addWidget(info_android)

        info_ios = QGroupBox("iOS Identifiers")
        ii_layout = QVBoxLayout(info_ios)
        ii_layout.addWidget(QLabel("IDFA - Identifier for Advertisers"))
        ii_layout.addWidget(QLabel("IDFV - Identifier for Vendors"))
        layout.addWidget(info_ios)

        layout.addStretch()

        # Load current
        self.load_platform()

    def load_platform(self):
        try:
            platform = db.get_user_platform(CURRENT_USER_ID)
            self.select_platform(platform)
        except Exception:
            self.select_platform("android")

    def select_platform(self, platform):
        self.android_btn.setChecked(platform == "android")
        self.ios_btn.setChecked(platform == "ios")
        self.android_btn.setStyleSheet(
            "background-color: #e94560; color: white; font-weight: bold; border: none; border-radius: 6px; padding: 20px;"
            if platform == "android"
            else "background-color: #0f3460; color: #a0a0b0; border: 1px solid #2c3e6b; border-radius: 6px; padding: 20px;"
        )
        self.ios_btn.setStyleSheet(
            "background-color: #e94560; color: white; font-weight: bold; border: none; border-radius: 6px; padding: 20px;"
            if platform == "ios"
            else "background-color: #0f3460; color: #a0a0b0; border: 1px solid #2c3e6b; border-radius: 6px; padding: 20px;"
        )
        try:
            db.set_user_platform(CURRENT_USER_ID, platform)
        except Exception:
            pass
