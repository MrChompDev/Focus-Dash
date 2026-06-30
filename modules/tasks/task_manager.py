from src.database.db_manager import DatabaseManager


class TaskManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def get_all_tasks(self):
        return self.db.fetch_all("SELECT * FROM tasks ORDER BY priority DESC, created_at DESC")

    def get_pending_tasks(self):
        return self.db.fetch_all("SELECT * FROM tasks WHERE completed = 0 ORDER BY priority DESC, created_at DESC")

    def get_completed_tasks(self):
        return self.db.fetch_all("SELECT * FROM tasks WHERE completed = 1 ORDER BY created_at DESC")

    def add_task(self, title, description="", category="General", priority=0, due_date=None):
        self.db.execute(
            "INSERT INTO tasks (title, description, category, priority, due_date) VALUES (?, ?, ?, ?, ?)",
            (title, description, category, priority, due_date)
        )

    def update_task(self, task_id, title=None, description=None, category=None, priority=None, due_date=None):
        fields = []
        values = []
        if title is not None:
            fields.append("title = ?")
            values.append(title)
        if description is not None:
            fields.append("description = ?")
            values.append(description)
        if category is not None:
            fields.append("category = ?")
            values.append(category)
        if priority is not None:
            fields.append("priority = ?")
            values.append(priority)
        if due_date is not None:
            fields.append("due_date = ?")
            values.append(due_date)
        if fields:
            values.append(task_id)
            self.db.execute(f"UPDATE tasks SET {', '.join(fields)} WHERE id = ?", values)

    def toggle_task(self, task_id):
        task = self.db.fetch_one("SELECT completed FROM tasks WHERE id = ?", (task_id,))
        if task:
            new_state = 0 if task['completed'] else 1
            self.db.execute("UPDATE tasks SET completed = ? WHERE id = ?", (new_state, task_id))

    def delete_task(self, task_id):
        self.db.execute("DELETE FROM tasks WHERE id = ?", (task_id,))

    def get_categories(self):
        return [r['category'] for r in self.db.fetch_all("SELECT DISTINCT category FROM tasks ORDER BY category")]

    def get_task_count(self):
        row = self.db.fetch_one("SELECT COUNT(*) as count FROM tasks WHERE completed = 0")
        return row['count'] if row else 0
