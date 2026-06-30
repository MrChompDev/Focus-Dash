from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QPainter, QColor, QPen, QBrush, QConicalGradient
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QFrame, QSizePolicy, QScrollArea
)


class CircularTimer(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self._value = 0.0
        self._time_text = "00:00"
        self._mode = "Pomodoro"
        self.setMinimumSize(200, 200)

    def set_progress(self, value):
        self._value = value
        self.update()

    def set_time(self, text):
        self._time_text = text
        self.update()

    def set_mode(self, mode):
        self._mode = mode
        self.update()

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = self.rect()
        size = min(rect.width(), rect.height()) - 20
        x = (rect.width() - size) / 2
        y = (rect.height() - size) / 2

        pen = QPen(QColor("#2d2d2d"), 8)
        painter.setPen(pen)
        painter.drawArc(int(x), int(y), size, size, 0, 360 * 16)

        if self._value > 0:
            gradient = QConicalGradient(int(x + size / 2), int(y + size / 2), -90)
            gradient.setColorAt(0.0, QColor("#6C63FF"))
            gradient.setColorAt(1.0, QColor("#E040FB"))
            progress_pen = QPen(QBrush(gradient), 8)
            progress_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
            painter.setPen(progress_pen)
            span = int(360 * 16 * self._value)
            painter.drawArc(int(x), int(y), size, size, 90 * 16, -span)

        painter.setPen(Qt.GlobalColor.white)
        font = QFont("Segoe UI", 36, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, self._time_text)

        painter.setPen(QColor("#888888"))
        font_small = QFont("Segoe UI", 11)
        painter.setFont(font_small)
        painter.drawText(rect.adjusted(0, int(size * 0.35), 0, 0),
                         Qt.AlignmentFlag.AlignCenter, self._mode)


class DashboardPage(QWidget):
    def __init__(self, timer_manager, task_manager, analytics_manager):
        super().__init__()
        self.timer_mgr = timer_manager
        self.task_mgr = task_manager
        self.analytics_mgr = analytics_manager
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(24)

        left = QVBoxLayout()
        left.setSpacing(16)

        timer_card = self._make_card()
        timer_layout = QVBoxLayout(timer_card)
        timer_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        timer_layout.setSpacing(12)

        title = QLabel("Focus Timer")
        title.setStyleSheet("color: #ffffff; font-size: 18px; font-weight: bold;")
        timer_layout.addWidget(title, alignment=Qt.AlignmentFlag.AlignCenter)

        self.timer_widget = CircularTimer()
        timer_layout.addWidget(self.timer_widget, alignment=Qt.AlignmentFlag.AlignCenter)

        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        self.start_btn = QPushButton("Start")
        self.pause_btn = QPushButton("Pause")
        self.reset_btn = QPushButton("Stop")

        for btn in (self.start_btn, self.pause_btn, self.reset_btn):
            btn.setFixedHeight(38)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet("""
                QPushButton {
                    background-color: #2d2d2d;
                    color: #ffffff;
                    border: none;
                    border-radius: 8px;
                    padding: 8px 20px;
                    font-size: 13px;
                }
                QPushButton:hover { background-color: #3d3d3d; }
                QPushButton#primary {
                    background-color: #6C63FF;
                }
                QPushButton#primary:hover { background-color: #7B73FF; }
            """)

        self.start_btn.setObjectName("primary")
        btn_layout.addWidget(self.start_btn)
        btn_layout.addWidget(self.pause_btn)
        btn_layout.addWidget(self.reset_btn)
        timer_layout.addLayout(btn_layout)

        left.addWidget(timer_card)

        stats_card = self._make_card()
        stats_layout = QVBoxLayout(stats_card)
        stats_layout.setSpacing(8)
        stats_title = QLabel("Quick Stats")
        stats_title.setStyleSheet("color: #ffffff; font-size: 18px; font-weight: bold;")
        stats_layout.addWidget(stats_title)

        self.today_label = QLabel("Today: 0m")
        self.week_label = QLabel("This Week: 0m")
        self.streak_label = QLabel("Streak: 0 days")
        self.sessions_label = QLabel("Sessions: 0")
        for lbl in (self.today_label, self.week_label, self.streak_label, self.sessions_label):
            lbl.setStyleSheet("color: #cccccc; font-size: 14px; padding: 6px 0;")
            stats_layout.addWidget(lbl)

        left.addWidget(stats_card)
        left.addStretch()

        right = QVBoxLayout()
        right.setSpacing(16)

        tasks_card = self._make_card()
        tasks_layout = QVBoxLayout(tasks_card)
        tasks_layout.setSpacing(8)
        tasks_title = QLabel("Pending Tasks")
        tasks_title.setStyleSheet("color: #ffffff; font-size: 18px; font-weight: bold;")
        tasks_layout.addWidget(tasks_title)

        self.tasks_container = QVBoxLayout()
        self.tasks_container.setSpacing(4)
        tasks_layout.addLayout(self.tasks_container)
        tasks_layout.addStretch()
        right.addWidget(tasks_card)

        layout.addLayout(left, 2)
        layout.addLayout(right, 3)
        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def _make_card(self):
        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        card.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Preferred)
        return card

    def connect_signals(self):
        self.start_btn.clicked.connect(self._handle_start)
        self.pause_btn.clicked.connect(self._toggle_pause)
        self.reset_btn.clicked.connect(self.timer_mgr.stop)
        self.timer_mgr.time_updated.connect(self._on_time_update)
        self.timer_mgr.state_changed.connect(self._on_state_change)
        self.timer_mgr.mode_changed.connect(self.timer_widget.set_mode)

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
        elif state == "paused":
            self.pause_btn.setText("Resume")
        elif state == "stopped":
            self.start_btn.setText("Start")
            self.pause_btn.setText("Pause")
            self.timer_widget.set_time(self.timer_mgr.get_time_string())

    def refresh(self):
        self.today_label.setText(
            f"Today: {self.analytics_mgr.format_duration(self.analytics_mgr.get_today_focus_time())}"
        )
        self.week_label.setText(
            f"This Week: {self.analytics_mgr.format_duration(self.analytics_mgr.get_weekly_focus_time())}"
        )
        self.streak_label.setText(f"Streak: {self.analytics_mgr.get_current_streak()} days")
        self.sessions_label.setText(f"Sessions: {self.analytics_mgr.get_total_sessions()}")

        while self.tasks_container.count():
            item = self.tasks_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        tasks = self.task_mgr.get_pending_tasks()[:5]
        if not tasks:
            lbl = QLabel("No pending tasks. Great job!")
            lbl.setStyleSheet("color: #666; padding: 8px;")
            self.tasks_container.addWidget(lbl)
        else:
            for task in tasks:
                lbl = QLabel(task['title'])
                lbl.setStyleSheet("color: #aaa; padding: 6px 8px;")
                lbl.setWordWrap(True)
                self.tasks_container.addWidget(lbl)
