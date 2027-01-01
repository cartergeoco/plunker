"""The coat of Captain Leeward: one dark, wet petrol, so that the yellow face stands in front of it. The cloth of the toolkit has strokes in two greens,
which make an army jacket of it. Seventy years of wind have drawn the salt out into streaks, and something green grows on the hem."""
import numpy as np
from character import smoothstep


def paint(skin):
    red, green, blue = skin.rgb.T
    coat = skin.on("*", of="Cloth") & (green - red > 0.05) & (np.abs(green - blue) < 0.14)
    skin.lay(coat, "#225254", 0.88, 0.22)
    skin.lay(coat, "#0e2930", smoothstep(-0.10, 0.45, skin.noise(3.2, 1)) * 0.60, 0.5)
    salt = skin.noise(26, 2, (0.14, 1, 1)) + 0.4 * skin.noise(5, 3)
    skin.lay(coat, "#8fa79a", smoothstep(0.16, 0.44, salt) * 0.34, 0.4)
    algae = skin.noise(7, 4, (0.5, 1, 1)) + 0.35 * skin.noise(24, 5)
    skin.lay(coat, "#66702c", smoothstep(0.22, 0.46, algae) * 0.45, 0.5)
