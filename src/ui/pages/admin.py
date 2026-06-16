from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QLineEdit, QPushButton, QComboBox, QGroupBox,
    QTabWidget, QTableWidget, QTableWidgetItem,
    QHeaderView, QTextEdit, QMessageBox, QGridLayout,
    QCheckBox, QSpinBox, QDoubleSpinBox
)
from src.database import queries as db
from src.config import IS_ADMIN, CURRENT_USER_ID, ADMIN_IDS


class AdminPage(QWidget):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Admin Panel")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        if not IS_ADMIN:
            no_access = QLabel("Access Denied - Admin Only")
            no_access.setStyleSheet("color: #c0392b; font-size: 16px; background: transparent;")
            layout.addWidget(no_access)
            layout.addStretch()
            return

        self.tabs = QTabWidget()
        self.tabs.addTab(self._users_tab(), "Users")
        self.tabs.addTab(self._games_af_tab(), "Games AF")
        self.tabs.addTab(self._games_adj_tab(), "Games Adj")
        self.tabs.addTab(self._games_sing_tab(), "Games Sing")
        self.tabs.addTab(self._payments_tab(), "Payments")
        self.tabs.addTab(self._plans_tab(), "Plans")
        self.tabs.addTab(self._stats_tab(), "Statistics")
        layout.addWidget(self.tabs)

    # ---- Users Tab ----
    def _users_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        group = QGroupBox("Manage Users")
        grid = QGridLayout(group)
        self.user_id_input = QLineEdit()
        self.user_id_input.setPlaceholderText("User ID or @username")
        grid.addWidget(QLabel("User:"), 0, 0)
        grid.addWidget(self.user_id_input, 0, 1)

        allow_btn = QPushButton("Allow")
        allow_btn.setObjectName("successBtn")
        allow_btn.clicked.connect(self.allow_user)
        grid.addWidget(allow_btn, 1, 0)

        remove_btn = QPushButton("Remove Access")
        remove_btn.setObjectName("dangerBtn")
        remove_btn.clicked.connect(self.remove_user)
        grid.addWidget(remove_btn, 1, 1)

        ban_btn = QPushButton("Ban")
        ban_btn.setObjectName("dangerBtn")
        ban_btn.clicked.connect(self.ban_user)
        grid.addWidget(ban_btn, 2, 0)

        unban_btn = QPushButton("Unban")
        unban_btn.setObjectName("successBtn")
        unban_btn.clicked.connect(self.unban_user)
        grid.addWidget(unban_btn, 2, 1)
        layout.addWidget(group)

        self.users_table = QTableWidget()
        self.users_table.setColumnCount(5)
        self.users_table.setHorizontalHeaderLabels(["ID", "Username", "Name", "Last Use", "Status"])
        self.users_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.users_table)

        refresh_btn = QPushButton("Refresh Users")
        refresh_btn.clicked.connect(self.load_users)
        layout.addWidget(refresh_btn)

        self.load_users()
        return w

    def allow_user(self):
        ident = self.user_id_input.text().strip()
        if not ident:
            return
        try:
            user = db.get_user_by_identifier(ident)
            if user:
                uid = user["user_id"]
                db.add_allowed_user(uid, "", "", CURRENT_USER_ID)
                QMessageBox.information(self, "Done", f"User {uid} allowed")
                self.load_users()
            else:
                QMessageBox.warning(self, "Not Found", "User not found")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def remove_user(self):
        ident = self.user_id_input.text().strip()
        if not ident:
            return
        try:
            user = db.get_user_by_identifier(ident)
            if user:
                db.remove_allowed_user(user["user_id"])
                self.load_users()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def ban_user(self):
        ident = self.user_id_input.text().strip()
        if not ident:
            return
        try:
            user = db.get_user_by_identifier(ident)
            if user:
                db.ban_user(user["user_id"])
                self.load_users()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def unban_user(self):
        ident = self.user_id_input.text().strip()
        if not ident:
            return
        try:
            user = db.get_user_by_identifier(ident)
            if user:
                db.unban_user(user["user_id"])
                self.load_users()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_users(self):
        try:
            users = db.get_all_users()
            self.users_table.setRowCount(len(users))
            for i, u in enumerate(users):
                self.users_table.setItem(i, 0, QTableWidgetItem(str(u.get("user_id", ""))))
                self.users_table.setItem(i, 1, QTableWidgetItem(u.get("username", "")))
                self.users_table.setItem(i, 2, QTableWidgetItem(u.get("name", "")))
                self.users_table.setItem(i, 3, QTableWidgetItem(str(u.get("last_use", ""))))
                status = []
                if u.get("allowed"):
                    status.append("Allowed")
                if u.get("banned"):
                    status.append("Banned")
                self.users_table.setItem(i, 4, QTableWidgetItem(", ".join(status) or "None"))
        except Exception:
            pass

    # ---- Games AF Tab ----
    def _games_af_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        group = QGroupBox("Add AppsFlyer Game")
        grid = QGridLayout(group)
        self.af_name = QLineEdit()
        self.af_name.setPlaceholderText("Name")
        self.af_display = QLineEdit()
        self.af_display.setPlaceholderText("Display Name")
        self.af_package = QLineEdit()
        self.af_package.setPlaceholderText("Package ID")
        self.af_key = QLineEdit()
        self.af_key.setPlaceholderText("Dev Key")
        self.af_emoji = QLineEdit()
        self.af_emoji.setPlaceholderText("Emoji")
        grid.addWidget(QLabel("Name:"), 0, 0)
        grid.addWidget(self.af_name, 0, 1)
        grid.addWidget(QLabel("Display:"), 1, 0)
        grid.addWidget(self.af_display, 1, 1)
        grid.addWidget(QLabel("Package:"), 2, 0)
        grid.addWidget(self.af_package, 2, 1)
        grid.addWidget(QLabel("Dev Key:"), 3, 0)
        grid.addWidget(self.af_key, 3, 1)
        grid.addWidget(QLabel("Emoji:"), 4, 0)
        grid.addWidget(self.af_emoji, 4, 1)
        add_btn = QPushButton("Add Game")
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self.add_game_af)
        grid.addWidget(add_btn, 5, 0, 1, 2)
        layout.addWidget(group)

        self.af_games_table = QTableWidget()
        self.af_games_table.setColumnCount(4)
        self.af_games_table.setHorizontalHeaderLabels(["ID", "Name", "Package", "Action"])
        self.af_games_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.af_games_table)
        self.load_af_games()
        return w

    def add_game_af(self):
        try:
            db.add_game_af(
                self.af_name.text().strip(),
                self.af_display.text().strip(),
                self.af_package.text().strip(),
                self.af_key.text().strip(),
                self.af_emoji.text().strip(),
            )
            self.load_af_games()
            for w in [self.af_name, self.af_display, self.af_package, self.af_key, self.af_emoji]:
                w.clear()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_af_games(self):
        try:
            games = db.get_all_games_af()
            self.af_games_table.setRowCount(len(games))
            for i, g in enumerate(games):
                self.af_games_table.setItem(i, 0, QTableWidgetItem(str(g.get("id", ""))))
                self.af_games_table.setItem(i, 1, QTableWidgetItem(g.get("display_name", g.get("name", ""))))
                self.af_games_table.setItem(i, 2, QTableWidgetItem(g.get("package", "")))
                del_btn = QPushButton("Delete")
                del_btn.setObjectName("dangerBtn")
                gid = g.get("id")
                del_btn.clicked.connect(lambda _, gid=gid: self.delete_game_af(gid))
                self.af_games_table.setCellWidget(i, 3, del_btn)
        except Exception:
            pass

    def delete_game_af(self, gid):
        try:
            db.delete_game_af(gid)
            self.load_af_games()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ---- Games Adj Tab ----
    def _games_adj_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        group = QGroupBox("Add Adjust Game")
        grid = QGridLayout(group)
        self.adj_name = QLineEdit()
        self.adj_name.setPlaceholderText("Name")
        self.adj_display = QLineEdit()
        self.adj_display.setPlaceholderText("Display Name")
        self.adj_token = QLineEdit()
        self.adj_token.setPlaceholderText("App Token")
        self.adj_emoji = QLineEdit()
        self.adj_emoji.setPlaceholderText("Emoji")
        grid.addWidget(QLabel("Name:"), 0, 0)
        grid.addWidget(self.adj_name, 0, 1)
        grid.addWidget(QLabel("Display:"), 1, 0)
        grid.addWidget(self.adj_display, 1, 1)
        grid.addWidget(QLabel("App Token:"), 2, 0)
        grid.addWidget(self.adj_token, 2, 1)
        grid.addWidget(QLabel("Emoji:"), 3, 0)
        grid.addWidget(self.adj_emoji, 3, 1)
        add_btn = QPushButton("Add Game")
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self.add_game_adj)
        grid.addWidget(add_btn, 4, 0, 1, 2)
        layout.addWidget(group)

        self.adj_games_table = QTableWidget()
        self.adj_games_table.setColumnCount(4)
        self.adj_games_table.setHorizontalHeaderLabels(["ID", "Name", "Token", "Action"])
        self.adj_games_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.adj_games_table)
        self.load_adj_games()
        return w

    def add_game_adj(self):
        try:
            db.add_game_adj(
                self.adj_name.text().strip(),
                self.adj_display.text().strip(),
                self.adj_token.text().strip(),
                self.adj_emoji.text().strip(),
            )
            self.load_adj_games()
            for w in [self.adj_name, self.adj_display, self.adj_token, self.adj_emoji]:
                w.clear()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_adj_games(self):
        try:
            games = db.get_all_games_adj()
            self.adj_games_table.setRowCount(len(games))
            for i, g in enumerate(games):
                self.adj_games_table.setItem(i, 0, QTableWidgetItem(str(g.get("id", ""))))
                self.adj_games_table.setItem(i, 1, QTableWidgetItem(g.get("display_name", g.get("name", ""))))
                self.adj_games_table.setItem(i, 2, QTableWidgetItem(g.get("app_token", "")))
                del_btn = QPushButton("Delete")
                del_btn.setObjectName("dangerBtn")
                gid = g.get("id")
                del_btn.clicked.connect(lambda _, gid=gid: self.delete_game_adj(gid))
                self.adj_games_table.setCellWidget(i, 3, del_btn)
        except Exception:
            pass

    def delete_game_adj(self, gid):
        try:
            db.delete_game_adj(gid)
            self.load_adj_games()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ---- Games Singular Tab ----
    def _games_sing_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        group = QGroupBox("Add Singular Game")
        grid = QGridLayout(group)
        self.sing_name = QLineEdit()
        self.sing_name.setPlaceholderText("Name")
        self.sing_display = QLineEdit()
        self.sing_display.setPlaceholderText("Display Name")
        self.sing_package = QLineEdit()
        self.sing_package.setPlaceholderText("Package")
        self.sing_key = QLineEdit()
        self.sing_key.setPlaceholderText("App Key")
        self.sing_emoji = QLineEdit()
        self.sing_emoji.setPlaceholderText("Emoji")
        grid.addWidget(QLabel("Name:"), 0, 0)
        grid.addWidget(self.sing_name, 0, 1)
        grid.addWidget(QLabel("Display:"), 1, 0)
        grid.addWidget(self.sing_display, 1, 1)
        grid.addWidget(QLabel("Package:"), 2, 0)
        grid.addWidget(self.sing_package, 2, 1)
        grid.addWidget(QLabel("App Key:"), 3, 0)
        grid.addWidget(self.sing_key, 3, 1)
        grid.addWidget(QLabel("Emoji:"), 4, 0)
        grid.addWidget(self.sing_emoji, 4, 1)
        add_btn = QPushButton("Add Game")
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self.add_game_sing)
        grid.addWidget(add_btn, 5, 0, 1, 2)
        layout.addWidget(group)

        self.sing_games_table = QTableWidget()
        self.sing_games_table.setColumnCount(4)
        self.sing_games_table.setHorizontalHeaderLabels(["ID", "Name", "Package", "Action"])
        self.sing_games_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.sing_games_table)
        self.load_sing_games()
        return w

    def add_game_sing(self):
        try:
            db.add_game_singular(
                self.sing_name.text().strip(),
                self.sing_display.text().strip(),
                self.sing_package.text().strip(),
                self.sing_key.text().strip(),
                self.sing_emoji.text().strip(),
            )
            self.load_sing_games()
            for w in [self.sing_name, self.sing_display, self.sing_package, self.sing_key, self.sing_emoji]:
                w.clear()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_sing_games(self):
        try:
            games = db.get_all_games_singular()
            self.sing_games_table.setRowCount(len(games))
            for i, g in enumerate(games):
                self.sing_games_table.setItem(i, 0, QTableWidgetItem(str(g.get("id", ""))))
                self.sing_games_table.setItem(i, 1, QTableWidgetItem(g.get("display_name", g.get("name", ""))))
                self.sing_games_table.setItem(i, 2, QTableWidgetItem(g.get("package", "")))
                del_btn = QPushButton("Delete")
                del_btn.setObjectName("dangerBtn")
                gid = g.get("id")
                del_btn.clicked.connect(lambda _, gid=gid: self.delete_game_sing(gid))
                self.sing_games_table.setCellWidget(i, 3, del_btn)
        except Exception:
            pass

    def delete_game_sing(self, gid):
        try:
            db.delete_game_singular(gid)
            self.load_sing_games()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ---- Payments Tab ----
    def _payments_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)

        # Payment settings
        settings_group = QGroupBox("Payment Settings")
        sgrid = QGridLayout(settings_group)
        self.pay_method = QComboBox()
        self.pay_method.addItems(["usdt_binance", "usdt_manual", "bank_transfer", "other"])
        sgrid.addWidget(QLabel("Method:"), 0, 0)
        sgrid.addWidget(self.pay_method, 0, 1)

        self.pay_address = QLineEdit()
        self.pay_address.setPlaceholderText("Wallet address / Bank details")
        sgrid.addWidget(QLabel("Address:"), 1, 0)
        sgrid.addWidget(self.pay_address, 1, 1)

        self.pay_instructions = QLineEdit()
        self.pay_instructions.setPlaceholderText("Payment instructions")
        sgrid.addWidget(QLabel("Instructions:"), 2, 0)
        sgrid.addWidget(self.pay_instructions, 2, 1)

        self.pay_bkey = QLineEdit()
        self.pay_bkey.setPlaceholderText("Binance API Key")
        sgrid.addWidget(QLabel("Binance Key:"), 3, 0)
        sgrid.addWidget(self.pay_bkey, 3, 1)

        self.pay_bsecret = QLineEdit()
        self.pay_bsecret.setPlaceholderText("Binance API Secret")
        self.pay_bsecret.setEchoMode(QLineEdit.EchoMode.Password)
        sgrid.addWidget(QLabel("Binance Secret:"), 4, 0)
        sgrid.addWidget(self.pay_bsecret, 4, 1)

        self.pay_display = QLineEdit()
        self.pay_display.setPlaceholderText("Display name")
        sgrid.addWidget(QLabel("Display:"), 5, 0)
        sgrid.addWidget(self.pay_display, 5, 1)

        self.pay_active = QCheckBox("Active")
        self.pay_active.setChecked(True)
        sgrid.addWidget(self.pay_active, 6, 0, 1, 2)

        save_btn = QPushButton("Save Payment Settings")
        save_btn.setObjectName("primaryBtn")
        save_btn.clicked.connect(self.save_payment_settings)
        sgrid.addWidget(save_btn, 7, 0, 1, 2)
        layout.addWidget(settings_group)

        # Pending requests
        req_group = QGroupBox("Pending Payment Requests")
        req_layout = QVBoxLayout(req_group)
        self.requests_table = QTableWidget()
        self.requests_table.setColumnCount(6)
        self.requests_table.setHorizontalHeaderLabels(["ID", "User", "Plan", "Amount", "Method", "Action"])
        self.requests_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        req_layout.addWidget(self.requests_table)
        layout.addWidget(req_group)

        refresh_btn = QPushButton("Refresh")
        refresh_btn.clicked.connect(self.load_payment_requests)
        layout.addWidget(refresh_btn)

        self.load_payment_requests()
        return w

    def save_payment_settings(self):
        method = self.pay_method.currentText()
        try:
            db.set_payment_setting(
                method=method,
                address=self.pay_address.text().strip(),
                instructions=self.pay_instructions.text().strip(),
                binance_api_key=self.pay_bkey.text().strip(),
                binance_api_secret=self.pay_bsecret.text().strip(),
                display_name=self.pay_display.text().strip(),
                is_active=self.pay_active.isChecked(),
            )
            QMessageBox.information(self, "Done", "Payment settings saved")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_payment_requests(self):
        try:
            reqs = db.get_pending_requests()
            self.requests_table.setRowCount(len(reqs))
            for i, r in enumerate(reqs):
                self.requests_table.setItem(i, 0, QTableWidgetItem(str(r.get("id", ""))))
                self.requests_table.setItem(i, 1, QTableWidgetItem(r.get("user_name", "")))
                self.requests_table.setItem(i, 2, QTableWidgetItem(r.get("plan_name", "")))
                self.requests_table.setItem(i, 3, QTableWidgetItem(str(r.get("amount", ""))))
                self.requests_table.setItem(i, 4, QTableWidgetItem(r.get("method", "")))
                btn_row = QWidget()
                btn_layout = QHBoxLayout(btn_row)
                btn_layout.setContentsMargins(2, 2, 2, 2)
                approve_btn = QPushButton("Approve")
                approve_btn.setObjectName("successBtn")
                rid = r.get("id")
                uid = r.get("user_id")
                pid = r.get("plan_id")
                approve_btn.clicked.connect(lambda _, rid=rid, uid=uid, pid=pid: self.approve_request(rid, uid, pid))
                btn_layout.addWidget(approve_btn)
                reject_btn = QPushButton("Reject")
                reject_btn.setObjectName("dangerBtn")
                reject_btn.clicked.connect(lambda _, rid=rid: self.reject_request(rid))
                btn_layout.addWidget(reject_btn)
                self.requests_table.setCellWidget(i, 5, btn_row)
        except Exception:
            pass

    def approve_request(self, req_id, user_id, plan_id):
        try:
            db.process_payment_request(req_id, "approved", CURRENT_USER_ID)
            plan = db.get_plan_by_id(plan_id) if plan_id else None
            if plan:
                db.create_subscription(
                    user_id=user_id,
                    plan_id=plan["id"],
                    plan_name=plan["name"],
                    duration_days=plan["duration_days"],
                    daily_limit=plan["daily_limit"],
                )
            self.load_payment_requests()
            QMessageBox.information(self, "Done", "Request approved and subscription activated")
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def reject_request(self, req_id):
        try:
            db.process_payment_request(req_id, "rejected", CURRENT_USER_ID)
            self.load_payment_requests()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ---- Plans Tab ----
    def _plans_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        group = QGroupBox("Add Subscription Plan")
        grid = QGridLayout(group)
        self.plan_name = QLineEdit()
        self.plan_name.setPlaceholderText("Plan name")
        self.plan_days = QSpinBox()
        self.plan_days.setRange(1, 365)
        self.plan_days.setValue(30)
        self.plan_price = QDoubleSpinBox()
        self.plan_price.setRange(0, 99999)
        self.plan_price.setValue(10)
        self.plan_limit = QSpinBox()
        self.plan_limit.setRange(1, 99999)
        self.plan_limit.setValue(100)
        grid.addWidget(QLabel("Name:"), 0, 0)
        grid.addWidget(self.plan_name, 0, 1)
        grid.addWidget(QLabel("Days:"), 1, 0)
        grid.addWidget(self.plan_days, 1, 1)
        grid.addWidget(QLabel("Price:"), 2, 0)
        grid.addWidget(self.plan_price, 2, 1)
        grid.addWidget(QLabel("Daily Limit:"), 3, 0)
        grid.addWidget(self.plan_limit, 3, 1)
        add_btn = QPushButton("Add Plan")
        add_btn.setObjectName("successBtn")
        add_btn.clicked.connect(self.add_plan)
        grid.addWidget(add_btn, 4, 0, 1, 2)
        layout.addWidget(group)

        self.plans_table = QTableWidget()
        self.plans_table.setColumnCount(6)
        self.plans_table.setHorizontalHeaderLabels(["ID", "Name", "Days", "Price", "Limit", "Action"])
        self.plans_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.plans_table)

        refresh_btn = QPushButton("Refresh Plans")
        refresh_btn.clicked.connect(self.load_plans)
        layout.addWidget(refresh_btn)
        self.load_plans()
        return w

    def add_plan(self):
        try:
            db.add_plan(
                self.plan_name.text().strip(),
                self.plan_days.value(),
                self.plan_price.value(),
                self.plan_limit.value(),
            )
            self.plan_name.clear()
            self.load_plans()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def load_plans(self):
        try:
            plans = db.get_all_plans()
            self.plans_table.setRowCount(len(plans))
            for i, p in enumerate(plans):
                self.plans_table.setItem(i, 0, QTableWidgetItem(str(p.get("id", ""))))
                self.plans_table.setItem(i, 1, QTableWidgetItem(p.get("name", "")))
                self.plans_table.setItem(i, 2, QTableWidgetItem(str(p.get("duration_days", ""))))
                self.plans_table.setItem(i, 3, QTableWidgetItem(str(p.get("price", ""))))
                self.plans_table.setItem(i, 4, QTableWidgetItem(str(p.get("daily_limit", ""))))
                btn_row = QWidget()
                btn_layout = QHBoxLayout(btn_row)
                btn_layout.setContentsMargins(2, 2, 2, 2)
                toggle_btn = QPushButton("Toggle" if p.get("is_active") else "Enable")
                pid = p.get("id")
                active = p.get("is_active")
                toggle_btn.clicked.connect(lambda _, pid=pid, active=active: self.toggle_plan(pid, not active))
                btn_layout.addWidget(toggle_btn)
                del_btn = QPushButton("Delete")
                del_btn.setObjectName("dangerBtn")
                del_btn.clicked.connect(lambda _, pid=pid: self.delete_plan(pid))
                btn_layout.addWidget(del_btn)
                self.plans_table.setCellWidget(i, 5, btn_row)
        except Exception:
            pass

    def toggle_plan(self, pid, active):
        try:
            db.toggle_plan(pid, active)
            self.load_plans()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    def delete_plan(self, pid):
        try:
            db.delete_plan(pid)
            self.load_plans()
        except Exception as e:
            QMessageBox.warning(self, "Error", str(e))

    # ---- Stats Tab ----
    def _stats_tab(self):
        w = QWidget()
        layout = QVBoxLayout(w)
        self.stats_labels = {}
        stat_names = [
            ("total_users", "Total Users"),
            ("allowed", "Allowed"),
            ("banned", "Banned"),
            ("requests", "Total Requests"),
            ("farms", "Active Farms"),
            ("active_subs", "Active Subscriptions"),
            ("pending_reqs", "Pending Payments"),
        ]
        for key, name in stat_names:
            row = QHBoxLayout()
            label = QLabel(name + ":")
            label.setStyleSheet("font-size: 14px; background: transparent;")
            val = QLabel("0")
            val.setStyleSheet("font-size: 18px; font-weight: bold; color: #e94560; background: transparent;")
            row.addWidget(label)
            row.addWidget(val)
            row.addStretch()
            layout.addLayout(row)
            self.stats_labels[key] = val
        refresh_btn = QPushButton("Refresh Statistics")
        refresh_btn.setObjectName("primaryBtn")
        refresh_btn.clicked.connect(self.load_stats)
        layout.addWidget(refresh_btn)
        layout.addStretch()
        self.load_stats()
        return w

    def load_stats(self):
        try:
            stats = db.get_stats()
            for key, label in self.stats_labels.items():
                label.setText(str(stats.get(key, 0)))
        except Exception:
            pass
