# sound_manager.py
import pygame
import os
import random

sound_bank = {}
music_tracks = {}
music_keys = []

# Internal playlist loop toggle
_loop_music_playlist = True

# ----- NEW: SFX master volume (0..1) -----
_sfx_master = 0.7

def init_audio(num_channels: int = 32):
    """Call once after pygame.init() / mixer.pre_init()."""
    pygame.mixer.set_num_channels(num_channels)

def set_sfx_volume(percent: int):
    """Slider -> 0..100"""
    global _sfx_master
    _sfx_master = max(0, min(100, int(percent))) / 100.0

def set_music_volume(percent: int):
    """Slider -> 0..100"""
    pygame.mixer.music.set_volume(max(0, min(100, int(percent))) / 100.0)

def load_sound_bank():
    global sound_bank, music_tracks, music_keys
    sound_bank.clear()
    music_tracks.clear()
    music_keys.clear()

    # Load sound effects
    sfx_path = os.path.join("sound effects")
    for filename in os.listdir(sfx_path):
        if filename.endswith(".wav"):
            key = filename[:-4]  # strip .wav
            full_path = os.path.join(sfx_path, filename)
            snd = pygame.mixer.Sound(full_path)
            sound_bank[key] = snd

    # Load music metadata
    music_path = os.path.join("music")
    for filename in os.listdir(music_path):
        if filename.endswith(".ogg"):
            key = filename[:-4]  # strip .ogg
            full_path = os.path.join(music_path, filename)
            music_tracks[key] = full_path
            music_keys.append(key)

# ----- CHANGED: obey SFX master every time we play -----
def play_sound(name: str, one_shot_vol: float = 1.0):
    """
    Plays a sound by key.
    final volume = _sfx_master * one_shot_vol
    """
    snd = sound_bank.get(name)
    if not snd:
        return
    ch = snd.play()
    if ch:
        ch.set_volume(_sfx_master * one_shot_vol)
        
def play_sound_obj(snd, one_shot_vol: float = 1.0):
    """Bus-aware play for an already-loaded pygame.mixer.Sound."""
    ch = snd.play()
    if ch:
        ch.set_volume(_sfx_master * one_shot_vol)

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
