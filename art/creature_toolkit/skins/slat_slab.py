"""What life did to Slab: eyes that have not slept since the Crack opened, bruises where the great arm bends, and a vest that tells what he had for lunch."""
import math

import numpy as np
from character import smoothstep


def paint(skin):
    eyes(skin)
    arm(skin)
    vest(skin)


def eyes(skin):
    white, far, turn = eye(skin, "eye.R")                                 # the large one: sore
    skin.lay(white, "#c9503f", smoothstep(24, 80, far) * 0.62, 0.9)
    skin.lay(white, "#8e0f1a", veins(far, turn, 17, 5) * 0.95, 0.5)
    white, far, turn = eye(skin, "eye.L")                                 # the small one: yellow, and nobody at home
    skin.lay(white, "#cdb845", smoothstep(16, 26, far) * 0.80, 0.9)
    skin.lay(white, "#a8a98c", smoothstep(25, 15, far) * 0.62, 0.9)
    skin.lay(white, "#7c5a1e", veins(far, turn, 9, 8, 0.04) * 0.8, 0.5)
    white, far, turn = eye(skin, "eye.X")
    skin.lay(white, "#a01622", veins(far, turn, 11, 3, 0.05) * 0.85, 0.5)


def eye(skin, name):
    """Its points, how many degrees each of them is away from where it looks, and on which side."""
    head, tail = np.array(skin.bones[name].head, "f4"), np.array(skin.bones[name].tail, "f4")
    ahead = (tail - head) / np.linalg.norm(tail - head)
    aside = np.cross(ahead, (0, 0, 1))
    aside /= np.linalg.norm(aside)
    way = skin.where - head
    way /= np.maximum(np.linalg.norm(way, axis=1), 1e-6)[:, None]
    return skin.on(name, of="Eye"), np.degrees(np.arccos(np.clip(way @ ahead, -1, 1))), np.arctan2(way @ np.cross(aside, ahead), way @ aside)


def veins(far, turn, count, seed, wide=0.055):
    """Burst ones, that come from behind and end near the iris."""
    rng, red = np.random.default_rng(seed), np.zeros(len(far), "f4")
    for k in range(count):
        at, swing, end = math.tau * (k + rng.uniform(-0.35, 0.35)) / count, rng.uniform(0.08, 0.22, 2), rng.uniform(24, 46)
        way = at + swing[0] * np.sin(far * 0.14 + k) + swing[1] * np.sin(far * 0.06 + 2 * k)
        off = np.abs((turn - way + math.pi) % math.tau - math.pi) * np.sin(np.radians(np.clip(far, 5, 175)))
        thick = wide * smoothstep(end, end + 45, far) + 0.010
        red = np.maximum(red, smoothstep(thick, thick * 0.35, off) * smoothstep(end, end + 8, far))
    return red


def arm(skin):
    """Bruises with a yellow rim at the joints, and veins like ropes."""
    red, green, blue = skin.rgb.T
    teal = skin.on("upperarm.L", "forearm.L", "hand.L", "flap.L", of="Skin") & (green > red + 0.02) & (blue > red - 0.02)
    sore = np.zeros(len(skin.rgb), "f4")
    for joint, r in (("upperarm.L", 0.19), ("forearm.L", 0.16), ("hand.L", 0.13)):
        sore = np.maximum(sore, np.exp(-(skin.away(skin.bones[joint].head) / r) ** 2))
    sore = sore * (0.85 + 0.9 * skin.noise(9, 11)) + 0.25 * skin.noise(22, 12)
    skin.lay(teal, "#a7a03c", smoothstep(0.20, 0.38, sore) * 0.55, 0.85)
    skin.lay(teal, "#5a2c78", smoothstep(0.36, 0.72, sore) * 0.80, 0.85)
    skin.lay(teal, "#2e1440", smoothstep(0.70, 1.05, sore) * 0.55, 0.85)
    rope = np.abs(skin.noise(7.5, 14, (1, 1, 0.55)) + 0.35 * skin.noise(19, 15))
    skin.lay(teal, "#47206a", smoothstep(0.050, 0.016, rope) * smoothstep(-0.15, 0.15, skin.noise(4, 16)) * 0.85, 0.8)


def vest(skin):
    """Sweat, lunch, and below the mouth what he dribbles."""
    grey = skin.on("chest", "belly", "spine", "hips", "hump", "flap.R", "flap.L", of="Cloth") & (skin.rgb.min(1) > 0.30) & (np.ptp(skin.rgb, 1) < 0.24)
    skin.lay(grey, "#b39a4a", smoothstep(-0.05, 0.38, skin.noise(6, 21) + 0.3 * skin.noise(17, 22)) * 0.62, 0.85)
    skin.lay(grey, "#6b4a22", smoothstep(0.24, 0.50, skin.noise(9, 23, (1, 1, 0.6)) + 0.35 * skin.noise(30, 24)) * 0.72, 0.8)
    runs = smoothstep(0.10, 0.36, skin.noise(19, 25, (1, 1, 0.20)) + 0.55 * skin.noise(34, 26, (1, 1, 0.45)) + 0.25 * skin.noise(8, 27))
    below = smoothstep(0.90, 0.72, skin.where[:, 2]) * smoothstep(0.12, -0.06, skin.where[:, 0])
    skin.lay(grey, "#8d9a44", runs * below * 0.60, 0.85)
