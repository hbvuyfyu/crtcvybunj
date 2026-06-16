DARK_STYLE = """
QWidget {
    background-color: #1a1a2e;
    color: #e0e0e0;
    font-family: 'Segoe UI', Arial, sans-serif;
    font-size: 13px;
}

QMainWindow {
    background-color: #1a1a2e;
}

QPushButton {
    background-color: #0f3460;
    color: #e0e0e0;
    border: 1px solid #16213e;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    min-height: 20px;
}

QPushButton:hover {
    background-color: #1a5276;
    border-color: #2980b9;
}

QPushButton:pressed {
    background-color: #0a2647;
}

QPushButton:disabled {
    background-color: #2c2c3e;
    color: #666;
    border-color: #333;
}

QPushButton#primaryBtn {
    background-color: #e94560;
    color: white;
    font-weight: bold;
    border: none;
}

QPushButton#primaryBtn:hover {
    background-color: #c0392b;
}

QPushButton#dangerBtn {
    background-color: #c0392b;
    color: white;
    border: none;
}

QPushButton#dangerBtn:hover {
    background-color: #962d22;
}

QPushButton#successBtn {
    background-color: #27ae60;
    color: white;
    border: none;
}

QPushButton#successBtn:hover {
    background-color: #1e8449;
}

QLabel {
    color: #e0e0e0;
    background: transparent;
    border: none;
}

QLabel#title {
    font-size: 18px;
    font-weight: bold;
    color: #e94560;
}

QLabel#subtitle {
    font-size: 14px;
    color: #a0a0b0;
}

QLabel#cardValue {
    font-size: 28px;
    font-weight: bold;
    color: #e94560;
}

QLabel#cardLabel {
    font-size: 11px;
    color: #888;
    text-transform: uppercase;
}

QLineEdit, QTextEdit, QSpinBox, QDoubleSpinBox, QComboBox {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #2c3e6b;
    border-radius: 6px;
    padding: 8px 12px;
    selection-background-color: #e94560;
}

QLineEdit:focus, QTextEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus {
    border-color: #e94560;
}

QComboBox::drop-down {
    border: none;
    background: #0f3460;
    border-radius: 4px;
    width: 30px;
}

QComboBox::down-arrow {
    image: none;
    border-left: 5px solid transparent;
    border-right: 5px solid transparent;
    border-top: 6px solid #e0e0e0;
    margin-right: 10px;
}

QComboBox QAbstractItemView {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #2c3e6b;
    selection-background-color: #e94560;
    selection-color: white;
}

QTableWidget, QTableView {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #2c3e6b;
    gridline-color: #2c3e6b;
    border-radius: 6px;
    alternate-background-color: #1a2744;
}

QTableWidget::item, QTableView::item {
    padding: 6px;
    border-bottom: 1px solid #2c3e6b;
}

QTableWidget::item:selected, QTableView::item:selected {
    background-color: #e94560;
    color: white;
}

QHeaderView::section {
    background-color: #0f3460;
    color: #e0e0e0;
    padding: 8px;
    border: 1px solid #2c3e6b;
    font-weight: bold;
}

QTabWidget::pane {
    background-color: #16213e;
    border: 1px solid #2c3e6b;
    border-radius: 6px;
}

QTabBar::tab {
    background-color: #0f3460;
    color: #a0a0b0;
    padding: 10px 20px;
    border-top-left-radius: 6px;
    border-top-right-radius: 6px;
    margin-right: 2px;
}

QTabBar::tab:selected {
    background-color: #16213e;
    color: #e94560;
    font-weight: bold;
}

QTabBar::tab:hover {
    background-color: #1a5276;
    color: white;
}

QScrollBar:vertical {
    background: #1a1a2e;
    width: 10px;
    border-radius: 5px;
}

QScrollBar::handle:vertical {
    background: #0f3460;
    min-height: 30px;
    border-radius: 5px;
}

QScrollBar::handle:vertical:hover {
    background: #1a5276;
}

QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
    height: 0;
}

QScrollBar:horizontal {
    background: #1a1a2e;
    height: 10px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal {
    background: #0f3460;
    min-width: 30px;
    border-radius: 5px;
}

QScrollBar::handle:horizontal:hover {
    background: #1a5276;
}

QProgressBar {
    background-color: #16213e;
    border: 1px solid #2c3e6b;
    border-radius: 6px;
    text-align: center;
    color: white;
    height: 20px;
}

QProgressBar::chunk {
    background-color: #e94560;
    border-radius: 5px;
}

QGroupBox {
    border: 1px solid #2c3e6b;
    border-radius: 8px;
    margin-top: 12px;
    padding-top: 16px;
    font-weight: bold;
    color: #e94560;
}

QGroupBox::title {
    subcontrol-origin: margin;
    left: 12px;
    padding: 0 6px;
}

QCheckBox {
    color: #e0e0e0;
    spacing: 8px;
}

QCheckBox::indicator {
    width: 18px;
    height: 18px;
    border-radius: 4px;
    border: 2px solid #2c3e6b;
    background: #16213e;
}

QCheckBox::indicator:checked {
    background: #e94560;
    border-color: #e94560;
}

QRadioButton {
    color: #e0e0e0;
    spacing: 8px;
}

QRadioButton::indicator {
    width: 16px;
    height: 16px;
    border-radius: 8px;
    border: 2px solid #2c3e6b;
    background: #16213e;
}

QRadioButton::indicator:checked {
    background: #e94560;
    border-color: #e94560;
}

QFrame#card {
    background-color: #16213e;
    border: 1px solid #2c3e6b;
    border-radius: 12px;
    padding: 16px;
}

QFrame#sidebar {
    background-color: #0f3460;
    border-right: 1px solid #2c3e6b;
}

QPushButton#navBtn {
    background: transparent;
    border: none;
    text-align: left;
    padding: 12px 20px;
    font-size: 14px;
    color: #a0a0b0;
    border-radius: 0;
}

QPushButton#navBtn:hover {
    background-color: rgba(233, 69, 96, 0.15);
    color: #e94560;
}

QPushButton#navBtn:checked {
    background-color: rgba(233, 69, 96, 0.2);
    color: #e94560;
    border-left: 3px solid #e94560;
}

QTextEdit {
    background-color: #16213e;
    color: #e0e0e0;
    border: 1px solid #2c3e6b;
    border-radius: 6px;
    padding: 8px;
}

QSplitter::handle {
    background-color: #2c3e6b;
}

QToolButton {
    background: transparent;
    border: none;
    color: #e0e0e0;
    padding: 4px;
}

QToolButton:hover {
    color: #e94560;
}
"""
