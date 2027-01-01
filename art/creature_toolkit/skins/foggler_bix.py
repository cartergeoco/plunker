"""What has gathered on Bix: soup on the bow tie, plasters that have been on for weeks, and rust and slime on a pipe that was a drain until yesterday."""
import numpy as np
from character import smoothstep


def paint(skin):
    red, _, blue = skin.rgb.T
    bow = skin.on("bow*", of="Cloth") | skin.on("neck1", "neck2", of="Cloth") & (red > blue + 0.06)
    skin.lay(bow, "#5c4a24", smoothstep(0.10, 0.34, skin.noise(11, 3) * 0.6 + skin.noise(27, 4) * 0.5) * 0.80, 0.7)
    skin.lay(bow, "#8c8a3a", smoothstep(0.26, 0.40, skin.noise(15, 5, (1, 1, 0.5))) * 0.55, 0.7)

    plasters = skin.on("shin.R", "shin.L", "scope*", of="Cloth") & (red > 0.62) & (red - blue < 0.32) & (red - blue > 0.06)
    skin.lay(plasters, "#b08a6a", 0.55, 0.8)
    skin.lay(plasters, "#7a2a20", smoothstep(0.02, 0.30, skin.noise(40, 6)) * 0.65, 0.7)

    pipe = skin.on("scope*", of="Cloth") & (np.ptp(skin.rgb, 1) < 0.16)
    skin.lay(pipe, "#7a4526", smoothstep(0.08, 0.34, skin.noise(18, 7, (1, 1, 0.45)) * 0.7 + skin.noise(50, 8) * 0.4) * 0.80)
    skin.lay(pipe, "#66722c", smoothstep(0.24, 0.42, skin.noise(13, 9, (1, 1, 0.35))) * 0.6)
