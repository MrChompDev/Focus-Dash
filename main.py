import sys

from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QFont, QAction, QKeySequence, QPalette, QColor
from PySide6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QPushButton, QStackedWidget, QFrame, QSizePolicy,
    QComboBox, QMessageBox
)

from src.database.db_manager import DatabaseManager
from src.modules.timer import TimerManager, TimerMode
from src.modules.audio import AudioManager, SoundType
from src.modules.tasks import TaskManager
from src.modules.notes import NoteManager
from src.modules.whiteboard import WhiteboardManager
from src.modules.analytics import AnalyticsManager
from src.modules.lock import LockManager
from src.ui.dashboard import DashboardPage
from src.ui.calculator import CalculatorPage
from src.ui.settings import SettingsPage
from src.ui.statistics import StatisticsPage
from src.ui.tasks import TasksPage
from src.ui.notes import NotesPage
from src.ui.whiteboard import WhiteboardPage
from src.ui.lock import LockPage


DARK_STYLE = """
QMainWindow, QWidget {
    background-color: #0a0a0f;
    color: #e0e0e0;
}
QScrollBar:vertical {
    background-color: #0a0a0f; width: 6px; border: none;
}
QScrollBar::handle:vertical {
    background-color: #1e1e2e; border-radius: 3px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background-color: #6C63FF; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #1a1a2e; color: #e0e0e0; border: 1px solid #2a2a4e;
    border-radius: 4px; padding: 4px 8px; font-size: 12px;
}
"""

LIGHT_STYLE = """
QMainWindow, QWidget {
    background-color: #f5f5f5;
    color: #1a1a1a;
}
QScrollBar:vertical {
    background-color: #e0e0e0; width: 6px; border: none;
}
QScrollBar::handle:vertical {
    background-color: #bbbbbb; border-radius: 3px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background-color: #6C63FF; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #ffffff; color: #1a1a1a; border: 1px solid #dddddd;
    border-radius: 4px; padding: 4px 8px;
}
"""

MIDNIGHT_STYLE = """
QMainWindow, QWidget {
    background-color: #0d1117;
    color: #c9d1d9;
}
QScrollBar:vertical {
    background-color: #0d1117; width: 6px; border: none;
}
QScrollBar::handle:vertical {
    background-color: #21262d; border-radius: 3px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background-color: #58a6ff; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #161b22; color: #c9d1d9; border: 1px solid #30363d;
    border-radius: 4px; padding: 4px 8px;
}
"""

FOREST_STYLE = """
QMainWindow, QWidget {
    background-color: #0a120a;
    color: #c8e6c9;
}
QScrollBar:vertical {
    background-color: #0a120a; width: 6px; border: none;
}
QScrollBar::handle:vertical {
    background-color: #1a2a1a; border-radius: 3px; min-height: 30px;
}
QScrollBar::handle:vertical:hover { background-color: #4CAF50; }
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical { height: 0px; }
QToolTip {
    background-color: #1a2a1a; color: #c8e6c9; border: 1px solid #2a4a2a;
    border-radius: 4px; padding: 4px 8px;
}
"""

THEMES = {
    "Dark (Default)": DARK_STYLE,
    "Light": LIGHT_STYLE,
    "Midnight Blue": MIDNIGHT_STYLE,
    "Forest Green": FOREST_STYLE,
}


SIDEBAR_SECTIONS = [
    ("FOCUS", [
        ("Dashboard", 0),
        ("Timer", 1),
        ("Tasks", 2),
    ]),
    ("CREATE", [
        ("Notes", 3),
        ("Whiteboard", 4),
        ("Calculator", 5),
    ]),
    ("INSIGHTS", [
        ("Statistics", 6),
        ("Focus Lock", 7),
        ("Settings", 8),
    ]),
]


