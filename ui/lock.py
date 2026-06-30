from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QListWidget, QListWidgetItem, QLineEdit, QFrame, QTabWidget,
    QScrollArea, QCheckBox, QComboBox, QMessageBox, QSizePolicy
)


class AppItem(QFrame):
    def __init__(self, app_data, on_remove, on_toggle):
        super().__init__()
        self.app_id = app_data['id']
        self._on_remove = on_remove
        self._on_toggle = on_toggle
        self.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 8px;
                padding: 4px;
            }
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 8, 8)
        layout.setSpacing(8)

        name = app_data['app_name']
        label = QLabel(name)
        label.setStyleSheet("color: #ffffff; font-size: 13px;")
        layout.addWidget(label, 1)

        if not app_data.get('is_allowed'):
            toggle_btn = QPushButton()
            if app_data.get('blocked'):
                toggle_btn.setText("Active")
                toggle_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #4CAF50; color: white; border: none;
                        border-radius: 4px; padding: 4px 10px; font-size: 11px;
                    }
                """)
            else:
                toggle_btn.setText("Inactive")
                toggle_btn.setStyleSheet("""
                    QPushButton {
                        background-color: #2d2d2d; color: #888; border: none;
                        border-radius: 4px; padding: 4px 10px; font-size: 11px;
                    }
                """)
            toggle_btn.setFixedHeight(26)
            toggle_btn.setCursor(Qt.CursorShape.PointingHandCursor)
            toggle_btn.clicked.connect(lambda: self._on_toggle(self.app_id))
            layout.addWidget(toggle_btn)

        remove_btn = QPushButton("✕")
        remove_btn.setFixedSize(26, 26)
        remove_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        remove_btn.setStyleSheet("""
            QPushButton {
                background: transparent; color: #666; border: none;
                border-radius: 13px; font-size: 13px;
            }
            QPushButton:hover { background-color: #F44336; color: white; }
        """)
        remove_btn.clicked.connect(lambda: self._on_remove(self.app_id))
        layout.addWidget(remove_btn)


class LockPage(QWidget):
    def __init__(self, lock_manager, timer_manager):
        super().__init__()
        self.lock_mgr = lock_manager
        self.timer_mgr = timer_manager
        self.setup_ui()
        self.connect_signals()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Focus Lock")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: 700;")
        layout.addWidget(title)

        status_card = QFrame()
        status_card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 24px;
            }
        """)
        status_layout = QHBoxLayout(status_card)
        status_layout.setSpacing(24)

        status_left = QVBoxLayout()
        status_left.setSpacing(8)
        self.status_label = QLabel("Unlocked")
        self.status_label.setStyleSheet("color: #808098; font-size: 18px; font-weight: 600;")
        status_left.addWidget(self.status_label, alignment=Qt.AlignmentFlag.AlignCenter)

        status_layout.addLayout(status_left)

        status_center = QVBoxLayout()
        status_center.setSpacing(10)

        self.lock_btn = QPushButton("Start Lock")
        self.lock_btn.setFixedHeight(44)
        self.lock_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.lock_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 10px; padding: 8px 32px; font-size: 15px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """)
        status_center.addWidget(self.lock_btn, alignment=Qt.AlignmentFlag.AlignCenter)

        mode_layout = QHBoxLayout()
        mode_layout.setSpacing(12)
        mode_layout.addWidget(QLabel("Mode:"))
        self.mode_combo = QComboBox()
        self.mode_combo.addItems(["Blocklist (block specific apps)", "Allowlist (only allow specific apps)"])
        self.mode_combo.setStyleSheet("""
            QComboBox {
                background-color: #2d2d2d; color: #fff; border: none;
                border-radius: 6px; padding: 6px 12px; font-size: 12px;
            }
            QComboBox::drop-down { border: none; width: 24px; }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d; color: #fff; border: none;
                selection-background-color: #6C63FF;
            }
        """)
        mode_layout.addWidget(self.mode_combo)

        self.auto_lock_cb = QCheckBox("Auto-lock with timer")
        self.auto_lock_cb.setStyleSheet("color: #ccc; font-size: 12px;")
        mode_layout.addWidget(self.auto_lock_cb)

        mode_layout.addStretch()
        status_center.addLayout(mode_layout)

        status_layout.addLayout(status_center, 1)

        layout.addWidget(status_card)

        tabs = QTabWidget()
        tabs.setStyleSheet("""
            QTabWidget::pane {
                background-color: #1e1e1e;
                border: none;
                border-radius: 8px;
            }
            QTabBar::tab {
                background-color: #2d2d2d; color: #888;
                padding: 8px 20px; border-top-left-radius: 8px;
                border-top-right-radius: 8px; margin-right: 4px;
            }
            QTabBar::tab:selected { background-color: #1e1e1e; color: #fff; }
            QTabBar::tab:hover { background-color: #3d3d3d; }
        """)

        tabs.addTab(self._blocked_tab(), "Blocked Apps")
        tabs.addTab(self._allowed_tab(), "Allowed Apps")
        tabs.addTab(self._running_tab(), "Running Processes")
        layout.addWidget(tabs, 1)

    def _blocked_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        input_layout = QHBoxLayout()
        self.block_input = QLineEdit()
        self.block_input.setPlaceholderText("App name (e.g. chrome, discord)...")
        self.block_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d; color: #fff; border: none;
                border-radius: 8px; padding: 10px 14px; font-size: 13px;
            }
        """)
        self.block_input.returnPressed.connect(self._add_blocked)
        input_layout.addWidget(self.block_input, 1)

        add_btn = QPushButton("Block")
        add_btn.setFixedHeight(40)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #F44336; color: white; border: none;
                border-radius: 8px; padding: 8px 20px; font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #E53935; }
        """)
        add_btn.clicked.connect(self._add_blocked)
        input_layout.addWidget(add_btn)

        layout.addLayout(input_layout)

        hint = QLabel("Tip: Block apps like chrome.exe, discord.exe, spotify.exe")
        hint.setStyleSheet("color: #505068; font-size: 11px;")
        layout.addWidget(hint)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.blocked_container = QWidget()
        self.blocked_list = QVBoxLayout(self.blocked_container)
        self.blocked_list.setSpacing(6)
        self.blocked_list.setContentsMargins(0, 0, 0, 0)
        self.blocked_list.addStretch()

        scroll.setWidget(self.blocked_container)
        layout.addWidget(scroll, 1)

        return tab

    def _allowed_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        input_layout = QHBoxLayout()
        self.allow_input = QLineEdit()
        self.allow_input.setPlaceholderText("App to allow (e.g. code, chrome)...")
        self.allow_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d; color: #fff; border: none;
                border-radius: 8px; padding: 10px 14px; font-size: 13px;
            }
        """)
        self.allow_input.returnPressed.connect(self._add_allowed)
        input_layout.addWidget(self.allow_input, 1)

        add_btn = QPushButton("Allow")
        add_btn.setFixedHeight(40)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50; color: white; border: none;
                border-radius: 8px; padding: 8px 20px; font-size: 13px;
                font-weight: 600;
            }
            QPushButton:hover { background-color: #43A047; }
        """)
        add_btn.clicked.connect(self._add_allowed)
        input_layout.addWidget(add_btn)

        layout.addLayout(input_layout)

        hint = QLabel("In Allowlist mode, ONLY these apps can run. Everything else is blocked.")
        hint.setStyleSheet("color: #FFC107; font-size: 11px; font-weight: 600;")
        hint.setWordWrap(True)
        layout.addWidget(hint)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.allowed_container = QWidget()
        self.allowed_list = QVBoxLayout(self.allowed_container)
        self.allowed_list.setSpacing(6)
        self.allowed_list.setContentsMargins(0, 0, 0, 0)
        self.allowed_list.addStretch()

        scroll.setWidget(self.allowed_container)
        layout.addWidget(scroll, 1)

        return tab

    def _running_tab(self):
        tab = QWidget()
        layout = QVBoxLayout(tab)
        layout.setContentsMargins(16, 16, 16, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()
        header.addWidget(QLabel("Click an app to add to blocklist:"))
        header.addStretch()

        refresh_btn = QPushButton("Refresh")
        refresh_btn.setFixedHeight(32)
        refresh_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d; color: #fff; border: none;
                border-radius: 6px; padding: 4px 14px; font-size: 12px;
            }
            QPushButton:hover { background-color: #3d3d3d; }
        """)
        refresh_btn.clicked.connect(self._refresh_processes)
        header.addWidget(refresh_btn)

        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.proc_container = QWidget()
        self.proc_list = QVBoxLayout(self.proc_container)
        self.proc_list.setSpacing(4)
        self.proc_list.setContentsMargins(0, 0, 0, 0)
        self.proc_list.addStretch()

        scroll.setWidget(self.proc_container)
        layout.addWidget(scroll, 1)

        return tab

    def connect_signals(self):
        self.lock_btn.clicked.connect(self._toggle_lock)
        self.lock_mgr.lock_state_changed.connect(self._on_lock_state)
        self.lock_mgr.app_blocked.connect(self._on_app_blocked)
        self.mode_combo.currentIndexChanged.connect(self._on_mode_change)
        self.auto_lock_cb.stateChanged.connect(self._on_auto_lock_change)

    def _toggle_lock(self):
        if self.lock_mgr.is_locked:
            self.lock_mgr.stop_lock()
        else:
            self.lock_mgr.start_lock()

    def _on_lock_state(self, locked):
        if locked:
            self.status_label.setText("Locked - Focus Active")
            self.status_label.setStyleSheet("color: #4CAF50; font-size: 18px; font-weight: 600;")
            self.lock_btn.setText("Stop Lock")
            self.lock_btn.setStyleSheet("""
                QPushButton {
                    background-color: #F44336; color: white; border: none;
                    border-radius: 10px; padding: 8px 32px; font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover { background-color: #E53935; }
            """)
        else:
            self.status_label.setText("Unlocked")
            self.status_label.setStyleSheet("color: #808098; font-size: 18px; font-weight: 600;")
            self.lock_btn.setText("Start Lock")
            self.lock_btn.setStyleSheet("""
                QPushButton {
                    background-color: #6C63FF; color: white; border: none;
                    border-radius: 10px; padding: 8px 32px; font-size: 15px;
                    font-weight: 600;
                }
                QPushButton:hover { background-color: #7B73FF; }
            """)

    def _on_app_blocked(self, app_name):
        self.status_label.setText(f"Blocked: {app_name}")

    def _on_mode_change(self, index):
        mode = "allowlist" if index == 1 else "blocklist"
        self.lock_mgr.set_lock_mode(mode)

    def _on_auto_lock_change(self, state):
        self.lock_mgr.set_lock_on_timer(state == Qt.CheckState.Checked.value)

    def _add_blocked(self):
        name = self.block_input.text().strip()
        if name:
            self.lock_mgr.add_app(name, is_allowed=False)
            self.block_input.clear()
            self.refresh()

    def _add_allowed(self):
        name = self.allow_input.text().strip()
        if name:
            self.lock_mgr.add_app(name, is_allowed=True)
            self.allow_input.clear()
            self.refresh()

    def _remove_app(self, app_id):
        self.lock_mgr.remove_app(app_id)
        self.refresh()

    def _toggle_app(self, app_id):
        self.lock_mgr.toggle_blocked(app_id)
        self.refresh()

    def _refresh_processes(self):
        self._populate_processes()

    def _populate_processes(self):
        while self.proc_list.count():
            item = self.proc_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        procs = self.lock_mgr.get_running_processes_sorted()
        blocked_names = {a['app_name'].lower() for a in self.lock_mgr.get_all_apps()}

        if not procs:
            lbl = QLabel("No running processes found.")
            lbl.setStyleSheet("color: #666; padding: 16px;")
            self.proc_list.addWidget(lbl)
        else:
            for proc in procs[:200]:
                frame = QFrame()
                frame.setStyleSheet("""
                    QFrame {
                        background-color: #1e1e1e;
                        border-radius: 6px; padding: 4px;
                    }
                    QFrame:hover { background-color: #252525; }
                """)
                row = QHBoxLayout(frame)
                row.setContentsMargins(10, 6, 6, 6)

                lbl = QLabel(proc)
                lbl.setStyleSheet("color: #aaa; font-size: 12px;")
                row.addWidget(lbl, 1)

                is_blocked = proc.lower() in blocked_names
                if not is_blocked:
                    add_btn = QPushButton("Block")
                    add_btn.setFixedHeight(24)
                    add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
                    add_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #2d2d2d; color: #888; border: none;
                            border-radius: 4px; padding: 2px 10px; font-size: 10px;
                        }
                        QPushButton:hover { background-color: #F44336; color: white; }
                    """)
                    add_btn.clicked.connect(lambda checked, n=proc: self._add_from_proc(n))
                    row.addWidget(add_btn)
                else:
                    lbl2 = QLabel("Blocked")
                    lbl2.setStyleSheet("color: #4CAF50; font-size: 10px;")
                    row.addWidget(lbl2)

                self.proc_list.addWidget(frame)

        self.proc_list.addStretch()

    def _add_from_proc(self, name):
        self.lock_mgr.add_app(name, is_allowed=False)
        self.refresh()

    def refresh(self):
        self.mode_combo.setCurrentIndex(1 if self.lock_mgr.lock_mode == "allowlist" else 0)
        self.auto_lock_cb.setChecked(self.lock_mgr.lock_on_timer)
        self._on_lock_state(self.lock_mgr.is_locked)
        self._refresh_blocked()
        self._refresh_allowed()
        self._populate_processes()

    def _refresh_blocked(self):
        while self.blocked_list.count():
            item = self.blocked_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        apps = [a for a in self.lock_mgr.get_all_apps()
                if not a.get('is_allowed')]
        if not apps:
            lbl = QLabel("No blocked apps. Add some above or from Running Processes.")
            lbl.setStyleSheet("color: #666; padding: 16px;")
            lbl.setWordWrap(True)
            self.blocked_list.addWidget(lbl)
        else:
            for app in apps:
                self.blocked_list.addWidget(AppItem(app, self._remove_app, self._toggle_app))

        self.blocked_list.addStretch()

    def _refresh_allowed(self):
        while self.allowed_list.count():
            item = self.allowed_list.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        apps = [a for a in self.lock_mgr.get_all_apps()
                if a.get('is_allowed')]
        if not apps:
            lbl = QLabel("No allowed apps. Add apps you want to permit in Allowlist mode.")
            lbl.setStyleSheet("color: #666; padding: 16px;")
            lbl.setWordWrap(True)
            self.allowed_list.addWidget(lbl)
        else:
            for app in apps:
                self.allowed_list.addWidget(AppItem(app, self._remove_app, self._toggle_app))

        self.allowed_list.addStretch()
