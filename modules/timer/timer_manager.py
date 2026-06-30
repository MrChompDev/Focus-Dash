from enum import Enum
from PySide6.QtCore import QObject, Signal, QTimer


class TimerMode(Enum):
    POMODORO = "Pomodoro"
    DEEP_WORK = "Deep Work"
    STOPWATCH = "Stopwatch"


class TimerManager(QObject):
    time_updated = Signal(int)
    mode_changed = Signal(str)
    timer_completed = Signal()
    state_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        self._mode = TimerMode.POMODORO
        self._total_seconds = 25 * 60
        self._remaining_seconds = 25 * 60
        self._state = "stopped"
        self._qtimer = QTimer(self)
        self._qtimer.timeout.connect(self._tick)

        self._pomodoro_work = 25 * 60
        self._pomodoro_break = 5 * 60
        self._deep_work_duration = 90 * 60
        self._is_break = False

    @property
    def mode(self):
        return self._mode

    def set_mode(self, mode: TimerMode):
        self.stop()
        self._mode = mode
        self._is_break = False
        self._reset_duration()
        self.mode_changed.emit(mode.value)

    def _reset_duration(self):
        if self._mode == TimerMode.POMODORO:
            self._total_seconds = self._pomodoro_break if self._is_break else self._pomodoro_work
        elif self._mode == TimerMode.DEEP_WORK:
            self._total_seconds = self._deep_work_duration
        elif self._mode == TimerMode.STOPWATCH:
            self._total_seconds = 0
        self._remaining_seconds = self._total_seconds
        self.time_updated.emit(self._remaining_seconds)

    def start(self):
        if self._state == "stopped":
            self._reset_duration()
        self._state = "running"
        self.state_changed.emit("running")
        self._qtimer.start(1000)

    def pause(self):
        if self._state == "running":
            self._state = "paused"
            self.state_changed.emit("paused")
            self._qtimer.stop()

    def resume(self):
        if self._state == "paused":
            self._state = "running"
            self.state_changed.emit("running")
            self._qtimer.start(1000)

    def stop(self):
        self._state = "stopped"
        self.state_changed.emit("stopped")
        self._qtimer.stop()
        self._reset_duration()

    def _tick(self):
        if self._mode == TimerMode.STOPWATCH:
            self._total_seconds += 1
            self._remaining_seconds = self._total_seconds
        else:
            self._remaining_seconds -= 1

        self.time_updated.emit(self._remaining_seconds)

        if self._mode != TimerMode.STOPWATCH and self._remaining_seconds <= 0:
            self._qtimer.stop()
            self.timer_completed.emit()
            if self._mode == TimerMode.POMODORO:
                self._is_break = not self._is_break
                self._reset_duration()

    def get_time_string(self):
        total = self._remaining_seconds if self._mode != TimerMode.STOPWATCH else self._total_seconds
        minutes = abs(total) // 60
        seconds = abs(total) % 60
        return f"{minutes:02d}:{seconds:02d}"

    def get_mode_seconds(self):
        return self._total_seconds if self._mode != TimerMode.STOPWATCH else self._remaining_seconds

    def set_pomodoro_work(self, minutes: int):
        self._pomodoro_work = minutes * 60

    def set_pomodoro_break(self, minutes: int):
        self._pomodoro_break = minutes * 60

    def set_deep_work_duration(self, minutes: int):
        self._deep_work_duration = minutes * 60

    @property
    def progress(self):
        if self._mode == TimerMode.STOPWATCH or self._total_seconds == 0:
            return 0.0
        return 1.0 - (self._remaining_seconds / self._total_seconds)

    @property
    def is_break(self):
        return self._is_break

    @property
    def state(self):
        return self._state
