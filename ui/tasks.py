from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QLineEdit, QCheckBox, QScrollArea, QFrame, QComboBox,
    QTextEdit, QSizePolicy
)


class TaskItem(QFrame):
    def __init__(self, task_data, on_toggle, on_delete):
        super().__init__()
        self.task_id = task_data['id']
        self._on_toggle = on_toggle
        self._on_delete = on_delete
        self.setStyleSheet(f"""
            QFrame {{
                background-color: #1e1e1e;
                border-radius: 8px;
                border-left: 4px solid #6C63FF;
                padding: 4px;
            }}
        """)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 8)
        layout.setSpacing(12)

        self.checkbox = QCheckBox()
        self.checkbox.setChecked(bool(task_data['completed']))
        self.checkbox.setStyleSheet("""
            QCheckBox::indicator {
                width: 20px; height: 20px; border-radius: 10px;
                border: 2px solid #6C63FF;
            }
            QCheckBox::indicator:checked {
                background-color: #4CAF50;
                border: 2px solid #4CAF50;
            }
        """)
        self.checkbox.stateChanged.connect(lambda: self._on_toggle(self.task_id))
        layout.addWidget(self.checkbox)

        info_layout = QVBoxLayout()
        info_layout.setSpacing(2)

        self.title_label = QLabel(task_data['title'])
        self.title_label.setStyleSheet("color: #ffffff; font-size: 14px;")
        info_layout.addWidget(self.title_label)

        cat = task_data.get('category', 'General')
        self.cat_label = QLabel(cat)
        self.cat_label.setStyleSheet(f"color: #888888; font-size: 11px;")
        info_layout.addWidget(self.cat_label)

        layout.addLayout(info_layout, 1)

        del_btn = QPushButton("X")
        del_btn.setFixedSize(28, 28)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent; color: #666; border: none;
                border-radius: 14px; font-size: 14px;
            }
            QPushButton:hover {
                background-color: #F44336; color: white;
            }
        """)
        del_btn.clicked.connect(lambda: self._on_delete(self.task_id))
        layout.addWidget(del_btn)


class TasksPage(QWidget):
    def __init__(self, task_manager):
        super().__init__()
        self.task_mgr = task_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        title = QLabel("Tasks")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        layout.addWidget(title)

        add_card = QFrame()
        add_card.setStyleSheet("""
            QFrame {
                background-color: #1e1e1e;
                border-radius: 12px;
                padding: 16px;
            }
        """)
        add_layout = QVBoxLayout(add_card)
        add_layout.setSpacing(10)

        input_layout = QHBoxLayout()
        input_layout.setSpacing(10)

        self.task_input = QLineEdit()
        self.task_input.setPlaceholderText("Add a new task...")
        self.task_input.setStyleSheet("""
            QLineEdit {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 8px; padding: 10px 14px; font-size: 14px;
            }
        """)
        self.task_input.returnPressed.connect(self._add_task)
        input_layout.addWidget(self.task_input, 1)

        self.category_combo = QComboBox()
        self.category_combo.addItems(["General", "Work", "Personal", "Study", "Health"])
        self.category_combo.setStyleSheet("""
            QComboBox {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 8px; padding: 10px 14px; font-size: 13px;
            }
            QComboBox::drop-down { border: none; width: 30px; }
            QComboBox QAbstractItemView {
                background-color: #2d2d2d; color: #fff; border: none;
                selection-background-color: #6C63FF;
            }
        """)
        input_layout.addWidget(self.category_combo)

        self.add_btn = QPushButton("Add")
        self.add_btn.setFixedHeight(40)
        self.add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.add_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 8px; padding: 8px 20px; font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """)
        self.add_btn.clicked.connect(self._add_task)
        input_layout.addWidget(self.add_btn)

        add_layout.addLayout(input_layout)

        filter_layout = QHBoxLayout()
        self.filter_all_btn = QPushButton("All")
        self.filter_pending_btn = QPushButton("Pending")
        self.filter_completed_btn = QPushButton("Completed")

        self._current_filter = "all"

        for btn in (self.filter_all_btn, self.filter_pending_btn, self.filter_completed_btn):
            btn.setFixedHeight(32)
            btn.setCursor(Qt.CursorShape.PointingHandCursor)
            btn.setStyleSheet(self._filter_btn_style(btn == self.filter_all_btn))
            btn.clicked.connect(lambda checked, b=btn, f=btn.text().lower():
                                self._set_filter(f))
            filter_layout.addWidget(btn)

        filter_layout.addStretch()
        add_layout.addLayout(filter_layout)

        layout.addWidget(add_card)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.task_container = QWidget()
        self.task_list_layout = QVBoxLayout(self.task_container)
        self.task_list_layout.setSpacing(6)
        self.task_list_layout.setContentsMargins(0, 0, 0, 0)
        self.task_list_layout.addStretch()

        scroll.setWidget(self.task_container)
        layout.addWidget(scroll, 1)

    def _filter_btn_style(self, active):
        if active:
            return """
                QPushButton {
                    background-color: #6C63FF; color: white; border: none;
                    border-radius: 6px; padding: 4px 14px; font-size: 12px;
                }
            """
        return """
            QPushButton {
                background-color: #2d2d2d; color: #888; border: none;
                border-radius: 6px; padding: 4px 14px; font-size: 12px;
            }
            QPushButton:hover { background-color: #3d3d3d; color: #fff; }
        """

    def _set_filter(self, filter_name):
        self._current_filter = filter_name
        for btn in (self.filter_all_btn, self.filter_pending_btn, self.filter_completed_btn):
            btn.setStyleSheet(self._filter_btn_style(btn.text().lower() == filter_name))
        self.refresh()

    def _add_task(self):
        title = self.task_input.text().strip()
        if not title:
            return
        category = self.category_combo.currentText()
        self.task_mgr.add_task(title=title, category=category)
        self.task_input.clear()
        self.refresh()

    def _toggle_task(self, task_id):
        self.task_mgr.toggle_task(task_id)
        self.refresh()

    def _delete_task(self, task_id):
        self.task_mgr.delete_task(task_id)
        self.refresh()

    def refresh(self):
        while self.task_list_layout.count():
            item = self.task_list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        if self._current_filter == "all":
            tasks = self.task_mgr.get_all_tasks()
        elif self._current_filter == "pending":
            tasks = self.task_mgr.get_pending_tasks()
        else:
            tasks = self.task_mgr.get_completed_tasks()

        if not tasks:
            lbl = QLabel("No tasks here. Add one above!")
            lbl.setStyleSheet("color: #666; font-size: 14px; padding: 24px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.task_list_layout.addWidget(lbl)
        else:
            for task in tasks:
                item = TaskItem(task, self._toggle_task, self._delete_task)
                self.task_list_layout.addWidget(item)

        self.task_list_layout.addStretch()
