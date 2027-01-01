"""Composes the two original music loops: public/audio/invite.m4a and walk.m4a.

Run: python scripts/make_music.py [path-to-ffmpeg]
Notes that ring past the end wrap round to the start, so each file loops without a break.
"""
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "public" / "audio"
rng = np.random.default_rng(25)


def freq(semitones_from_d4):
    return 293.665 * 2 ** (semitones_from_d4 / 12)


def add(track, start, sound, gain):
    at = (np.arange(len(sound)) + int(start * RATE)) % len(track)
    np.add.at(track, at, sound * gain)


def clock(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def fade(sound, attack, release):
    a, r = int(attack * RATE), int(release * RATE)
    sound[:a] *= np.linspace(0, 1, a)
    sound[-r:] *= np.linspace(1, 0, r)
    return sound


def music_box(note):
    t = clock(3.0)
    f = freq(note)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d)
            for m, a, d in ((1, 1.0, 0.9), (2, 0.25, 0.5), (3.0, 0.12, 0.25), (5.4, 0.05, 0.08)))
    return fade(s, 0.004, 0.2)


def pad(note, seconds):
    t = clock(seconds)
    f = freq(note)
    s = sum(np.sin(2 * np.pi * f * d * t) for d in (0.998, 1.0, 1.003)) / 3
    return fade(s, seconds * 0.3, seconds * 0.4)


def tanpura(note):
    t = clock(5.0)
    f = freq(note)
    # the upper partials swell after the pluck, which gives the tanpura its shimmer
    s = sum(np.sin(2 * np.pi * f * n * t + n) / n ** 1.15
            * (1 - np.exp(-t / (0.04 * n))) * np.exp(-t / (2.6 / n ** 0.25))
            for n in range(1, 15))
    return fade(s, 0.01, 0.5)


def flute(note, seconds, previous):
    t = clock(seconds)
    glide = np.clip(t / 0.16, 0, 1)
    glide = glide * glide * (3 - 2 * glide)
    pitch = previous + (note - previous) * glide
    vibrato = 0.18 * np.sin(2 * np.pi * 5.1 * t) * np.clip((t - 0.5) / 0.8, 0, 1)
    phase = 2 * np.pi * np.cumsum(freq(pitch + vibrato)) / RATE
    breath = np.convolve(rng.standard_normal(len(t)), np.ones(12) / 12, "same")
    s = np.sin(phase) + 0.18 * np.sin(2 * phase) + 0.05 * np.sin(3 * phase) + 0.05 * breath
    return fade(s, 0.12, min(0.35, seconds * 0.4))


def bell(note):
    t = clock(2.5)
    f = freq(note)
    s = sum(a * np.sin(2 * np.pi * f * m * t) * np.exp(-t / d)
            for m, a, d in ((1, 1.0, 0.7), (2.76, 0.4, 0.3), (5.4, 0.15, 0.12)))
    return fade(s, 0.003, 0.2)


def reverb(track, seconds, wet):
    stereo = []
    for _ in range(2):
        t = clock(seconds)
        impulse = np.convolve(rng.standard_normal(len(t)), np.ones(8) / 8, "same") * np.exp(-t * 6 / seconds)
        impulse /= np.sqrt(np.sum(impulse ** 2))
        tail = np.fft.irfft(np.fft.rfft(track) * np.fft.rfft(impulse, len(track)), len(track))
        stereo.append(track * (1 - wet) + tail * wet)
    return np.stack(stereo, axis=1)


def save(name, stereo, rms_db, ffmpeg):
    stereo *= 10 ** (rms_db / 20) / np.sqrt(np.mean(stereo ** 2))
    stereo = np.clip(stereo, -0.9, 0.9)
    with tempfile.TemporaryDirectory() as folder:
        raw = Path(folder) / "loop.wav"
        with wave.open(str(raw), "wb") as w:
            w.setnchannels(2)
            w.setsampwidth(2)
            w.setframerate(RATE)
            w.writeframes((stereo * 32767).astype("<i2").tobytes())
        subprocess.run([ffmpeg, "-loglevel", "error", "-y", "-i", str(raw), "-c:a", "aac", "-b:a", "96k",
                        "-movflags", "+faststart", str(OUT / f"{name}.m4a")], check=True)


