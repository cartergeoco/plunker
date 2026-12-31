"""Makes every sound of the game out of arithmetic, so that nothing needs a licence.

Run: plunk sounds             all of them
     plunk sounds splash quack  only these
"""
import sys
import wave
from pathlib import Path

import numpy as np
import soundfile

RATE = 44100
OUT = Path(__file__).resolve().parent.parent / "assets" / "audio"
dice = np.random.default_rng(5)
wanted = set(sys.argv[1:])
made = set()


def time(seconds):
    return np.arange(int(seconds * RATE)) / RATE


def noise(seconds, low, high):
    """Noise between two frequencies, with soft shoulders."""
    count = int(seconds * RATE)
    spectrum = np.fft.rfft(dice.standard_normal(count))
    f = np.fft.rfftfreq(count, 1 / RATE)
    spectrum *= 1 / np.sqrt(1 + (low / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / high) ** 6)
    sound = np.fft.irfft(spectrum, count)
    return sound / np.abs(sound).max()


def sweep(seconds, start, end, bend=8.0):
    """A sine that slides from one pitch to another."""
    t = time(seconds)
    return np.sin(2 * np.pi * np.cumsum(end + (start - end) * np.exp(-t * bend)) / RATE)


def fade(sound, fall, rise=0.002):
    t = np.arange(len(sound)) / RATE
    return sound * np.exp(-t / fall) * np.minimum(1, t / rise)


def lay(whole, sound, at, gain=1.0):
    start = int(at * RATE)
    part = sound[:max(0, len(whole) - start)]
    whole[start:start + len(part)] += part * gain


def lay_round(whole, sound, at, gain=1.0):
    """Like lay, but what sticks out behind the end comes in again at the start, for loops."""
    index = (int(at * RATE) + np.arange(len(sound))) % len(whole)
    np.add.at(whole, index, sound * gain)


def pluck(pitch, seconds=1.6, bright=0.5):
    """A thumb piano: a few inharmonic partials that die at their own speed."""
    t = time(seconds)
    sound = sum(level * np.sin(2 * np.pi * pitch * ratio * t) * np.exp(-t * decay)
                for ratio, level, decay in ((1, 1, 3.2), (2.01, 0.22 * bright, 6), (5.4, 0.2 * bright, 18), (8.9, 0.08 * bright, 30)))
    return sound * np.minimum(1, t / 0.003)


