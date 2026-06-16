from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QGroupBox,
    QTextEdit, QMessageBox, QGridLayout, QFrame
)
from PyQt6.QtCore import QThread, pyqtSignal
from src.database import queries as db
from src.services.binance import verify_usdt_deposit
from src.config import CURRENT_USER_ID, IS_ADMIN


class BinanceVerifyWorker(QThread):
    result = pyqtSignal(dict)
    error = pyqtSignal(str)

    def __init__(self, api_key, api_secret, tx_id, expected_amount):
        super().__init__()
        self.api_key = api_key
        self.api_secret = api_secret
        self.tx_id = tx_id
        self.expected_amount = expected_amount

    def run(self):
        try:
            result = verify_usdt_deposit(self.api_key, self.api_secret, self.tx_id, self.expected_amount)
            if result:
                self.result.emit(result)
            else:
                self.error.emit("No result from Binance")
        except Exception as e:
            self.error.emit(str(e))


class SubscriptionPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Subscription & Payments")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        # Current subscription
        self.sub_frame = QGroupBox("Current Subscription")
        sub_layout = QVBoxLayout(self.sub_frame)
        self.sub_status = QLabel("Loading...")
        self.sub_status.setStyleSheet("font-size: 14px; background: transparent;")
        self.sub_details = QLabel("")
        self.sub_details.setStyleSheet("color: #888; font-size: 12px; background: transparent;")
        sub_layout.addWidget(self.sub_status)
        sub_layout.addWidget(self.sub_details)
        layout.addWidget(self.sub_frame)

        # Available plans
        plans_group = QGroupBox("Available Plans")
        plans_layout = QVBoxLayout(plans_group)
        self.plans_container = QVBoxLayout()
        plans_layout.addLayout(self.plans_container)
        refresh_btn = QPushButton("Refresh Plans")
        refresh_btn.clicked.connect(self.load_plans)
        plans_layout.addWidget(refresh_btn)
        layout.addWidget(plans_group)

        # Payment
        pay_group = QGroupBox("Payment")
        pay_layout = QGridLayout(pay_group)

        self.plan_combo = QComboBox()
        self.plan_combo.setPlaceholderText("Select a plan...")
        pay_layout.addWidget(QLabel("Plan:"), 0, 0)
        pay_layout.addWidget(self.plan_combo, 0, 1)

        self.method_combo = QComboBox()
        self.method_combo.setPlaceholderText("Payment method...")
        pay_layout.addWidget(QLabel("Method:"), 1, 0)
        pay_layout.addWidget(self.method_combo, 1, 1)

        self.tx_input = QLineEdit()
        self.tx_input.setPlaceholderText("Transaction ID / Hash")
        pay_layout.addWidget(QLabel("Transaction:"), 2, 0)
        pay_layout.addWidget(self.tx_input, 2, 1)

        btn_row = QHBoxLayout()
        submit_btn = QPushButton("Submit Payment")
        submit_btn.setObjectName("primaryBtn")
        submit_btn.clicked.connect(self.submit_payment)
        btn_row.addWidget(submit_btn)

        verify_btn = QPushButton("Verify USDT (Auto)")
        verify_btn.setObjectName("successBtn")
        verify_btn.clicked.connect(self.verify_usdt)
        btn_row.addWidget(verify_btn)
        pay_layout.addLayout(btn_row, 3, 0, 1, 2)
        layout.addWidget(pay_group)

        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(100)
        layout.addWidget(self.log_area)
        layout.addStretch()

        self.load_plans()
        self.load_subscription()
        self.load_payment_methods()

    def load_plans(self):
        # Clear existing plan widgets
        while self.plans_container.count():
            child = self.plans_container.takeAt(0)
            if child.widget():
                child.widget().deleteLater()

        try:
            plans = db.get_active_plans()
            self.plan_combo.clear()
            for p in plans:
                name = f"{p.get('name', '')} - ${p.get('price', 0)} ({p.get('duration_days', 30)} days, {p.get('daily_limit', 100)}/day)"
                self.plan_combo.addItem(name, p)
                # Plan card
                card = QFrame()
                card.setObjectName("card")
                cl = QVBoxLayout(card)
                cl.setContentsMargins(12, 12, 12, 12)
                cl.addWidget(QLabel(f"{p.get('name', '')}"))
                price_label = QLabel(f"${p.get('price', 0)}")
                price_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #e94560; background: transparent;")
                cl.addWidget(price_label)
                cl.addWidget(QLabel(f"{p.get('duration_days', 30)} days | {p.get('daily_limit', 100)}/day"))
                self.plans_container.addWidget(card)
        except Exception as e:
            self.log(f"Error loading plans: {e}")

    def load_subscription(self):
        try:
            sub = db.get_active_subscription(CURRENT_USER_ID)
            if sub:
                self.sub_status.setText(f"Active: {sub.get('plan_name', 'N/A')}")
                self.sub_status.setStyleSheet("font-size: 14px; color: #27ae60; background: transparent;")
                used = sub.get("daily_used", 0)
                limit = sub.get("daily_limit", 0)
                end = sub.get("end_date", "N/A")
                self.sub_details.setText(f"Usage: {used}/{limit} | Expires: {end}")
            else:
                self.sub_status.setText("No Active Subscription")
                self.sub_status.setStyleSheet("font-size: 14px; color: #c0392b; background: transparent;")
                self.sub_details.setText("Subscribe to access features")
        except Exception:
            self.sub_status.setText("Error loading subscription")

    def load_payment_methods(self):
        try:
            methods = db.get_active_payment_settings()
            self.method_combo.clear()
            for m in methods:
                display = m.get("display_name") or m.get("method", "")
                self.method_combo.addItem(display, m)
        except Exception as e:
            self.log(f"Error loading payment methods: {e}")

    def submit_payment(self):
        plan = self.plan_combo.currentData()
        method = self.method_combo.currentData()
        tx_id = self.tx_input.text().strip()
        if not plan:
            QMessageBox.warning(self, "Error", "Select a plan")
            return
        try:
            req_id = db.create_payment_request(
                user_id=CURRENT_USER_ID,
                user_name="Desktop User",
                user_username="desktop_user",
                plan_id=plan.get("id"),
                plan_name=plan.get("name", ""),
                method=method.get("method", "manual") if method else "manual",
                amount=plan.get("price", 0),
                transaction_id=tx_id,
            )
            self.log(f"Payment request #{req_id} submitted (pending admin approval)")
            QMessageBox.information(self, "Submitted", "Payment request submitted. Waiting for admin approval.")
        except Exception as e:
            self.log(f"Error submitting payment: {e}")
            QMessageBox.warning(self, "Error", f"Failed: {e}")

    def verify_usdt(self):
        method = self.method_combo.currentData()
        tx_id = self.tx_input.text().strip()
        if not method or not tx_id:
            QMessageBox.warning(self, "Error", "Select payment method and enter transaction ID")
            return
        api_key = method.get("binance_api_key", "")
        api_secret = method.get("binance_api_secret", "")
        if not api_key or not api_secret:
            self.log("Binance API keys not configured for this payment method")
            return
        plan = self.plan_combo.currentData()
        amount = plan.get("price", 0) if plan else None
        self.log("Verifying USDT deposit...")
        self.verify_worker = BinanceVerifyWorker(api_key, api_secret, tx_id, amount)
        self.verify_worker.result.connect(self.on_verify_result)
        self.verify_worker.error.connect(self.on_verify_error)
        self.verify_worker.start()

    def on_verify_result(self, result):
        if result.get("found") and result.get("confirmed") and result.get("match"):
            self.log("Payment verified! Auto-approving...")
            plan = self.plan_combo.currentData()
            if plan:
                try:
                    db.process_payment_request_auto(
                        user_id=CURRENT_USER_ID,
                        user_name="Desktop User",
                        user_username="desktop_user",
                        plan_id=plan.get("id"),
                        plan_name=plan.get("name", ""),
                        method="usdt_binance",
                        amount=result.get("amount", 0),
                        transaction_id=result.get("tx_id", ""),
                    )
                    db.create_subscription(
                        user_id=CURRENT_USER_ID,
                        plan_id=plan.get("id"),
                        plan_name=plan.get("name", ""),
                        duration_days=plan.get("duration_days", 30),
                        daily_limit=plan.get("daily_limit", 100),
                    )
                    self.log("Subscription activated!")
                    QMessageBox.information(self, "Success", "Payment verified and subscription activated!")
                    self.load_subscription()
                except Exception as e:
                    self.log(f"Error activating subscription: {e}")
        else:
            self.log(f"Verification result: {result}")
            QMessageBox.warning(self, "Verification", f"Result: {result}")

    def on_verify_error(self, err):
        self.log(f"Verification error: {err}")

    def log(self, msg):
        self.log_area.append(f"[{self._timestamp()}] {msg}")

    def _timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
