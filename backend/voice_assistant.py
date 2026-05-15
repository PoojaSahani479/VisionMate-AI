import time

import pyttsx3

from config import SAME_MESSAGE_COOLDOWN_SECONDS, VOICE_COOLDOWN_SECONDS, VOICE_RATE, VOICE_VOLUME


class VoiceAssistant:
    def __init__(self):
        self.enabled = True
        self.last_spoken_at = 0.0
        self.message_history = {}
        self.engine = pyttsx3.init()
        self.engine.setProperty("rate", VOICE_RATE)
        self.engine.setProperty("volume", VOICE_VOLUME)

    def toggle(self):
        self.enabled = not self.enabled
        if self.enabled:
            self.speak("Voice guidance enabled", force=True)

    def speak(self, message, force=False):
        if not self.enabled and not force:
            return

        now = time.time()
        recently_spoken = now - self.message_history.get(message, 0) < SAME_MESSAGE_COOLDOWN_SECONDS
        global_cooldown_active = now - self.last_spoken_at < VOICE_COOLDOWN_SECONDS

        if not force and (recently_spoken or global_cooldown_active):
            return

        self.engine.say(message)
        self.engine.runAndWait()
        self.last_spoken_at = time.time()
        self.message_history[message] = self.last_spoken_at
