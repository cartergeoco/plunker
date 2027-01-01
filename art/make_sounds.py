"""Makes the sounds of the player out of recordings in art/source/player_sounds, which are all in the public domain.

Run: plunk sounds                 all of them
     plunk sounds step_wood jump  only these, with all their variations

Each sound has several variations, so that running does not sound like a machine. They are cut to start right at the hit,
brought to the same loudness, and softened: less hiss at the top, a little weight at the bottom.
"""
import sys
import wave
from pathlib import Path

import numpy as np
import soundfile

RATE = 44100
ART = Path(__file__).resolve().parent
SOURCE = ART / "source" / "player_sounds"
OUT = ART.parent / "assets" / "audio" / "player"

# Who recorded what is in docs/CREDITS.md. The numbers are those of freesound.org.
SNEAKERS = 170501
SNEAKER_JUMPS = 170504
WOOD = 464519
METAL = 834029
METAL_HEAVY = 698697
SHOE_SLIDING = 461321
SHOE_SCUFFS = 210278
JACKET_WHOOSH = 495390
JACKET = 555307
HANDS = 802602

STEP_LEVEL = 0.09
LAND_LEVEL = 0.16

dice = np.random.default_rng(11)
_recordings = {}


# ---------------------------------------------------------------- helpers

def recording(number):
    """The whole recording in mono."""
    if number not in _recordings:
        sound, rate = soundfile.read(SOURCE / f"{number}.mp3", always_2d=True)
        _recordings[number] = resample(sound.mean(axis=1), rate / RATE)
    return _recordings[number]


