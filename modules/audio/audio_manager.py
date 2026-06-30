from enum import Enum
from pathlib import Path

import pygame
from PySide6.QtCore import QObject, Signal


ASSETS_DIR = Path(__file__).parent.parent.parent.parent / "assets"

SOUND_FILES = {
    "White Noise": "White_Noise.mp3",
    "Pink Noise": "Pink_Noise.mp3",
    "Brown Noise": "Brown_Noise.mp3",
    "Rain": "Rain_Sounds.mp3",
    "Forest": "Forest_Sounds.mp3",
    "Ocean": "Ocean_Sounds.mp3",
}


class SoundType(Enum):
    WHITE_NOISE = "White Noise"
    PINK_NOISE = "Pink Noise"
    BROWN_NOISE = "Brown Noise"
    RAIN = "Rain"
    FOREST = "Forest"
    OCEAN = "Ocean"


class AudioManager(QObject):
    volume_changed = Signal(float)
    sound_changed = Signal(str)

    def __init__(self, parent=None):
        super().__init__(parent)
        pygame.mixer.init(frequency=44100, size=-16, channels=2)
        self._volume = 0.5
        self._is_playing = False
        self._sound_type = SoundType.WHITE_NOISE

    def _get_file_path(self, sound_type: SoundType) -> str:
        filename = SOUND_FILES.get(sound_type.value)
        if not filename:
            return ""
        path = ASSETS_DIR / filename
        return str(path) if path.exists() else ""

    def play(self, sound_type: SoundType):
        self.stop()
        self._sound_type = sound_type
        path = self._get_file_path(sound_type)

        if not path:
            print(f"AudioManager: No file found for {sound_type.value}")
            return

        try:
            pygame.mixer.music.load(path)
            pygame.mixer.music.set_volume(self._volume)
            pygame.mixer.music.play(-1)
            self._is_playing = True
            self.sound_changed.emit(sound_type.value)
        except Exception as e:
            print(f"AudioManager: {e}")

    def stop(self):
        if pygame.mixer.get_init():
            pygame.mixer.music.stop()
            pygame.mixer.music.unload()
        self._is_playing = False

    def set_volume(self, volume: float):
        self._volume = max(0.0, min(1.0, volume))
        if pygame.mixer.get_init():
            pygame.mixer.music.set_volume(self._volume)
        self.volume_changed.emit(self._volume)

    @property
    def volume(self):
        return self._volume

    @property
    def is_playing(self):
        return self._is_playing

    @property
    def current_sound(self):
        return self._sound_type

    def cleanup(self):
        self.stop()
        pygame.mixer.quit()
