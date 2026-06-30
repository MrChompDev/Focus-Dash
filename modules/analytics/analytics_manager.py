from datetime import date, datetime, timedelta

from src.database.db_manager import DatabaseManager


class AnalyticsManager:
    def __init__(self, db: DatabaseManager):
        self.db = db

    def record_session(self, mode, duration_seconds, completed=True):
        self.db.execute(
            "INSERT INTO focus_sessions (mode, duration_seconds, completed) VALUES (?, ?, ?)",
            (mode, duration_seconds, 1 if completed else 0)
        )

    def get_total_focus_time(self):
        row = self.db.fetch_one(
            "SELECT COALESCE(SUM(duration_seconds), 0) as total FROM focus_sessions WHERE completed = 1"
        )
        return row['total'] if row else 0

    def get_total_sessions(self):
        row = self.db.fetch_one(
            "SELECT COUNT(*) as count FROM focus_sessions WHERE completed = 1"
        )
        return row['count'] if row else 0

    def get_today_focus_time(self):
        today = date.today().isoformat()
        row = self.db.fetch_one(
            "SELECT COALESCE(SUM(duration_seconds), 0) as total FROM focus_sessions WHERE date = ? AND completed = 1",
            (today,)
        )
        return row['total'] if row else 0

    def get_weekly_focus_time(self):
        week_ago = (date.today() - timedelta(days=7)).isoformat()
        row = self.db.fetch_one(
            "SELECT COALESCE(SUM(duration_seconds), 0) as total FROM focus_sessions WHERE date >= ? AND completed = 1",
            (week_ago,)
        )
        return row['total'] if row else 0

    def get_current_streak(self):
        rows = self.db.fetch_all(
            "SELECT DISTINCT date FROM focus_sessions WHERE completed = 1 ORDER BY date DESC"
        )
        if not rows:
            return 0

        streak = 0
        check_date = date.today()

        for row in rows:
            session_date = datetime.strptime(row['date'], '%Y-%m-%d').date()
            if session_date == check_date:
                streak += 1
                check_date -= timedelta(days=1)
            elif session_date == check_date - timedelta(days=1):
                check_date = session_date
                streak += 1
                check_date -= timedelta(days=1)
            else:
                break

        return streak

    def get_longest_streak(self):
        rows = self.db.fetch_all(
            "SELECT DISTINCT date FROM focus_sessions WHERE completed = 1 ORDER BY date ASC"
        )
        if not rows:
            return 0

        dates = sorted(set(
            datetime.strptime(row['date'], '%Y-%m-%d').date()
            for row in rows
        ))

        longest = 0
        current = 1
        for i in range(1, len(dates)):
            if (dates[i] - dates[i - 1]).days == 1:
                current += 1
            else:
                longest = max(longest, current)
                current = 1
        return max(longest, current)

    def get_weekly_data(self):
        today = date.today()
        data = []
        for i in range(6, -1, -1):
            d = today - timedelta(days=i)
            row = self.db.fetch_one(
                "SELECT COALESCE(SUM(duration_seconds), 0) as total FROM focus_sessions WHERE date = ? AND completed = 1",
                (d.isoformat(),)
            )
            data.append({
                'date': d.strftime('%a'),
                'minutes': (row['total'] if row else 0) // 60
            })
        return data

    def get_mode_breakdown(self):
        return self.db.fetch_all(
            "SELECT mode, SUM(duration_seconds) as total, COUNT(*) as sessions "
            "FROM focus_sessions WHERE completed = 1 GROUP BY mode"
        )

    @staticmethod
    def format_duration(seconds):
        hours = seconds // 3600
        minutes = (seconds % 3600) // 60
        if hours > 0:
            return f"{hours}h {minutes}m"
        return f"{minutes}m"
