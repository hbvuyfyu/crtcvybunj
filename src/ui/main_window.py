import sys
from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QStackedWidget, QFrame, QLabel,
    QApplication, QMessageBox
)
from PyQt6.QtCore import Qt, QSize
from PyQt6.QtGui import QIcon, QFont

from src.ui.theme import DARK_STYLE
from src.ui.pages.dashboard import DashboardPage
from src.ui.pages.appsflyer import AppsFlyerPage
from src.ui.pages.adjust import AdjustPage
from src.ui.pages.singular import SingularPage
from src.ui.pages.farm import FarmPage
from src.ui.pages.proxy import ProxyPage
from src.ui.pages.platform import PlatformPage
from src.ui.pages.subscription import SubscriptionPage
from src.ui.pages.admin import AdminPage
from src.ui.pages.settings_page import SettingsPage
from src.config import IS_ADMIN, CURRENT_USER_ID


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("AK Jumper - Desktop")
        self.setMinimumSize(1100, 700)
        self.resize(1280, 800)
        self.setup_ui()

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        layout = QHBoxLayout(central)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        # Sidebar
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(220)
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 10, 0, 10)
        sidebar_layout.setSpacing(0)

        # Logo
        logo_label = QLabel("AK Jumper")
        logo_label.setObjectName("title")
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        logo_label.setFont(QFont("Segoe UI", 20, QFont.Weight.Bold))
        logo_label.setStyleSheet("color: #e94560; padding: 20px 0; background: transparent;")
        sidebar_layout.addWidget(logo_label)

        version_label = QLabel("v1.0 Desktop")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("color: #666; font-size: 11px; background: transparent;")
        sidebar_layout.addWidget(version_label)
        sidebar_layout.addSpacing(20)

        # Nav buttons
        self.nav_buttons = []
        self.pages = []
        nav_items = [
            ("Dashboard", "dashboard"),
            ("AppsFlyer", "appsflyer"),
            ("Adjust", "adjust"),
            ("Singular", "singular"),
            ("Farm", "farm"),
            ("Proxy", "proxy"),
            ("Platform", "platform"),
            ("Subscription", "subscription"),
            ("Admin Panel", "admin"),
            ("Settings", "settings"),
        ]

        for name, page_id in nav_items:
            btn = QPushButton(name)
            btn.setObjectName("navBtn")
            btn.setCheckable(True)
            btn.setMinimumHeight(42)
            btn.clicked.connect(lambda checked, idx=len(self.nav_buttons): self.switch_page(idx))
            sidebar_layout.addWidget(btn)
            self.nav_buttons.append(btn)

        sidebar_layout.addStretch()

        # Status
        self.status_label = QLabel("Not Connected")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.setStyleSheet("color: #c0392b; font-size: 11px; padding: 10px; background: transparent;")
        sidebar_layout.addWidget(self.status_label)

        layout.addWidget(sidebar)

        # Page stack
        self.stack = QStackedWidget()
        self.stack.setStyleSheet("background-color: #1a1a2e;")

        page_classes = [
            DashboardPage, AppsFlyerPage, AdjustPage, SingularPage,
            FarmPage, ProxyPage, PlatformPage, SubscriptionPage,
            AdminPage, SettingsPage,
        ]
        for cls in page_classes:
            page = cls()
            self.stack.addWidget(page)
            self.pages.append(page)

        layout.addWidget(self.stack, 1)

        # Default page
        self.switch_page(0)

        # Update admin visibility
        self.update_admin_visibility()

    def switch_page(self, index):
        for i, btn in enumerate(self.nav_buttons):
            btn.setChecked(i == index)
        self.stack.setCurrentIndex(index)

    def update_admin_visibility(self):
        admin_btn = self.nav_buttons[8]  # Admin Panel
        admin_btn.setVisible(IS_ADMIN)
        if not IS_ADMIN and self.stack.currentIndex() == 8:
            self.switch_page(0)

    def set_connected(self, connected: bool):
        if connected:
            self.status_label.setText("Connected")
            self.status_label.setStyleSheet("color: #27ae60; font-size: 11px; padding: 10px; background: transparent;")
        else:
            self.status_label.setText("Not Connected")
            self.status_label.setStyleSheet("color: #c0392b; font-size: 11px; padding: 10px; background: transparent;")
