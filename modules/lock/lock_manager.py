import subprocess

from PySide6.QtCore import QObject, Signal, QTimer

from src.database.db_manager import DatabaseManager


SYSTEM_PROCESSES = {
    "System", "Registry", "smss.exe", "csrss.exe", "wininit.exe",
    "services.exe", "lsass.exe", "svchost.exe", "winlogon.exe",
    "fontdrvhost.exe", "spoolsv.exe", "dwm.exe", "winlogon.exe",
    "sihost.exe", "taskhostw.exe", "runtimebroker.exe",
    "securityhealthservice.exe", "searchindexer.exe",
    "com surrogate", "system idle process",
}


class LockManager(QObject):
    lock_state_changed = Signal(bool)
    app_blocked = Signal(str)

    def __init__(self, db: DatabaseManager, parent=None):
        super().__init__(parent)
        self.db = db
        self._locked = False
        self._lock_mode = "blocklist"
        self._lock_on_timer = False
        self._timer = QTimer(self)
        self._timer.timeout.connect(self._scan_processes)
        self._blocked_apps = []
        self._allowed_apps = set()
        self._load_settings()
        self._load_lists()

    def _load_settings(self):
        row = self.db.fetch_one("SELECT value FROM lock_settings WHERE key = 'lock_mode'")
        if row:
            self._lock_mode = row['value']
        row = self.db.fetch_one("SELECT value FROM lock_settings WHERE key = 'lock_on_timer'")
        if row:
            self._lock_on_timer = row['value'] == "1"

    def _load_lists(self):
        apps = self.db.fetch_all("SELECT * FROM blocked_apps ORDER BY app_name")
        self._blocked_apps = [a for a in apps if a.get('blocked') and not a.get('is_allowed')]
        self._allowed_apps = set(a['app_name'].lower() for a in apps if a.get('is_allowed'))

    def start_lock(self):
        self._locked = True
        self._timer.start(3000)
        self.lock_state_changed.emit(True)
        self._scan_processes()

    def stop_lock(self):
        self._locked = False
        self._timer.stop()
        self.lock_state_changed.emit(False)

    @property
    def is_locked(self):
        return self._locked

    @property
    def lock_mode(self):
        return self._lock_mode

    def set_lock_mode(self, mode: str):
        if mode in ("blocklist", "allowlist"):
            self._lock_mode = mode
            self.db.execute(
                "INSERT OR REPLACE INTO lock_settings (key, value) VALUES ('lock_mode', ?)", (mode,)
            )

    @property
    def lock_on_timer(self):
        return self._lock_on_timer

    def set_lock_on_timer(self, enabled: bool):
        self._lock_on_timer = enabled
        self.db.execute(
            "INSERT OR REPLACE INTO lock_settings (key, value) VALUES ('lock_on_timer', ?)",
            ("1" if enabled else "0",)
        )

    def _get_running_processes(self):
        try:
            result = subprocess.run(
                ["powershell", "-NoProfile", "-Command",
                 "Get-Process | Select-Object -ExpandProperty ProcessName"],
                capture_output=True, text=True, timeout=5
            )
            names = set()
            for line in result.stdout.strip().split('\n'):
                line = line.strip().lower()
                if line and line not in ("", "processname"):
                    names.add(line + ".exe")
            return names
        except Exception:
            return set()

    def get_running_processes_sorted(self):
        processes = self._get_running_processes()
        return sorted(processes)

    def _scan_processes(self):
        running = self._get_running_processes()
        if not running:
            return

        if self._lock_mode == "allowlist":
            allowed = {a.lower() for a in self._allowed_apps}
            for proc in running:
                pl = proc.lower()
                if pl not in allowed and pl not in SYSTEM_PROCESSES:
                    self._kill_process(proc)
                    self.app_blocked.emit(proc)
        else:
            for app in self._blocked_apps:
                name = app['app_name'].lower()
                for proc in running:
                    pl = proc.lower()
                    if name in pl or pl in name:
                        self._kill_process(proc)
                        self.app_blocked.emit(proc)

    def _kill_process(self, name):
        try:
            subprocess.run(
                ["taskkill", "/F", "/IM", name],
                capture_output=True, timeout=3
            )
        except Exception:
            pass

    def add_app(self, app_name: str, is_allowed: bool = False):
        if not app_name.strip():
            return
        name = app_name.strip()
        if not name.endswith(".exe"):
            name += ".exe"
        existing = self.db.fetch_one(
            "SELECT id FROM blocked_apps WHERE app_name = ? AND is_allowed = ?",
            (name, 1 if is_allowed else 0)
        )
        if existing:
            return
        self.db.execute(
            "INSERT INTO blocked_apps (app_name, is_allowed, blocked) VALUES (?, ?, ?)",
            (name, 1 if is_allowed else 0, 1)
        )
        self._load_lists()

    def remove_app(self, app_id: int):
        self.db.execute("DELETE FROM blocked_apps WHERE id = ?", (app_id,))
        self._load_lists()

    def toggle_blocked(self, app_id: int):
        app = self.db.fetch_one("SELECT * FROM blocked_apps WHERE id = ?", (app_id,))
        if app:
            new = 0 if app['blocked'] else 1
            self.db.execute("UPDATE blocked_apps SET blocked = ? WHERE id = ?", (new, app_id))
            self._load_lists()

    def get_all_apps(self):
        return self.db.fetch_all("SELECT * FROM blocked_apps ORDER BY is_allowed DESC, app_name")

    def cleanup(self):
        if self._locked:
            self.stop_lock()
