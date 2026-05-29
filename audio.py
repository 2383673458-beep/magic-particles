from pathlib import Path

import pygame


class SoundManager:
    def __init__(self):
        self.enabled = False
        self.sounds = {}

        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()

            sound_dir = Path(__file__).resolve().parent / "assets" / "sounds"
            self.sounds = {
                "shift": pygame.mixer.Sound(str(sound_dir / "shift.wav")),
                "control": pygame.mixer.Sound(str(sound_dir / "control.wav")),
                "scale": pygame.mixer.Sound(str(sound_dir / "scale.wav")),
                "unlock": pygame.mixer.Sound(str(sound_dir / "unlock.wav")),
            }
            self.sounds["shift"].set_volume(0.55)
            self.sounds["control"].set_volume(0.35)
            self.sounds["scale"].set_volume(0.30)
            self.sounds["unlock"].set_volume(0.38)
            self.enabled = True
        except pygame.error:
            self.enabled = False

    def play(self, name):
        if not self.enabled:
            return

        sound = self.sounds.get(name)
        if sound is not None:
            sound.play()
