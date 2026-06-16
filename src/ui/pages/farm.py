import time
import math
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel,
    QComboBox, QLineEdit, QPushButton,
    QSpinBox, QGroupBox, QTextEdit, QMessageBox,
    QGridLayout, QProgressBar, QTableWidget,
    QTableWidgetItem, QHeaderView
)
from PyQt6.QtCore import QThread, pyqtSignal, Qt
from src.database import queries as db
from src.services.appsflyer import send_s2s_event
from src.services.adjust import send_s2s_event as adj_send
from src.services.singular import send_s2s_event as sing_send
from src.config import CURRENT_USER_ID
from src.middlewares import check_access


class FarmRunner(QThread):
    progress = pyqtSignal(int, int, str)
    log_msg = pyqtSignal(str)
    finished_ok = pyqtSignal(int)

    def __init__(self, task_id, game_data, platform, mode,
                 start_level, end_level, total_days,
                 device_ids, service_type):
        super().__init__()
        self.task_id = task_id
        self.game_data = game_data
        self.platform = platform
        self.mode = mode
        self.start_level = start_level
        self.end_level = end_level
        self.total_days = total_days
        self.device_ids = device_ids
        self.service_type = service_type
        self._running = True

    def stop(self):
        self._running = False

    def run(self):
        total_levels = self.end_level - self.start_level
        levels_per_day = max(1, total_levels // self.total_days)

        for day in range(1, self.total_days + 1):
            if not self._running:
                break

            start = self.start_level + (day - 1) * levels_per_day
            end = min(start + levels_per_day, self.end_level)

            for level in range(start, end + 1):
                if not self._running:
                    break

                self.progress.emit(day, level, f"Day {day}/{self.total_days} - Level {level}")
                self.log_msg.emit(f"Sending level {level} (day {day})")

                try:
                    if self.service_type == "appsflyer":
                        send_s2s_event(
                            dev_key=self.game_data.get("dev_key", ""),
                            app_id=self.game_data.get("package", ""),
                            event_name="af_level_achieved",
                            bundle_id=self.game_data.get("package", ""),
                            af_uid=self.device_ids.get("af_uid", ""),
                            gaid=self.device_ids.get("gaid", ""),
                            aifa=self.device_ids.get("aifa", ""),
                            level_value=level,
                        )
                    elif self.service_type == "adjust":
                        adj_send(
                            app_token=self.game_data.get("app_token", ""),
                            event_token=self.game_data.get("event_token", ""),
                            gps_adid=self.device_ids.get("gps_adid", ""),
                            level_value=level,
                        )
                    elif self.service_type == "singular":
                        sing_send(
                            app_key=self.game_data.get("app_key", ""),
                            package=self.game_data.get("package", ""),
                            event_name="af_level_achieved",
                            idfa=self.device_ids.get("idfa", ""),
                            idfv=self.device_ids.get("idfv", ""),
                            singular_uid=self.device_ids.get("singular_uid", ""),
                            level_value=level,
                        )
                except Exception as e:
                    self.log_msg.emit(f"Error at level {level}: {e}")

                db.update_farm_task_level(self.task_id, level, day)

                if self.mode == "slow":
                    time.sleep(60)
                elif self.mode == "medium":
                    time.sleep(30)
                else:
                    time.sleep(10)

        if self._running:
            db.complete_farm_task(self.task_id)
            self.finished_ok.emit(self.task_id)
        else:
            db.stop_farm_task(self.task_id, CURRENT_USER_ID)


class FarmPage(QWidget):
    def __init__(self):
        super().__init__()
        self.workers = {}
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(16)

        title = QLabel("Farm Automation")
        title.setObjectName("title")
        title.setStyleSheet("font-size: 24px; font-weight: bold; color: #e94560; background: transparent;")
        layout.addWidget(title)

        # Create farm
        create_group = QGroupBox("Create Farm Task")
        create_layout = QGridLayout(create_group)

        self.service_combo = QComboBox()
        self.service_combo.addItems(["AppsFlyer", "Adjust", "Singular"])
        create_layout.addWidget(QLabel("Service:"), 0, 0)
        create_layout.addWidget(self.service_combo, 0, 1)

        self.task_name_input = QLineEdit()
        self.task_name_input.setPlaceholderText("Task name...")
        create_layout.addWidget(QLabel("Task Name:"), 1, 0)
        create_layout.addWidget(self.task_name_input, 1, 1)

        self.start_level_spin = QSpinBox()
        self.start_level_spin.setRange(1, 9999)
        self.start_level_spin.setValue(1)
        create_layout.addWidget(QLabel("Start Level:"), 2, 0)
        create_layout.addWidget(self.start_level_spin, 2, 1)

        self.end_level_spin = QSpinBox()
        self.end_level_spin.setRange(1, 9999)
        self.end_level_spin.setValue(100)
        create_layout.addWidget(QLabel("End Level:"), 3, 0)
        create_layout.addWidget(self.end_level_spin, 3, 1)

        self.days_spin = QSpinBox()
        self.days_spin.setRange(1, 365)
        self.days_spin.setValue(30)
        create_layout.addWidget(QLabel("Total Days:"), 4, 0)
        create_layout.addWidget(self.days_spin, 4, 1)

        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Fast (10s)", "Medium (30s)", "Slow (60s)"])
        create_layout.addWidget(QLabel("Speed:"), 5, 0)
        create_layout.addWidget(self.mode_combo, 5, 1)

        create_btn = QPushButton("Start Farm")
        create_btn.setObjectName("successBtn")
        create_btn.clicked.connect(self.start_farm)
        create_layout.addWidget(create_btn, 6, 0, 1, 2)
        layout.addWidget(create_group)

        # Active tasks
        tasks_group = QGroupBox("Active Farm Tasks")
        tasks_layout = QVBoxLayout(tasks_group)
        self.tasks_table = QTableWidget()
        self.tasks_table.setColumnCount(6)
        self.tasks_table.setHorizontalHeaderLabels(["ID", "Name", "Game", "Level", "Progress", "Action"])
        self.tasks_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        tasks_layout.addWidget(self.tasks_table)
        layout.addWidget(tasks_group)

        # Log
        self.log_area = QTextEdit()
        self.log_area.setReadOnly(True)
        self.log_area.setMaximumHeight(120)
        layout.addWidget(self.log_area)
        layout.addStretch()

        self.refresh_tasks()

    def start_farm(self):
        ok, msg = check_access(CURRENT_USER_ID)
        if not ok:
            QMessageBox.warning(self, "Access Denied", msg)
            return

        task_name = self.task_name_input.text().strip() or "Farm Task"
        service = self.service_combo.currentText().lower()
        mode_map = {0: "fast", 1: "medium", 2: "slow"}
        mode = mode_map.get(self.mode_combo.currentIndex(), "fast")

        game_data = {}
        device_ids = {}
        platform = "android"

        task_id = db.create_farm_task(
            user_id=CURRENT_USER_ID,
            task_name=task_name,
            platform=platform,
            game_id=0,
            game_name=service.title(),
            start_level=self.start_level_spin.value(),
            end_level=self.end_level_spin.value(),
            total_days=self.days_spin.value(),
            mode=mode,
            **device_ids,
        )

        if not task_id:
            QMessageBox.warning(self, "Error", "Failed to create farm task")
            return

        runner = FarmRunner(
            task_id=task_id,
            game_data=game_data,
            platform=platform,
            mode=mode,
            start_level=self.start_level_spin.value(),
            end_level=self.end_level_spin.value(),
            total_days=self.days_spin.value(),
            device_ids=device_ids,
            service_type=service,
        )
        runner.progress.connect(self.on_progress)
        runner.log_msg.connect(self.on_log)
        runner.finished_ok.connect(self.on_finished)
        self.workers[task_id] = runner
        runner.start()
        self.log(f"Farm task #{task_id} started")
        self.refresh_tasks()

    def stop_task(self, task_id):
        if task_id in self.workers:
            self.workers[task_id].stop()
            self.workers[task_id].wait(5000)
            del self.workers[task_id]
        db.stop_farm_task(task_id, CURRENT_USER_ID)
        self.refresh_tasks()
        self.log(f"Farm task #{task_id} stopped")

    def refresh_tasks(self):
        try:
            tasks = db.get_active_farm_tasks(CURRENT_USER_ID)
            self.tasks_table.setRowCount(len(tasks))
            for i, t in enumerate(tasks):
                self.tasks_table.setItem(i, 0, QTableWidgetItem(str(t.get("id", ""))))
                self.tasks_table.setItem(i, 1, QTableWidgetItem(t.get("task_name", "")))
                self.tasks_table.setItem(i, 2, QTableWidgetItem(t.get("game_name", "")))
                self.tasks_table.setItem(i, 3, QTableWidgetItem(str(t.get("current_level", ""))))
                prog = f"{t.get('current_day', 0)}/{t.get('total_days', 0)}"
                self.tasks_table.setItem(i, 4, QTableWidgetItem(prog))
                stop_btn = QPushButton("Stop")
                stop_btn.setObjectName("dangerBtn")
                tid = t.get("id")
                stop_btn.clicked.connect(lambda _, tid=tid: self.stop_task(tid))
                self.tasks_table.setCellWidget(i, 5, stop_btn)
        except Exception:
            pass

    def on_progress(self, day, level, msg):
        pass

    def on_log(self, msg):
        self.log(msg)

    def on_finished(self, task_id):
        self.log(f"Farm task #{task_id} completed")
        self.refresh_tasks()

    def log(self, msg):
        self.log_area.append(f"[{self._timestamp()}] {msg}")

    def _timestamp(self):
        from datetime import datetime
        return datetime.now().strftime("%H:%M:%S")
