from src.database.db_manager import DatabaseManager


class NoteManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_all_notes(self):
        return self.db.fetch_all("SELECT * FROM notes ORDER BY updated_at DESC")

    def add_note(self, content="", color="#FFF3CD"):
        self.db.execute("INSERT INTO notes (content, color) VALUES (?, ?)", (content, color))
        row = self.db.fetch_one("SELECT * FROM notes ORDER BY id DESC LIMIT 1")
        return row['id'] if row else None

    def update_note(self, note_id, content=None, color=None, pos_x=None, pos_y=None, width=None, height=None):
        fields = ["updated_at = datetime('now', 'localtime')"]
        values = []
        if content is not None:
            fields.append("content = ?")
            values.append(content)
        if color is not None:
            fields.append("color = ?")
            values.append(color)
        if pos_x is not None:
            fields.append("pos_x = ?")
            values.append(pos_x)
        if pos_y is not None:
            fields.append("pos_y = ?")
            values.append(pos_y)
        if width is not None:
            fields.append("width = ?")
            values.append(width)
        if height is not None:
            fields.append("height = ?")
            values.append(height)
        if values:
            values.append(note_id)
            self.db.execute(f"UPDATE notes SET {', '.join(fields)} WHERE id = ?", values)

    def delete_note(self, note_id):
        self.db.execute("DELETE FROM notes WHERE id = ?", (note_id,))

    def get_note_count(self):
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM notes")
        return row['count'] if row else 0
