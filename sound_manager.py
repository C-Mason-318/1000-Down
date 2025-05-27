# sound_manager.py

import pygame
import os
import random

sound_bank = {}
music_tracks = {}
music_keys = []

# Internal playlist loop toggle
_loop_music_playlist = True

def load_sound_bank():
    global sound_bank, music_tracks, music_keys
    sound_bank.clear()
    music_tracks.clear()
    music_keys.clear()

    # Load sound effects
    sfx_path = os.path.join("sound effects")
    for filename in os.listdir(sfx_path):
        if filename.endswith(".wav"):
            key = filename.replace(".wav", "")
            full_path = os.path.join(sfx_path, filename)
            sound_bank[key] = pygame.mixer.Sound(full_path)

    # Load music metadata
    music_path = os.path.join("music")
    for filename in os.listdir(music_path):
        if filename.endswith(".ogg"):
            key = filename.replace(".ogg", "")
            full_path = os.path.join(music_path, filename)
            music_tracks[key] = full_path
            music_keys.append(key)

def play_sound(name):
    if name in sound_bank:
        sound_bank[name].play()

def play_music(name, loop=True, fade_ms=1000):
    if name in music_tracks:
        pygame.mixer.music.stop()
        pygame.mixer.music.load(music_tracks[name])
        pygame.mixer.music.play(-1 if loop else 0, fade_ms=fade_ms)

def play_random_music_playlist(loop=True, fade_ms=1000):
    global _loop_music_playlist
    _loop_music_playlist = loop
    _play_next_random_track(fade_ms=fade_ms)
    pygame.mixer.music.set_endevent(pygame.USEREVENT + 99)

def _play_next_random_track(fade_ms=1000):
    if music_keys:
        next_track = random.choice(music_keys)
        pygame.mixer.music.load(music_tracks[next_track])
        pygame.mixer.music.play(0, fade_ms=fade_ms)

def handle_music_event(event):
    if event.type == pygame.USEREVENT + 99 and _loop_music_playlist:
        _play_next_random_track()