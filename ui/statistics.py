from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame, QProgressBar,
    QSizePolicy, QScrollArea, QGridLayout
)


class StatCard(QFrame):
    def __init__(self, title, value, subtitle="", color="#6C63FF"):
        super().__init__()
        self.setStyleSheet(f"""
            QFrame {{
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 20px;
                border-left: 4px solid {color};
            }}
        """)
        layout = QVBoxLayout(self)
        layout.setSpacing(4)

        t = QLabel(title)
        t.setStyleSheet("color: #888888; font-size: 12px;")

        v = QLabel(str(value))
        v.setStyleSheet(f"color: #ffffff; font-size: 28px; font-weight: bold;")

        self.value_label = v

        layout.addWidget(t)
        layout.addWidget(v)
        if subtitle:
            s = QLabel(subtitle)
            s.setStyleSheet("color: #666; font-size: 11px;")
            layout.addWidget(s)

    def set_value(self, value):
        self.value_label.setText(str(value))


class StatisticsPage(QWidget):
    def __init__(self, analytics_manager):
        super().__init__()
        self.analytics_mgr = analytics_manager
        self.setup_ui()

    def setup_ui(self):
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(20)

        title = QLabel("Focus Statistics")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        cards_layout = QGridLayout()
        cards_layout.setSpacing(16)

        self.total_time_card = StatCard("Total Focus Time", "0h 0m", "All time")
        self.today_card = StatCard("Today", "0m", "Today's progress", "#4CAF50")
        self.streak_card = StatCard("Current Streak", "0 days", "Keep going!", "#FFC107")
        self.sessions_card = StatCard("Total Sessions", "0", "Completed sessions", "#E040FB")
        self.best_streak_card = StatCard("Best Streak", "0 days", "Personal record", "#FF6B6B")
        self.week_card = StatCard("This Week", "0h 0m", "7-day total", "#00BCD4")

        cards_layout.addWidget(self.total_time_card, 0, 0)
        cards_layout.addWidget(self.today_card, 0, 1)
        cards_layout.addWidget(self.streak_card, 0, 2)
        cards_layout.addWidget(self.sessions_card, 1, 0)
        cards_layout.addWidget(self.best_streak_card, 1, 1)
        cards_layout.addWidget(self.week_card, 1, 2)

        layout.addLayout(cards_layout)

        weekly_card = QFrame()
        weekly_card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        weekly_layout = QVBoxLayout(weekly_card)
        weekly_title = QLabel("Weekly Breakdown")
        weekly_title.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold;")
        weekly_layout.addWidget(weekly_title)

        self.weekly_bars = QVBoxLayout()
        self.weekly_bars.setSpacing(8)
        weekly_layout.addLayout(self.weekly_bars)
        layout.addWidget(weekly_card)

        mode_card = QFrame()
        mode_card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 20px;
            }
        """)
        mode_layout = QVBoxLayout(mode_card)
        mode_title = QLabel("Mode Breakdown")
        mode_title.setStyleSheet("color: #ffffff; font-size: 16px; font-weight: bold;")
        mode_layout.addWidget(mode_title)

        self.mode_container = QVBoxLayout()
        self.mode_container.setSpacing(8)
        mode_layout.addLayout(self.mode_container)
        layout.addWidget(mode_card)

        scroll.setWidget(container)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(scroll)

    def refresh(self):
        self.total_time_card.set_value(
            self.analytics_mgr.format_duration(self.analytics_mgr.get_total_focus_time())
        )
        self.today_card.set_value(
            self.analytics_mgr.format_duration(self.analytics_mgr.get_today_focus_time())
        )
        self.streak_card.set_value(f"{self.analytics_mgr.get_current_streak()} days")
        self.sessions_card.set_value(str(self.analytics_mgr.get_total_sessions()))
        self.best_streak_card.set_value(f"{self.analytics_mgr.get_longest_streak()} days")
        self.week_card.set_value(
            self.analytics_mgr.format_duration(self.analytics_mgr.get_weekly_focus_time())
        )

        while self.weekly_bars.count():
            item = self.weekly_bars.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        weekly_data = self.analytics_mgr.get_weekly_data()
        max_minutes = max((d['minutes'] for d in weekly_data), default=1)

        for day in weekly_data:
            bar_layout = QVBoxLayout()
            bar_layout.setSpacing(2)
            pct = day['minutes'] / max_minutes if max_minutes > 0 else 0

            day_label = QLabel(f"{day['date']}  {day['minutes']}m")
            day_label.setStyleSheet("color: #aaa; font-size: 12px;")

            bar = QProgressBar()
            bar.setRange(0, 100)
            bar.setValue(int(pct * 100))
            bar.setTextVisible(False)
            bar.setFixedHeight(12)
            bar.setStyleSheet(f"""
                QProgressBar {{
                    background-color: #2d2d2d;
                    border: none;
                    border-radius: 6px;
                }}
                QProgressBar::chunk {{
                    background-color: #6C63FF;
                    border-radius: 6px;
                }}
            """)

            bar_layout.addWidget(day_label)
            bar_layout.addWidget(bar)
            self.weekly_bars.addLayout(bar_layout)

        while self.mode_container.count():
            item = self.mode_container.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        modes = self.analytics_mgr.get_mode_breakdown()
        if modes:
            total = sum(m['total'] for m in modes)
            for mode in modes:
                pct = (mode['total'] / total * 100) if total > 0 else 0
                mode_label = QLabel(
                    f"{mode['mode']}: {self.analytics_mgr.format_duration(mode['total'])} "
                    f"({pct:.0f}%) — {mode['sessions']} sessions"
                )
                mode_label.setStyleSheet("color: #aaa; font-size: 13px; padding: 4px 0;")
                self.mode_container.addWidget(mode_label)
        else:
            no_data = QLabel("No focus sessions yet. Start your first timer!")
            no_data.setStyleSheet("color: #666; font-size: 13px; padding: 8px;")
            self.mode_container.addWidget(no_data)