def close(sound, peak):
    """Ends in silence, at this loudness."""
    tail = min(len(sound) // 4, int(0.03 * RATE))
    sound = sound.copy()
    sound[-tail:] *= np.linspace(1, 0, tail)
    return sound / np.abs(sound).max() * peak


def save(name, sound, ogg=False):
    if wanted and name not in wanted:
        return
    made.add(name)
    OUT.mkdir(parents=True, exist_ok=True)
    data = (np.clip(sound, -1, 1) * 32767).astype("<i2")
    channels = 1 if data.ndim == 1 else data.shape[1]
    if ogg:
        # soundfile brings its own encoder. The ffmpeg of Homebrew has none for Vorbis, the only Ogg that Godot plays.
        with soundfile.SoundFile(OUT / f"{name}.ogg", "w", RATE, channels, "VORBIS", format="OGG", compression_level=0.6) as file:
            for start in range(0, len(data), RATE):  # in pieces, because the encoder crashes on long sounds in one go
                file.write(data[start:start + RATE])
        return
    with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
        file.setnchannels(channels)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(data.tobytes())


def note(step):
    """Steps above A3."""
    return 220 * 2 ** (step / 12)


def shots():
    thump = np.zeros(int(0.6 * RATE))
    lay(thump, fade(sweep(0.5, 210, 62, 22), 0.1), 0, 1.0)
    lay(thump, fade(noise(0.4, 250, 1500), 0.045), 0, 0.55)
    lay(thump, fade(noise(0.5, 900, 5000), 0.1, 0.02), 0.01, 0.16)
    lay(thump, fade(np.sin(2 * np.pi * 415 * time(0.2)), 0.03), 0.004, 0.25)
    save("launch", close(thump, 0.8))

    # Water in a wooden bucket: a short drop, a bubble that slides upwards and the ring of the staves.
    plunk = np.zeros(int(0.7 * RATE))
    lay(plunk, fade(sweep(0.4, 240, 520, 14), 0.075), 0.012, 1.0)
    lay(plunk, fade(sweep(0.3, 480, 900, 18), 0.035), 0.05, 0.4)
    lay(plunk, fade(np.sin(2 * np.pi * 330 * time(0.4)), 0.08), 0, 0.5)
    lay(plunk, fade(noise(0.2, 300, 2400), 0.018), 0, 0.5)
    save("plunk", close(plunk, 0.85))

    clonk = np.zeros(int(0.4 * RATE))
    for pitch, level, fall in ((390, 1, 0.05), (655, 0.6, 0.035), (1130, 0.35, 0.02), (1720, 0.2, 0.012)):
        lay(clonk, fade(np.sin(2 * np.pi * pitch * time(0.35)), fall, 0.0008), 0, level)
    lay(clonk, fade(noise(0.1, 700, 4000), 0.007), 0, 0.5)
    save("clonk", close(clonk, 0.7))

    splash = np.zeros(int(1.1 * RATE))
    lay(splash, fade(noise(1.0, 500, 5200), 0.16, 0.008), 0, 0.8)
    lay(splash, fade(noise(0.6, 120, 700), 0.09, 0.004), 0, 0.8)
    for _ in range(16):
        lay(splash, fade(sweep(0.09, *dice.uniform((500, 900), (900, 1900)), 20), 0.018), dice.uniform(0.08, 0.7), dice.uniform(0.05, 0.2))
    save("splash", close(splash, 0.6))

    thud = np.zeros(int(0.35 * RATE))
    lay(thud, fade(sweep(0.3, 130, 60, 20), 0.06), 0)
    lay(thud, fade(noise(0.25, 200, 1400), 0.03), 0, 0.5)
    save("thud", close(thud, 0.6))

    quack = np.zeros(int(0.62 * RATE))
    for at, seconds, high in ((0, 0.19, 320), (0.27, 0.27, 285)):
        t = time(seconds)
        pitch = high * (1 + 0.16 * np.sin(np.pi * t / seconds)) * (1 - 0.18 * t / seconds)
        phase = 2 * np.pi * np.cumsum(pitch) / RATE
        voice = sum(np.sin(k * phase) * (np.exp(-((k * high - 1250) / 520) ** 2) + 0.6 * np.exp(-((k * high - 2500) / 600) ** 2) + 0.1)
                    for k in range(1, 14))
        voice *= (1 + 0.35 * np.sin(2 * np.pi * 62 * t)) * np.sin(np.pi * np.minimum(1, t / seconds)) ** 0.4
        lay(quack, voice, at)
    save("quack", close(quack, 0.6))

    gurgle = np.zeros(int(1.3 * RATE))
    for i in range(26):
        at = 1.05 * (i / 26) ** 0.8
        start = dice.uniform(180, 420) * (1 + at * 0.7)
        lay(gurgle, fade(sweep(0.12, start, start * 1.9, 16), 0.03), at, dice.uniform(0.35, 1) * (1.1 - at * 0.7))
    lay(gurgle, fade(noise(1.2, 150, 900), 0.4, 0.05), 0, 0.25)
    save("gurgle", close(gurgle, 0.6))

    for name, steps, gap in (("gold", (12, 16, 19, 24, 28), 0.055), ("full", (7, 12, 16), 0.07), ("start", (0, 7, 12), 0.11),
                             ("streak", (19,), 0.1), ("lost", (3, -2), 0.12)):
        sound = np.zeros(int((gap * len(steps) + 1.3) * RATE))
        for i, step in enumerate(steps):
            lay(sound, pluck(note(step), 1.3, 0.8), gap * i, 0.8)
        save(name, close(sound, 0.55))
    ending = np.zeros(int(3.2 * RATE))
    for at, step in ((0, 0), (0.14, 4), (0.28, 7), (0.42, 12), (0.72, 9), (0.86, 12), (1.0, 16), (1.0, 7), (1.0, 0), (1.0, 24)):
        lay(ending, pluck(note(step), 2.0, 0.7), at, 0.6)
    save("over", close(ending, 0.7))
    save("tick", close(fade(np.sin(2 * np.pi * 980 * time(0.12)), 0.014, 0.001), 0.4))
    save("click", close(fade(np.sin(2 * np.pi * 620 * time(0.1)) + 0.4 * noise(0.1, 800, 4000), 0.012, 0.001), 0.4))


def pond():
    seconds = 20
    t = time(seconds)
    whole = np.zeros((len(t), 2))
    for side in (0, 1):
        # The spectrum of the noise repeats with the length of the loop, and so do the swells.
        breeze = noise(seconds, 180, 700) * (0.6 + 0.4 * np.sin(2 * np.pi * (2 * t / seconds + 0.3 * side)))
        lap = noise(seconds, 350, 1500) * (0.5 + 0.5 * np.sin(2 * np.pi * (9 * t / seconds + 0.2 * side))) ** 3
        whole[:, side] = breeze * 0.16 + lap * 0.14
    for _ in range(46):
        at, start, left = dice.uniform(0, seconds), dice.uniform(300, 700), dice.uniform(0.2, 0.8)
        drop = fade(sweep(0.1, start, start * 1.7, 18), 0.022)
        lay_round(whole[:, 0], drop, at, 0.07 * left)
        lay_round(whole[:, 1], drop, at, 0.07 * (1 - left))
    for at, base, left, calls in ((2.2, 3300, 0.8, 4), (7.1, 4100, 0.25, 6), (11.6, 3000, 0.6, 3), (15.8, 3900, 0.15, 5), (18.1, 3300, 0.8, 3)):
        for i in range(calls):
            chirp = sweep(0.11, base * 1.25, base * dice.uniform(0.85, 1.0), 26) * np.sin(np.pi * np.linspace(0, 1, int(0.11 * RATE))) ** 2
            lay_round(whole[:, 0], chirp, at + i * 0.17, 0.05 * left)
            lay_round(whole[:, 1], chirp, at + i * 0.17, 0.05 * (1 - left))
    save("pond", whole / np.abs(whole).max() * 0.4, ogg=True)


def music():
    beat = 60 / 104 / 2
    chords = [(0, 7, 12, 16), (-3, 4, 12, 16), (5, 9, 12, 17), (7, 11, 14, 19)] * 2
    chords[6:] = [(5, 9, 14, 17), (7, 11, 14, 17)]
    tune = [16, None, 19, None, 21, 19, 16, None, 12, None, 16, None, 19, 16, 14, None, 17, None, 21, None, 24, 21, 17, None, 19, None, 17, 14, 11,
            None, 14, None, 16, None, 19, None, 24, None, 23, 19, 21, None, 19, None, 16, 12, 14, None, 17, 21, None, 17, 14, None, 17, None, 19, None,
            None, 14, 11, None, None, None]
    whole = np.zeros((int(beat * 8 * len(chords) * RATE), 2))
    for bar, chord in enumerate(chords):
        for i, voice in enumerate((0, 2, 1, 3, 2, 1, 3, 2)):
            sound = pluck(note(chord[voice] - (12 if voice == 0 else 0)), 1.5, 0.35)
            at = (bar * 8 + i) * beat + dice.uniform(0, 0.008)
            lay_round(whole[:, 0], sound, at, 0.2)
            lay_round(whole[:, 1], sound, at, 0.13)
        for i in range(8):
            step = tune[bar * 8 + i]
            if step is not None:
                sound = pluck(note(step + 12), 1.4, 0.7)
                at = (bar * 8 + i) * beat + dice.uniform(0, 0.01)
                lay_round(whole[:, 0], sound, at, 0.13)
                lay_round(whole[:, 1], sound, at, 0.21)
            if i % 2:
                brush = fade(noise(0.09, 3500, 9000), 0.02)
                lay_round(whole[:, i // 2 % 2], brush, (bar * 8 + i) * beat, 0.035)
    save("music", whole / np.abs(whole).max() * 0.5, ogg=True)


if __name__ == "__main__":
    shots()
    pond()
    music()
    print(f"Made {', '.join(sorted(made)) or 'nothing'} in {OUT}")
    if wanted - made:
        sys.exit(f"There is no sound called {', '.join(sorted(wanted - made))}")