def invite():
    """A slow music-box waltz in D major."""
    beat = 60 / 76
    chords = [(-12, -5, 4), (-15, -8, 0), (-19, -10, -3), (-17, -8, -5),
              (-12, -5, 4), (-8, -1, 4), (-19, -10, -3), (-17, -8, -5)] * 2
    melody = [  # (note, beats), one line per bar; 0 is D4, 12 the D above
        [(16, 2), (19, 1)], [(21, 2), (16, 1)], [(17, 1), (19, 1), (21, 1)], [(19, 3)],
        [(16, 2), (19, 1)], [(23, 2), (21, 1)], [(19, 1), (17, 1), (16, 1)], [(14, 3)],
        [(19, 2), (23, 1)], [(24, 2), (21, 1)], [(23, 1), (21, 1), (19, 1)], [(21, 3)],
        [(19, 2), (16, 1)], [(16, 1), (14, 1), (12, 1)], [(14, 1), (16, 1), (14, 1)], [(12, 3)],
    ]
    track = np.zeros(int(len(melody) * 3 * beat * RATE))
    for bar, (chord, notes) in enumerate(zip(chords, melody)):
        start = bar * 3 * beat
        for note in chord:
            add(track, start, pad(note, 3.6 * beat), 0.07)
        for i, note in enumerate((chord[0] + 12, chord[1] + 12, chord[2] + 12)):
            add(track, start + i * beat, music_box(note), 0.12)
        at = start
        for note, beats in notes:
            add(track, at + rng.uniform(0, 0.012), music_box(note), 0.5)
            at += beats * beat
    return reverb(track, 2.6, 0.32)


def walk():
    """A flute in raga Bhupali over a tanpura drone, with small bells."""
    beat = 1.0
    length = 48
    track = np.zeros(int(length * beat * RATE))
    for cycle in range(length // 4):
        for i, note in enumerate((-5, 0, 0, -12)):  # Pa Sa Sa low Sa
            add(track, (cycle * 4 + i) * beat, tanpura(note), 0.09 if note > -12 else 0.11)
    # (start beat, note, beats): Sa 0, Re 2, Ga 4, Pa 7, Dha 9
    phrases = [
        (2, 0, 1), (3, 2, 1), (4, 4, 3),
        (8, 7, 1.5), (9.5, 4, 0.5), (10, 7, 1), (11, 9, 3),
        (15, 12, 2.5), (17.5, 9, 0.5), (18, 7, 1), (19, 4, 2.5),
        (23, 2, 1), (24, 4, 1), (25, 7, 1), (26, 4, 1), (27, 2, 1), (28, 0, 2.5),
        (32, 4, 1), (33, 7, 1), (34, 9, 1), (35, 12, 3),
        (39, 14, 1), (40, 12, 1), (41, 9, 1), (42, 7, 2),
        (44, 4, 1), (45, 2, 1), (46, 0, 2),
    ]
    previous = 0
    for start, note, beats in phrases:
        add(track, start * beat, flute(note, beats * beat + 0.15, previous), 0.3)
        previous = note
    for i in range(0, length, 4):
        add(track, i * beat, bell(24), 0.035)
        add(track, (i + 2) * beat, bell(31), 0.018)
    return reverb(track, 3.2, 0.35)


if __name__ == "__main__":
    ffmpeg = sys.argv[1] if len(sys.argv) > 1 else "ffmpeg"
    OUT.mkdir(parents=True, exist_ok=True)
    # levels are baked in: iPhones ignore volume set by the page
    save("invite", invite(), -24, ffmpeg)
    save("walk", walk(), -23, ffmpeg)
