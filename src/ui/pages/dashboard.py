from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QFrame, QGridLayout, QPushButton, QMessageBox
)
from PyQt6.QtCore import Qt
from src.config import CURRENT_USER_ID, IS_ADMIN
from src.database import queries as db


class StatCard(QFrame):
    def __init__(self, title: str, value: str = "0", color: str = "#e94560"):
        super().__init__()
        self.setObjectName("card")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(8)

        val_label = QLabel(value)
        val_label.setObjectName("cardValue")
        val_label.setStyleSheet(f"color: {color}; font-size: 28px; font-weight: bold; background: transparent;")
        layout.addWidget(val_label)
        self.value_label = val_label

        title_label = QLabel(title)
        title_label.setObjectName("cardLabel")
        title_label.setStyleSheet("color: #888; font-size: 11px; background: transparent;")
        layout.addWidget(title_label)

    def set_value(self, val: str):
        self.value_label.setText(val)


class DashboardPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)

        # Title
        title = QLabel("Dashboard")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        # Subscription status card
        self.sub_frame = QFrame()
        self.sub_frame.setObjectName("card")
        sub_layout = QVBoxLayout(self.sub_frame)
        sub_layout.setContentsMargins(20, 20, 20, 20)
        self.sub_status = QLabel("Loading...")
        self.sub_status.setStyleSheet("font-size: 16px; color: #e0e0e0; background: transparent;")
        sub_layout.addWidget(self.sub_status)
        self.sub_details = QLabel("")
        self.sub_details.setStyleSheet("color: #888; font-size: 12px; background: transparent;")
        sub_layout.addWidget(self.sub_details)
        layout.addWidget(self.sub_frame)

        # Stats grid
        grid = QGridLayout()
        grid.setSpacing(16)

        self.cards = {}
        card_defs = [
            ("total_users", "Total Users", "#e94560"),
            ("allowed", "Allowed Users", "#27ae60"),
            ("banned", "Banned Users", "#c0392b"),
            ("requests", "Total Requests", "#2980b9"),
            ("farms", "Active Farms", "#f39c12"),
            ("active_subs", "Active Subscriptions", "#8e44ad"),
            ("pending_reqs", "Pending Payments", "#e67e22"),
        ]

        for i, (key, title, color) in enumerate(card_defs):
            card = StatCard(title, "0", color)
            row, col = divmod(i, 4)
            grid.addWidget(card, row, col)
            self.cards[key] = card

        layout.addLayout(grid)
        layout.addStretch()

        # Refresh button
        refresh_btn = QPushButton("Refresh Stats")
        refresh_btn.setObjectName("primaryBtn")
        refresh_btn.clicked.connect(self.refresh)
        layout.addWidget(refresh_btn)

    def refresh(self):
        try:
            stats = db.get_stats()
            for key, card in self.cards.items():
                card.set_value(str(stats.get(key, 0)))
        except Exception:
            pass

        try:
            sub = db.get_active_subscription(CURRENT_USER_ID)
            if sub:
                self.sub_status.setText(f"Active Subscription: {sub.get('plan_name', 'N/A')}")
                used = sub.get("daily_used", 0)
                limit = sub.get("daily_limit", 0)
                self.sub_details.setText(f"Daily Usage: {used}/{limit}")
                self.sub_status.setStyleSheet("font-size: 16px; color: #27ae60; background: transparent;")
            else:
                self.sub_status.setText("No Active Subscription")
                self.sub_details.setText("Subscribe to access features")
                self.sub_status.setStyleSheet("font-size: 16px; color: #c0392b; background: transparent;")
        except Exception:
            self.sub_status.setText("Error loading subscription")
