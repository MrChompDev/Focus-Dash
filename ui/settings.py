from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QComboBox, QSlider, QSpinBox, QTabWidget, QFrame, QGroupBox,
    QGridLayout, QMessageBox, QFileDialog, QCheckBox
)

from src.modules.timer import TimerMode
from src.modules.audio import SoundType


class SettingsPage(QWidget):
    def __init__(self, db, audio_manager, timer_manager, parent_window=None):
        super().__init__()
        self.db = db
        self.audio_mgr = audio_manager
        self.timer_mgr = timer_manager
        self.parent_window = parent_window
        self.setup_ui()
        self.load_settings()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Settings")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                background-color: #1e1e1e;
                border: none;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #2d2d2d;
                color: #888888;
                padding: 10px 24px;
                border-top-left-radius: 8px;
                border-top-right-radius: 8px;
                margin-right: 4px;
            }
            QTabBar::tab:selected {
                background-color: #1e1e1e;
                color: #ffffff;
            }
            QTabBar::tab:hover {
                background-color: #3d3d3d;
            }
        """)

        tabs.addTab(self._timer_tab(), "Timer")
        tabs.addTab(self._audio_tab(), "Audio")
        tabs.addTab(self._theme_tab(), "Theme")
        tabs.addTab(self._general_tab(), "General")
        layout.addWidget(tabs)

    def _group(self, title):
        g = QGroupBox(title)
        g.setStyleSheet("""
            QGroupBox {
                color: #cccccc;
                font-size: 14px;
                font-weight: bold;
                border: 1px solid #2d2d2d;
                border-radius: 8px;
                margin-top: 16px;
                padding: 16px;
                padding-top: 24px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 12px;
                padding: 0 6px;
            }
        """)
        return g

    def _timer_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        g1 = self._group("Pomodoro Timer")
        g1_layout = QGridLayout(g1)
        g1_layout.setSpacing(10)

        g1_layout.addWidget(QLabel("Work Duration (min):"), 0, 0)
        self.pomodoro_work_spin = QSpinBox()
        self.pomodoro_work_spin.setRange(1, 120)
        self.pomodoro_work_spin.setValue(25)
        self.pomodoro_work_spin.setStyleSheet(self._spin_style())
        g1_layout.addWidget(self.pomodoro_work_spin, 0, 1)

        g1_layout.addWidget(QLabel("Break Duration (min):"), 1, 0)
        self.pomodoro_break_spin = QSpinBox()
        self.pomodoro_break_spin.setRange(1, 60)
        self.pomodoro_break_spin.setValue(5)
        self.pomodoro_break_spin.setStyleSheet(self._spin_style())
        g1_layout.addWidget(self.pomodoro_break_spin, 1, 1)
        layout.addWidget(g1)

        g2 = self._group("Deep Work Timer")
        g2_layout = QGridLayout(g2)
        g2_layout.setSpacing(10)
        g2_layout.addWidget(QLabel("Duration (min):"), 0, 0)
        self.deep_work_spin = QSpinBox()
        self.deep_work_spin.setRange(10, 480)
        self.deep_work_spin.setValue(90)
        self.deep_work_spin.setStyleSheet(self._spin_style())
        g2_layout.addWidget(self.deep_work_spin, 0, 1)
        layout.addWidget(g2)

        save_btn = QPushButton("Save Timer Settings")
        save_btn.setStyleSheet(self._btn_style())
        save_btn.clicked.connect(self._save_timer_settings)
        layout.addWidget(save_btn)
        layout.addStretch()
        return tab

    def _audio_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        g = self._group("Ambient Audio")
        gl = QVBoxLayout(g)
        gl.setSpacing(12)

        gl.addWidget(QLabel("Default Sound:"))
        self.sound_combo = QComboBox()
        for s in SoundType:
            self.sound_combo.addItem(s.value)
        self.sound_combo.setStyleSheet(self._combo_style())
        gl.addWidget(self.sound_combo)

        vol_layout = QHBoxLayout()
        vol_layout.addWidget(QLabel("Volume:"))
        self.volume_slider = QSlider(Qt.Orientation.Horizontal)
        self.volume_slider.setRange(0, 100)
        self.volume_slider.setValue(50)
        self.volume_slider.setStyleSheet("""
            QSlider::groove:horizontal {
                height: 6px; background: #2d2d2d; border-radius: 3px;
            }
            QSlider::handle:horizontal {
                background: #6C63FF; width: 16px; height: 16px;
                margin: -5px 0; border-radius: 8px;
            }
            QSlider::sub-page:horizontal {
                background: #6C63FF; border-radius: 3px;
            }
        """)
        self.volume_label = QLabel("50%")
        self.volume_label.setStyleSheet("color: #aaa;")
        vol_layout.addWidget(self.volume_slider)
        vol_layout.addWidget(self.volume_label)
        gl.addLayout(vol_layout)

        self.volume_slider.valueChanged.connect(
            lambda v: self.volume_label.setText(f"{v}%")
        )

        layout.addWidget(g)
        save_btn = QPushButton("Save Audio Settings")
        save_btn.setStyleSheet(self._btn_style())
        save_btn.clicked.connect(self._save_audio_settings)
        layout.addWidget(save_btn)
        layout.addStretch()
        return tab

    def _theme_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        g = self._group("Appearance")
        gl = QVBoxLayout(g)
        gl.setSpacing(12)

        gl.addWidget(QLabel("Color Theme:"))
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Dark (Default)", "Light", "Midnight Blue", "Forest Green"])
        self.theme_combo.setStyleSheet(self._combo_style())
        gl.addWidget(self.theme_combo)

        gl.addWidget(QLabel("Font Size:"))
        self.font_size_spin = QSpinBox()
        self.font_size_spin.setRange(10, 24)
        self.font_size_spin.setValue(14)
        self.font_size_spin.setStyleSheet(self._spin_style())
        gl.addWidget(self.font_size_spin)

        layout.addWidget(g)
        save_btn = QPushButton("Save Theme Settings")
        save_btn.setStyleSheet(self._btn_style())
        save_btn.clicked.connect(self._save_theme_settings)
        layout.addWidget(save_btn)
        layout.addStretch()
        return tab

    def _general_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        g = self._group("General")
        gl = QVBoxLayout(g)
        gl.setSpacing(12)

        gl.addWidget(QLabel("Data storage location:"))
        self.data_path_label = QLabel("focus-dash/data/")
        self.data_path_label.setStyleSheet("color: #aaa; padding: 4px;")

        path_layout = QHBoxLayout()
        path_layout.addWidget(self.data_path_label)
        browse_btn = QPushButton("Browse...")
        browse_btn.setStyleSheet(self._btn_style())
        path_layout.addWidget(browse_btn)
        gl.addLayout(path_layout)

        self.auto_start_cb = QCheckBox("Auto-start timer on app launch")
        self.auto_start_cb.setStyleSheet("color: #ccc;")
        gl.addWidget(self.auto_start_cb)

        self.minimize_tray_cb = QCheckBox("Minimize to system tray")
        self.minimize_tray_cb.setStyleSheet("color: #ccc;")
        gl.addWidget(self.minimize_tray_cb)

        layout.addWidget(g)
        layout.addStretch()
        return tab

    def _spin_style(self):
        return """
            QSpinBox {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 6px; padding: 6px 12px; font-size: 14px;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #3d3d3d; border: none; width: 24px;
            }
        """

    def _combo_style(self):
        return """
            QComboBox {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 6px; padding: 8px 12px; font-size: 14px;
            }
            QComboBox::drop-down {
                background-color: #3d3d3d; border: none; width: 30px;
            }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d; color: #ffffff; border: none;
                selection-background-color: #6C63FF;
            }
        """

    def _btn_style(self):
        return """
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 8px; padding: 10px 24px; font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """

    def load_settings(self):
        settings = {}
        rows = self.db.fetch_all("SELECT key, value FROM settings")
        for row in rows:
            settings[row['key']] = row['value']

        if 'pomodoro_work' in settings:
            self.pomodoro_work_spin.setValue(int(settings['pomodoro_work']))
        if 'pomodoro_break' in settings:
            self.pomodoro_break_spin.setValue(int(settings['pomodoro_break']))
        if 'deep_work_duration' in settings:
            self.deep_work_spin.setValue(int(settings['deep_work_duration']))
        if 'theme' in settings:
            idx = self.theme_combo.findText(settings['theme'])
            if idx >= 0:
                self.theme_combo.setCurrentIndex(idx)
        if 'font_size' in settings:
            self.font_size_spin.setValue(int(settings['font_size']))
        if 'audio_volume' in settings:
            val = int(float(settings['audio_volume']) * 100)
            self.volume_slider.setValue(val)
            self.volume_label.setText(f"{val}%")

    def _save_timer_settings(self):
        work = self.pomodoro_work_spin.value()
        break_ = self.pomodoro_break_spin.value()
        deep = self.deep_work_spin.value()
        self.timer_mgr.set_pomodoro_work(work)
        self.timer_mgr.set_pomodoro_break(break_)
        self.timer_mgr.set_deep_work_duration(deep)
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('pomodoro_work', ?)", (str(work),))
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('pomodoro_break', ?)", (str(break_),))
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('deep_work_duration', ?)", (str(deep),))
        QMessageBox.information(self, "Saved", "Timer settings saved.")

    def _save_audio_settings(self):
        vol = self.volume_slider.value() / 100.0
        self.audio_mgr.set_volume(vol)
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('audio_volume', ?)", (str(vol),))
        QMessageBox.information(self, "Saved", "Audio settings saved.")

    def _save_theme_settings(self):
        theme = self.theme_combo.currentText()
        font_size = self.font_size_spin.value()
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('theme', ?)", (theme,))
        self.db.execute("INSERT OR REPLACE INTO settings (key, value) VALUES ('font_size', ?)", (str(font_size),))
        if self.parent_window:
            self.parent_window.apply_theme(theme)
            self.parent_window.apply_font_size(font_size)
        QMessageBox.information(self, "Saved", "Theme applied instantly.")