def resample(sound, speed):
    """Plays it faster, which makes it shorter and higher."""
    count = int(round(len(sound) / speed))
    spectrum = np.fft.rfft(sound)
    fitted = np.zeros(count // 2 + 1, dtype=complex)
    keep = min(len(spectrum), len(fitted))
    fitted[:keep] = spectrum[:keep]
    return np.fft.irfft(fitted, count) * count / len(sound)


def band(sound, low, high):
    """Keeps what is between two frequencies, with soft shoulders."""
    f = np.fft.rfftfreq(len(sound), 1 / RATE)
    spectrum = np.fft.rfft(sound)
    spectrum *= 1 / np.sqrt(1 + (low / np.maximum(f, 1e-3)) ** 6) / np.sqrt(1 + (f / high) ** 4)
    return np.fft.irfft(spectrum, len(sound))


def envelope(sound, seconds):
    """How loud it is from moment to moment."""
    width = max(1, int(seconds * RATE))
    return np.sqrt(np.maximum(np.convolve(sound ** 2, np.ones(width) / width, "same"), 1e-16))


def shaped(sound, rise, fall):
    """Fades in and out without a click."""
    sound = sound.copy()
    first, last = int(rise * RATE), int(fall * RATE)
    sound[:first] *= np.sin(np.linspace(0, np.pi / 2, first)) ** 2
    sound[-last:] *= np.cos(np.linspace(0, np.pi / 2, last)) ** 2
    return sound


def hit(number, near, seconds, low=60, high=8000, main=0.12):
    """Cuts out the hit nearest to a moment. It starts 2 ms before the sound does, so that it answers at once.
    With a higher main, quiet touches before the real hit are left out."""
    whole = recording(number)
    begin = max(0, int((near - 0.06) * RATE))
    window = band(whole[begin:begin + int((seconds + 0.3) * RATE)], low, high)
    loud = envelope(window, 0.002)
    search = loud[:int(0.2 * RATE)]
    start = int(np.argmax(search > search.max() * main))
    start = max(0, start - int(0.002 * RATE))
    return shaped(window[start:start + int(seconds * RATE)], 0.0015, seconds * 0.45)


def softened(sound, amount=0.45):
    """Takes the click out of a hit and leaves the body of it, as a softer sole would."""
    loud = envelope(sound, 0.004)
    gain = (loud / loud.max() + 0.02) ** -amount
    return shaped(sound * gain, 0.0015, len(sound) / RATE * 0.5)


def piece(number, begin, end, low=150, high=9000, speed=1.0):
    """Cuts out a longer rustle or scrape."""
    whole = recording(number)
    part = resample(band(whole[int(begin * RATE):int(end * RATE)], low, high), speed)
    return shaped(part, len(part) / RATE * 0.12, len(part) / RATE * 0.45)


def thump(start, end, fall, seconds=0.25):
    """The weight of the body, which microphones close to the shoe leave out."""
    t = np.arange(int(seconds * RATE)) / RATE
    tone = np.sin(2 * np.pi * np.cumsum(end + (start - end) * np.exp(-t * 30)) / RATE)
    return shaped(tone * np.exp(-t / fall), 0.004, seconds * 0.3)


def level(sound, loudness):
    """Brings it to a loudness: that of its loudest 50 ms, as the ear hears it, which cares little about the bass."""
    heard = envelope(band(sound, 250, 9000), 0.05).max()
    return sound * loudness / heard


def mix(*layers):
    """Layers are pairs of the second they start at and the sound."""
    whole = np.zeros(max(int(at * RATE) + len(sound) for at, sound in layers))
    for at, sound in layers:
        start = int(at * RATE)
        whole[start:start + len(sound)] += sound
    return whole


def rounded(sound, ceiling=0.85):
    """Peaks are pressed down softly instead of being cut off."""
    knee = ceiling * 0.6
    size = np.abs(sound)
    over = size > knee
    pressed = knee + (ceiling - knee) * np.tanh((size - knee) / (ceiling - knee))
    return np.where(over, np.sign(sound) * pressed, sound)


def save(name, sound):
    data = (rounded(sound) * 32767).astype("<i2")
    with wave.open(str(OUT / f"{name}.wav"), "wb") as file:
        file.setnchannels(1)
        file.setsampwidth(2)
        file.setframerate(RATE)
        file.writeframes(data.tobytes())


# ----------------------------------------------------------------- sounds

def steps(number, moments, seconds, low, high, weight, main=0.12):
    for near in moments:
        foot = level(softened(hit(number, near, seconds, low, high, main)), STEP_LEVEL)
        body = thump(dice.uniform(125, 145), 70, 0.03, 0.14) * weight
        yield level(mix((0, foot), (0.002, body)), STEP_LEVEL)


def step_hard():
    return steps(SNEAKERS, (0.97, 1.70, 2.44, 3.53, 4.65, 5.76, 7.62, 12.17), 0.2, 90, 4200, 0.12)


def step_wood():
    return steps(WOOD, (0.53, 2.90, 4.12, 5.32, 6.53, 9.92, 12.19, 13.41), 0.22, 90, 5500, 0.06, main=0.6)


def step_metal():
    return steps(METAL, (0.59, 1.10, 1.61, 2.19, 2.69, 3.27, 3.76, 5.00), 0.28, 100, 4800, 0.08)


def landing(feet, weight, whoosh):
    """Both feet, never at exactly the same time, then the clothes that keep falling."""
    return level(mix((0, feet), (0.003, thump(120, 48, 0.07, 0.3) * weight), (0.03, whoosh)), LAND_LEVEL)


def rustle(i, loudness):
    spans = ((2.80, 3.40), (4.02, 4.55), (5.10, 5.65))
    return level(piece(JACKET_WHOOSH, *spans[i % 3], low=220, high=7000), loudness)


def land_hard():
    for i, (first, second) in enumerate(((0.67, 2.16), (2.16, 0.67), (0.67, 0.67))):
        feet = mix((0, level(softened(hit(SNEAKER_JUMPS, first, 0.34, 70, 5000)), 0.2)),
                   (0.018 + 0.007 * i, resample(level(hit(SNEAKER_JUMPS, second, 0.3, 55, 5000), 0.09), 0.92 + 0.06 * i)))
        yield landing(feet, 0.3, rustle(i, 0.035))


def land_wood():
    for i, (first, second) in enumerate(((4.12, 9.92), (13.41, 4.12), (9.92, 13.41))):
        feet = mix((0, resample(level(softened(hit(WOOD, first, 0.34, 80, 5500, 0.6), 0.3), 0.2), 0.86)),
                   (0.024, level(hit(WOOD, second, 0.3, 80, 5000, 0.6), 0.1)))
        yield landing(feet, 0.3, rustle(i, 0.035))


def land_metal():
    for i, near in enumerate((3.00, 4.53, 9.02)):
        feet = mix((0, level(softened(hit(METAL_HEAVY, near, 0.6, 110, 5000), 0.25), 0.2)),
                   (0.022, level(hit(METAL, (1.10, 3.76, 5.00)[i], 0.25, 90, 5000), 0.08)))
        yield landing(feet, 0.2, rustle(i, 0.035))


def jump():
    """The shoe pushes off, the jacket follows."""
    for i, scuff in enumerate((0.36, 1.82, 0.36)):
        push = resample(level(hit(SNEAKER_JUMPS, scuff, 0.16, 200, 6500), 0.07), 1.0 + 0.08 * i)
        yield mix((0, push), (0.002, thump(150, 80, 0.035, 0.16) * 0.14), (0.0, rustle(i, 0.075)))


def crouch():
    for begin, end in ((0.28, 0.80), (3.55, 3.98), (5.98, 6.55)):
        yield level(piece(JACKET, begin, end, low=200, high=6500, speed=1.35), 0.06)


def stand():
    for begin, end in ((1.92, 2.40), (4.70, 5.05), (13.02, 13.60)):
        yield level(piece(JACKET, begin, end, low=260, high=7500, speed=1.55), 0.055)


def slide_start():
    for i, (begin, end) in enumerate(((1.52, 1.83), (2.47, 2.81))):
        scuff = level(piece(SHOE_SCUFFS, begin, end, low=250, high=5500), 0.13)
        yield mix((0, level(softened(hit(SNEAKERS, (2.44, 5.76)[i], 0.18, 90, 4200)), 0.1)), (0.0, thump(130, 60, 0.06, 0.25) * 0.24),
                  (0.0, scuff), (0.03, rustle(i, 0.06)))


def dodge():
    for i, (begin, end) in enumerate(((0.02, 0.50), (1.45, 1.95), (6.22, 6.75))):
        air = level(piece(JACKET_WHOOSH, begin, end, low=260, high=8000, speed=1.3), 0.15)
        push = level(softened(hit(SNEAKERS, (3.53, 7.62, 12.17)[i], 0.16, 90, 4200)), 0.08)
        yield mix((0, push), (0.0, thump(140, 75, 0.04, 0.18) * 0.16), (0.0, air))


def climb():
    """One hand, the other hand, and the clothes while the body is pulled up."""
    for i, (first, second) in enumerate(((9.80, 16.75), (19.22, 10.78), (16.75, 19.97))):
        begin = (14.30, 15.10, 16.00)[i]
        pull = level(piece(JACKET, begin, begin + 0.62, low=200, high=6500, speed=1.2), 0.05)
        yield mix((0, level(softened(hit(HANDS, first, 0.16, 110, 4500), 0.3), 0.11)), (0.055 + 0.012 * i, level(softened(hit(HANDS, second, 0.15, 110, 4000), 0.3), 0.08)),
                  (0.0, thump(110, 65, 0.04, 0.16) * 0.12), (0.05, pull))


def slide_loop():
    """A sole on the floor without beginning or end: short grains from the even parts of the recording, laid in a ring."""
    seconds, grain = 3.0, 0.5
    count, size = int(seconds * RATE), int(grain * RATE)
    whole = band(recording(SHOE_SLIDING), 170, 4800)
    whole = whole / envelope(whole, 0.1)
    window = np.sin(np.linspace(0, np.pi, size, endpoint=False))
    ring = np.zeros(count)
    for at in range(0, count, size // 2):
        first, last = ((3.35, 4.80), (5.25, 6.20))[dice.integers(2)]
        begin = int(dice.uniform(first, last - grain) * RATE)
        np.add.at(ring, (at + np.arange(size)) % count, whole[begin:begin + size] * window)
    yield level(np.tanh(ring / 2.5), 0.1)


SOUNDS = (step_hard, step_wood, step_metal, land_hard, land_wood, land_metal, jump, crouch, stand, slide_start, slide_loop, dodge, climb)


def main():
    wanted = set(sys.argv[1:])
    unknown = wanted - {make.__name__ for make in SOUNDS}
    if unknown:
        sys.exit(f"There is no sound called {', '.join(sorted(unknown))}. There are: {', '.join(m.__name__ for m in SOUNDS)}")
    OUT.mkdir(parents=True, exist_ok=True)
    for make in SOUNDS:
        # Drawn for all, so that a sound comes out the same when it is made alone.
        variations = list(make())
        if wanted and make.__name__ not in wanted:
            continue
        for i, sound in enumerate(variations):
            save(make.__name__ if len(variations) == 1 else f"{make.__name__}_{i + 1}", sound)
        print(f"{make.__name__}: {len(variations)}")


if __name__ == "__main__":
    main()
