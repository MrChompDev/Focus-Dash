from PySide6.QtCore import Qt, QPoint, QRectF
from PySide6.QtGui import (
    QPainter, QPen, QColor, QPixmap, QMouseEvent,
    QFont, QBrush, QAction
)
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QColorDialog, QSlider, QFrame, QGraphicsView, QGraphicsScene,
    QGraphicsPixmapItem, QGraphicsRectItem, QSizePolicy, QFileDialog,
    QInputDialog
)


class WhiteboardPage(QWidget):
    def __init__(self, whiteboard_manager=None):
        super().__init__()
        self.board_mgr = whiteboard_manager
        self._drawing = False
        self._last_point = None
        self._pen_color = QColor("#6C63FF")
        self._pen_width = 3
        self._canvas_items = []
        self.setup_ui()

    def setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(24, 24, 24, 24)
        layout.setSpacing(12)

        header = QHBoxLayout()
        title = QLabel("Whiteboard")
        title.setStyleSheet("color: #ffffff; font-size: 22px; font-weight: bold;")
        header.addWidget(title)
        header.addStretch()

        color_btn = QPushButton("Color")
        color_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        color_btn.setStyleSheet(self._tool_btn_style())
        color_btn.clicked.connect(self._pick_color)
        header.addWidget(color_btn)

        self.size_slider = QSlider(Qt.Orientation.Horizontal)
        self.size_slider.setRange(1, 20)
        self.size_slider.setValue(3)
        self.size_slider.setFixedWidth(100)
        self.size_slider.setStyleSheet("""
            QSlider::groove:horizontal { height: 4px; background: #2d2d2d; border-radius: 2px; }
            QSlider::handle:horizontal { background: #6C63FF; width: 14px; height: 14px;
                margin: -5px 0; border-radius: 7px; }
            QSlider::sub-page:horizontal { background: #6C63FF; border-radius: 2px; }
        """)
        self.size_slider.valueChanged.connect(lambda v: setattr(self, '_pen_width', v))
        header.addWidget(QLabel("Size:"))
        header.addWidget(self.size_slider)

        clear_btn = QPushButton("Clear")
        clear_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        clear_btn.setStyleSheet(self._tool_btn_style())
        clear_btn.clicked.connect(self._clear_board)
        header.addWidget(clear_btn)

        save_btn = QPushButton("Save")
        save_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        save_btn.setStyleSheet(self._tool_btn_style())
        save_btn.clicked.connect(self._save_board)
        header.addWidget(save_btn)

        layout.addLayout(header)

        self.scene = QGraphicsScene(self)
        self.scene.setBackgroundBrush(QBrush(QColor("#1e1e1e")))

        self.view = QGraphicsView(self.scene)
        self.view.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.view.setDragMode(QGraphicsView.DragMode.NoDrag)
        self.view.setStyleSheet("""
            QGraphicsView {
                background-color: #1e1e1e;
                border: 1px solid #2d2d2d;
                border-radius: 12px;
            }
        """)
        self.view.mousePressEvent = self._mouse_press
        self.view.mouseMoveEvent = self._mouse_move
        self.view.mouseReleaseEvent = self._mouse_release

        layout.addWidget(self.view, 1)

    def _tool_btn_style(self):
        return """
            QPushButton {
                background-color: #2d2d2d; color: #ffffff; border: none;
                border-radius: 8px; padding: 8px 16px; font-size: 13px;
            }
            QPushButton:hover { background-color: #3d3d3d; }
        """

    def _pick_color(self):
        color = QColorDialog.getColor(self._pen_color, self)
        if color and color.isValid():
            self._pen_color = color

    def _mouse_press(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drawing = True
            self._last_point = self.view.mapToScene(event.pos())
            scene_pos = self.view.mapToScene(event.pos())
            item = self.scene.addEllipse(
                scene_pos.x() - self._pen_width / 2,
                scene_pos.y() - self._pen_width / 2,
                self._pen_width, self._pen_width,
                QPen(Qt.PenStyle.NoPen),
                QBrush(self._pen_color)
            )
            self._canvas_items.append(item)

    def _mouse_move(self, event):
        if self._drawing and self._last_point:
            current = self.view.mapToScene(event.pos())
            line = self.scene.addLine(
                self._last_point.x(), self._last_point.y(),
                current.x(), current.y(),
                QPen(self._pen_color, self._pen_width, Qt.PenStyle.SolidLine,
                     Qt.PenCapStyle.RoundCap, Qt.PenJoinStyle.RoundJoin)
            )
            self._canvas_items.append(line)

            dot = self.scene.addEllipse(
                current.x() - self._pen_width / 2,
                current.y() - self._pen_width / 2,
                self._pen_width, self._pen_width,
                QPen(Qt.PenStyle.NoPen),
                QBrush(self._pen_color)
            )
            self._canvas_items.append(dot)
            self._last_point = current

    def _mouse_release(self, event):
        if event.button() == Qt.MouseButton.LeftButton:
            self._drawing = False
            self._last_point = None

    def _clear_board(self):
        for item in self._canvas_items:
            self.scene.removeItem(item)
        self._canvas_items.clear()
        if self.board_mgr:
            self.board_mgr.clear_board()

    def _save_board(self):
        rect = self.scene.itemsBoundingRect()
        if rect.isNull():
            return

        pixmap = QPixmap(int(rect.width()) + 40, int(rect.height()) + 40)
        pixmap.fill(QColor("#1e1e1e"))
        painter = QPainter(pixmap)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        self.scene.render(painter, QRectF(), rect.adjusted(-20, -20, 20, 20))
        painter.end()

        if self.board_mgr:
            self.board_mgr.save_board(pixmap)

        path, _ = QFileDialog.getSaveFileName(self, "Save Whiteboard",
                                                "whiteboard.png", "PNG (*.png)")
        if path:
            pixmap.save(path)

    def refresh(self):
        if self.board_mgr:
            board_path = self.board_mgr.load_board()
            if board_path:
                pixmap = QPixmap(board_path)
                if not pixmap.isNull():
                    item = self.scene.addPixmap(pixmap)
                    self._canvas_items.append(item)
