from pathlib import Path
from PySide6.QtGui import QPixmap


class WhiteboardManager:
    def __init__(self):
        self.data_dir = Path(__file__).parent.parent.parent.parent / "data"
        self.data_dir.mkdir(exist_ok=True)
        self._board_path = self.data_dir / "whiteboard.png"

    def save_board(self, pixmap: QPixmap):
        pixmap.save(str(self._board_path))

    def load_board(self):
        if self._board_path.exists():
            return str(self._board_path)
        return None

    def clear_board(self):
        if self._board_path.exists():
            self._board_path.unlink()