class SidebarButton(QPushButton):
    def __init__(self, text, page_index):
        super().__init__(f"    {text}")
        self.page_index = page_index
        self.setFixedHeight(40)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setCheckable(True)
        self.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #808098;
                border: none;
                border-left: 2px solid transparent;
                text-align: left;
                padding-left: 20px;
                font-size: 13px;
            }
            QPushButton:hover {
                background-color: rgba(108, 99, 255, 0.08);
                color: #c0c0d0;
            }
            QPushButton:checked {
                background-color: rgba(108, 99, 255, 0.12);
                color: #ffffff;
                border-left: 2px solid #6C63FF;
                font-weight: 600;
            }
        """)


class TimerPage(QWidget):
    def __init__(self, timer_manager):
        super().__init__()
        self.timer_mgr = timer_manager
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        from src.ui.dashboard import CircularTimer

        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        title = QLabel("Timer")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)

        mode_layout = QHBoxLayout()
        mode_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        mode_layout.setSpacing(10)

        self.pomo_btn = QPushButton("Pomodoro")
        self.deep_btn = QPushButton("Deep Work")
        self.stop_btn = QPushButton("Stopwatch")

        for btn in (self.pomo_btn, self.deep_btn, self.stop_btn):
            btn.setFixedHeight(36)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setCheckable(True)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #1e1e1e; color: #888; border: none;
                    border-radius: 8px; padding: 6px 18px; font-size: 13px;
                }
                QPushButton:hover { background-color: #2a2a2a; color: #ccc; }
                QPushButton:checked {
                    background-color: #6C63FF; color: #ffffff; font-weight: bold;
                }
            """)

        self.pomo_btn.setChecked(True)
        mode_layout.addWidget(self.pomo_btn)
        mode_layout.addWidget(self.deep_btn)
        mode_layout.addWidget(self.stop_btn)
        layout.addLayout(mode_layout)

        self.timer_widget = CircularTimer()
        self.timer_widget.set_mode("Pomodoro")
        layout.addWidget(self.timer_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        control_layout = QHBoxLayout()
        control_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        control_layout.setSpacing(12)

        self.start_btn = QPushButton("Start")
        self.pause_btn = QPushButton("Pause")
        self.reset_btn = QPushButton("Stop")

        for btn in (self.start_btn, self.pause_btn, self.reset_btn):
            btn.setFixedHeight(42)
            btn.setFixedWidth(120)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2a2a2a; color: #fff; border: none;
                    border-radius: 10px; padding: 8px 24px; font-size: 14px;
                }
                QPushButton:hover { background-color: #3a3a3a; }
            """)

        self.start_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 10px; padding: 8px 24px; font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """)

        control_layout.addWidget(self.start_btn)
        control_layout.addWidget(self.pause_btn)
        control_layout.addWidget(self.reset_btn)
        layout.addLayout(control_layout)

        self.status_label = QLabel("Ready to focus")
        self.status_label.setStyleSheet("color: #666; font-size: 13px;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.status_label)

        layout.addStretch()

    def connect_signals(self):
        self.pomo_btn.clicked.connect(lambda: self._set_mode(TimerMode.POMODORO))
        self.deep_btn.clicked.connect(lambda: self._set_mode(TimerMode.DEEP_WORK))
        self.stop_btn.clicked.connect(lambda: self._set_mode(TimerMode.STOPWATCH))
        self.start_btn.clicked.connect(self._handle_start)
        self.pause_btn.clicked.connect(self._toggle_pause)
        self.reset_btn.clicked.connect(self.timer_mgr.stop)
        self.timer_mgr.time_updated.connect(self._on_time_update)
        self.timer_mgr.state_changed.connect(self._on_state_change)
        self.timer_mgr.mode_changed.connect(self._on_mode_change)
        self.timer_mgr.timer_completed.connect(self._on_completed)

    def _set_mode(self, mode):
        self.timer_mgr.set_mode(mode)
        self.pomo_btn.setChecked(mode == TimerMode.POMODORO)
        self.deep_btn.setChecked(mode == TimerMode.DEEP_WORK)
        self.stop_btn.setChecked(mode == TimerMode.STOPWATCH)
        self.status_label.setText(f"Mode: {mode.value}")

    def _handle_start(self):
        self.timer_mgr.start()
        if hasattr(self, 'parent_window') and self.parent_window and self.parent_window.lock_mgr.lock_on_timer:
            self.parent_window.lock_mgr.start_lock()

    def _toggle_pause(self):
        if self.timer_mgr.state == "running":
            self.timer_mgr.pause()
        elif self.timer_mgr.state == "paused":
            self.timer_mgr.resume()

    def _on_time_update(self, seconds):
        self.timer_widget.set_time(self.timer_mgr.get_time_string())
        self.timer_widget.set_progress(self.timer_mgr.progress)

    def _on_state_change(self, state):
        if state == "running":
            self.start_btn.setText("Running...")
            self.pause_btn.setText("Pause")
            self.status_label.setText("Focus mode active")
            self.status_label.setStyleSheet("color: #4CAF50; font-size: 13px; font-weight: 600;")
        elif state == "paused":
            self.pause_btn.setText("Resume")
            self.status_label.setText("Paused")
            self.status_label.setStyleSheet("color: #FFC107; font-size: 13px;")
        elif state == "stopped":
            self.start_btn.setText("Start")
            self.pause_btn.setText("Pause")
            self.timer_widget.set_time(self.timer_mgr.get_time_string())
            self.status_label.setText("Ready to focus")
            self.status_label.setStyleSheet("color: #666; font-size: 13px;")

    def _on_mode_change(self, mode_name):
        self.timer_widget.set_mode(mode_name)

    def _on_completed(self):
        self.status_label.setText("Session complete!")
        self.status_label.setStyleSheet("color: #6C63FF; font-size: 14px; font-weight: 600;")

    def refresh(self):
        self.timer_widget.set_time(self.timer_mgr.get_time_string())
        self.timer_widget.set_progress(self.timer_mgr.progress)


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Focus Dash")
        self.setMinimumSize(1100, 750)
        self.resize(1280, 860)

        self.db = DatabaseManager()
        self.timer_mgr = TimerManager()
        self.audio_mgr = AudioManager()
        self.task_mgr = TaskManager(self.db)
        self.note_mgr = NoteManager(self.db)
        self.whiteboard_mgr = WhiteboardManager()
        self.analytics_mgr = AnalyticsManager(self.db)
        self.lock_mgr = LockManager(self.db)

        self.setup_ui()
        self.connect_signals()
        self.setup_shortcuts()
        self._load_saved_theme()

        self.refresh_timer = QTimer(self)
        self.refresh_timer.timeout.connect(self._auto_refresh)
        self.refresh_timer.start(5000)

    def setup_ui(self):
        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = QFrame()
        sidebar.setFixedWidth(200)
        sidebar.setObjectName("sidebar")
        sidebar_layout = QVBoxLayout(sidebar)
        sidebar_layout.setContentsMargins(0, 0, 0, 0)
        sidebar_layout.setSpacing(0)

        logo_area = QWidget()
        logo_area.setFixedHeight(60)
        logo_area.setStyleSheet("border-bottom: 1px solid #1a1a2e;")
        logo_layout = QHBoxLayout(logo_area)
        logo_layout.setContentsMargins(16, 0, 16, 0)
        logo_text = QLabel("Focus Dash")
        logo_text.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: 700; letter-spacing: 1px;")
        logo_layout.addWidget(logo_text)
        sidebar_layout.addWidget(logo_area)

        self.nav_buttons = []
        for section_name, items in SIDEBAR_SECTIONS:
            section_label = QLabel(f"  {section_name}")
            section_label.setFixedHeight(28)
            section_label.setStyleSheet("""
                color: #505068; font-size: 10px; font-weight: 700;
                letter-spacing: 2px; padding-left: 20px; padding-top: 4px;
                background-color: transparent;
            """)
            sidebar_layout.addWidget(section_label)

            for label, idx in items:
                btn = SidebarButton(label, idx)
                self.nav_buttons.append(btn)
                sidebar_layout.addWidget(btn)

        sidebar_layout.addStretch()

        bottom_section = QFrame()
        bottom_section.setStyleSheet("border-top: 1px solid #1a1a2e;")
        bottom_layout = QVBoxLayout(bottom_section)
        bottom_layout.setContentsMargins(8, 8, 8, 10)
        bottom_layout.setSpacing(6)

        self.lock_badge = QPushButton("Lock Inactive")
        self.lock_badge.setFixedHeight(32)
        self.lock_badge.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lock_badge.setStyleSheet("""
            QPushButton {
                background-color: #1a1a35; color: #888; border: 1px solid #2a2a4e;
                border-radius: 6px; font-size: 11px;
            }
            QPushButton:hover { background-color: #2a2a4e; }
        """)
        self.lock_badge.clicked.connect(self._toggle_lock_from_sidebar)
        bottom_layout.addWidget(self.lock_badge)

        audio_widget = QFrame()
        audio_widget.setStyleSheet("background: transparent;")
        audio_row = QHBoxLayout(audio_widget)
        audio_row.setContentsMargins(0, 0, 0, 0)
        audio_row.setSpacing(4)

        self.sound_combo = QComboBox()
        for s in SoundType:
            self.sound_combo.addItem(s.value)
        self.sound_combo.setStyleSheet("""
            QComboBox {
                background-color: #1a1a35; color: #aaa; border: 1px solid #2a2a4e;
                border-radius: 4px; padding: 4px 6px; font-size: 10px;
            }
            QComboBox::drop-down { border: none; width: 18px; }
            QComboBox QAbstractItemView {
                background-color: #1a1a35; color: #fff; border: none;
                selection-background-color: #6C63FF;
            }
        """)
        audio_row.addWidget(self.sound_combo, 1)

        self.play_btn = QPushButton("Play")
        self.play_btn.setFixedSize(28, 28)
        self.play_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.play_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """)
        audio_row.addWidget(self.play_btn)

        self.vol_down_btn = QPushButton("-")
        self.vol_down_btn.setFixedSize(24, 28)
        self.vol_down_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.vol_down_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a35; color: #aaa; border: 1px solid #2a2a4e;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { background-color: #2a2a4e; }
        """)
        audio_row.addWidget(self.vol_down_btn)

        self.vol_up_btn = QPushButton("+")
        self.vol_up_btn.setFixedSize(24, 28)
        self.vol_up_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.vol_up_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a1a35; color: #aaa; border: 1px solid #2a2a4e;
                border-radius: 4px; font-size: 12px;
            }
            QPushButton:hover { background-color: #2a2a4e; }
        """)
        audio_row.addWidget(self.vol_up_btn)

        bottom_layout.addWidget(audio_widget)
        sidebar_layout.addWidget(bottom_section)

        main_layout.addWidget(sidebar)

        self.stacked_widget = QStackedWidget()

        self.dashboard_page = DashboardPage(self.timer_mgr, self.task_mgr, self.analytics_mgr)
        self.timer_page = TimerPage(self.timer_mgr)
        self.tasks_page = TasksPage(self.task_mgr)
        self.notes_page = NotesPage(self.note_mgr)
        self.whiteboard_page = WhiteboardPage(self.whiteboard_mgr)
        self.calculator_page = CalculatorPage()
        self.statistics_page = StatisticsPage(self.analytics_mgr)
        self.lock_page = LockPage(self.lock_mgr, self.timer_mgr)
        self.settings_page = SettingsPage(self.db, self.audio_mgr, self.timer_mgr, parent_window=self)

        self.dashboard_page.parent_window = self
        self.timer_page.parent_window = self
        self.lock_page.parent_window = self
        self.settings_page.parent_window = self

        self.stacked_widget.addWidget(self.dashboard_page)
        self.stacked_widget.addWidget(self.timer_page)
        self.stacked_widget.addWidget(self.tasks_page)
        self.stacked_widget.addWidget(self.notes_page)
        self.stacked_widget.addWidget(self.whiteboard_page)
        self.stacked_widget.addWidget(self.calculator_page)
        self.stacked_widget.addWidget(self.statistics_page)
        self.stacked_widget.addWidget(self.lock_page)
        self.stacked_widget.addWidget(self.settings_page)

        main_layout.addWidget(self.stacked_widget, 1)

        if self.nav_buttons:
            self.nav_buttons[0].setChecked(True)

    def connect_signals(self):
        for btn in self.nav_buttons:
            btn.clicked.connect(lambda checked, b=btn: self._on_nav_click(b))
        self.play_btn.clicked.connect(self._toggle_audio)
        self.vol_down_btn.clicked.connect(lambda: self._adjust_volume(-0.1))
        self.vol_up_btn.clicked.connect(lambda: self._adjust_volume(0.1))
        self.lock_mgr.lock_state_changed.connect(self._on_lock_state_changed)

    def _on_nav_click(self, btn):
        for b in self.nav_buttons:
            b.setChecked(b == btn)
        self.stacked_widget.setCurrentIndex(btn.page_index)
        current = self.stacked_widget.currentWidget()
        if hasattr(current, 'refresh'):
            current.refresh()

    def _toggle_lock_from_sidebar(self):
        if self.lock_mgr.is_locked:
            self.lock_mgr.stop_lock()
        else:
            self.lock_mgr.start_lock()
        self._navigate_to(7)

    def _on_lock_state_changed(self, locked):
        if locked:
            self.lock_badge.setText("Lock Active")
            self.lock_badge.setStyleSheet("""
                QPushButton {
                    background-color: #1a2a1a; color: #4CAF50; border: 1px solid #4CAF50;
                    border-radius: 6px; font-size: 11px; font-weight: 600;
                }
                QPushButton:hover { background-color: #2a3a2a; }
            """)
        else:
            self.lock_badge.setText("Lock Inactive")
            self.lock_badge.setStyleSheet("""
                QPushButton {
                    background-color: #1a1a35; color: #808098; border: 1px solid #2a2a4e;
                    border-radius: 6px; font-size: 11px;
                }
                QPushButton:hover { background-color: #2a2a4e; color: #c0c0d0; }
            """)

    def _toggle_audio(self):
        if self.audio_mgr.is_playing:
            self.audio_mgr.stop()
            self.play_btn.setText("Play")
        else:
            sound_name = self.sound_combo.currentText()
            for s in SoundType:
                if s.value == sound_name:
                    self.audio_mgr.play(s)
                    self.play_btn.setText("Stop")
                    break

    def _adjust_volume(self, delta):
        vol = self.audio_mgr.volume + delta
        self.audio_mgr.set_volume(max(0.0, min(1.0, vol)))

    def _navigate_to(self, index):
        for btn in self.nav_buttons:
            btn.setChecked(btn.page_index == index)
        self.stacked_widget.setCurrentIndex(index)
        current = self.stacked_widget.currentWidget()
        if hasattr(current, 'refresh'):
            current.refresh()

    def setup_shortcuts(self):
        for i, btn in enumerate(self.nav_buttons):
            key = QAction(f"Nav {i+1}", self)
            key.setShortcut(QKeySequence(f"Ctrl+{i+1}"))
            key.triggered.connect(lambda checked, idx=btn.page_index: self._navigate_to(idx))
            self.addAction(key)

        lock_action = QAction("Toggle Lock", self)
        lock_action.setShortcut(QKeySequence("Ctrl+L"))
        lock_action.triggered.connect(self._toggle_lock_from_sidebar)
        self.addAction(lock_action)

    def _auto_refresh(self):
        current = self.stacked_widget.currentWidget()
        if hasattr(current, 'refresh'):
            current.refresh()
        self._on_lock_state_changed(self.lock_mgr.is_locked)

    def _load_saved_theme(self):
        theme = "Dark (Default)"
        font_size = 10
        row = self.db.fetch_one("SELECT value FROM settings WHERE key = 'theme'")
        if row:
            theme = row['value']
        row = self.db.fetch_one("SELECT value FROM settings WHERE key = 'font_size'")
        if row:
            font_size = int(row['value'])
        self.apply_theme(theme)
        self.apply_font_size(font_size)

    def apply_theme(self, theme_name):
        qss = THEMES.get(theme_name, DARK_STYLE)
        self.setStyleSheet(qss)

    def apply_font_size(self, size):
        app = QApplication.instance()
        if app:
            font = QFont("Segoe UI", int(size))
            app.setFont(font)

    def closeEvent(self, event):
        self.audio_mgr.cleanup()
        self.lock_mgr.cleanup()
        self.db.close()
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    app.setApplicationName("Focus Dash")
    app.setStyle("Fusion")

    font = QFont("Segoe UI", 10)
    app.setFont(font)

    window = MainWindow()
    window.show()

    sys.exit(app.exec())
