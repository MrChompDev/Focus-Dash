from PySide6.QtCore import Qt, QRect
from PySide6.QtGui import QFont
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QScrollArea, QFrame, QTextEdit, QGridLayout, QSizePolicy,
    QColorDialog, QMenu, QApplication
)


NOTE_COLORS = [
    ("#FFF3CD", "Yellow"),
    ("#FFD6D6", "Red"),
    ("#D6F5D6", "Green"),
    ("#D6E8FF", "Blue"),
    ("#E8D6FF", "Purple"),
    ("#FFE8D6", "Orange"),
    ("#D6FFF5", "Teal"),
    ("#F0F0F0", "Gray"),
]


class NoteWidget(QFrame):
    def __init__(self, note_data, on_delete, on_update):
        super().__init__()
        self.note_id = note_data['id']
        self._on_delete = on_delete
        self._on_update = on_update
        self._color = note_data['color']
        self.setup_ui(note_data)

    def setup_ui(self, note_data):
        self.setStyleSheet(f"""
            QFrame {{
                background-color: {note_data['color']};
                border-radius: 10px;
                padding: 0px;
            }}
        """)
        self.setFixedSize(260, 260)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 8, 12, 12)
        layout.setSpacing(6)

        header = QHBoxLayout()
        self.color_btn = QPushButton("C")
        self.color_btn.setFixedSize(24, 24)
        self.color_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.color_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: none; font-size: 16px;
                color: #333;
            }
        """)
        self.color_btn.clicked.connect(self._change_color)
        header.addWidget(self.color_btn)
        header.addStretch()

        del_btn = QPushButton("X")
        del_btn.setFixedSize(24, 24)
        del_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        del_btn.setStyleSheet("""
            QPushButton {
                background: transparent; border: none; font-size: 14px;
                color: #666;
            }
            QPushButton:hover { color: #F44336; }
        """)
        del_btn.clicked.connect(lambda: self._on_delete(self.note_id))
        header.addWidget(del_btn)
        layout.addLayout(header)

        self.text_edit = QTextEdit()
        self.text_edit.setPlainText(note_data['content'])
        self.text_edit.setFrameShape(QFrame.Shape.NoFrame)
        self.text_edit.setStyleSheet(f"""
            QTextEdit {{
                background-color: transparent;
                color: #333333;
                font-size: 13px;
                border: none;
            }}
        """)
        self.text_edit.textChanged.connect(self._save_content)
        layout.addWidget(self.text_edit, 1)

    def _change_color(self):
        color = QColorDialog.getColor()
        if color and color.isValid():
            hex_color = color.name()
            self.setStyleSheet(f"""
                QFrame {{
                    background-color: {hex_color};
                    border-radius: 10px;
                }}
            """)
            self._color = hex_color
            self._save_content()

    def _save_content(self):
        self._on_update(self.note_id, {
            'content': self.text_edit.toPlainText(),
            'color': self._color,
        })


class NotesPage(QWidget):
    def __init__(self, note_manager):
        super().__init__()
        self.note_mgr = note_manager
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(16)

        header = QHBoxLayout()
        title = QLabel("Sticky Notes")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        add_btn = QPushButton("New Note")
        add_btn.setFixedHeight(40)
        add_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        add_btn.setStyleSheet("""
            QPushButton {
                background-color: #6C63FF; color: white; border: none;
                border-radius: 8px; padding: 8px 20px; font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover { background-color: #7B73FF; }
        """)
        add_btn.clicked.connect(self._add_note)
        header.addWidget(add_btn)

        clear_btn = QPushButton("Clear All")
        clear_btn.setFixedHeight(40)
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setStyleSheet("""
            QPushButton {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 8px; padding: 8px 20px; font-size: 14px;
            }
            QPushButton:hover { background-color: #3d3d3d; }
        """)
        clear_btn.clicked.connect(self._clear_all)
        header.addWidget(clear_btn)

        layout.addLayout(header)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QFrame.Shape.NoFrame)
        scroll.setStyleSheet("background: transparent;")

        self.grid_container = QWidget()
        self.grid_layout = QVBoxLayout(self.grid_container)
        self.grid_layout.setSpacing(16)
        self.grid_layout.setContentsMargins(0, 0, 0, 0)

        scroll.setWidget(self.grid_container)
        layout.addWidget(scroll, 1)

    def _add_note(self):
        import random
        color = random.choice(NOTE_COLORS)[0]
        note_id = self.note_mgr.add_note(content="", color=color)
        if note_id:
            self.refresh()

    def _delete_note(self, note_id):
        self.note_mgr.delete_note(note_id)
        self.refresh()

    def _update_note(self, note_id, data):
        self.note_mgr.update_note(
            note_id,
            content=data.get('content'),
            color=data.get('color')
        )

    def _clear_all(self):
        notes = self.note_mgr.get_all_notes()
        for note in notes:
            self.note_mgr.delete_note(note['id'])
        self.refresh()

    def refresh(self):
        while self.grid_layout.count():
            item = self.grid_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        notes = self.note_mgr.get_all_notes()
        if not notes:
            lbl = QLabel("No sticky notes yet. Click '+ New Note' to start!")
            lbl.setStyleSheet("color: #666; font-size: 14px; padding: 40px;")
            lbl.setAlignment(Qt.AlignmentFlag.AlignCenter)
            self.grid_layout.addWidget(lbl)
            self.grid_layout.addStretch()
            return

        row_layout = None
        for i, note in enumerate(notes):
            if i % 4 == 0:
                row_layout = QHBoxLayout()
                row_layout.setSpacing(16)
                self.grid_layout.addLayout(row_layout)
            note_widget = NoteWidget(note, self._delete_note, self._update_note)
            row_layout.addWidget(note_widget)

        self.grid_layout.addStretch()
