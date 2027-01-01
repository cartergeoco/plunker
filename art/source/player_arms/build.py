"""The player's arms as the player sees them. The origin is the eye, and the arms point to -Y."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "toolkit"))
from worker import *

kit.reset()

WRIST = Vector((-0.20, -0.44, -0.24))

arm = arm_clay()
glove, glove_parts = glove_pieces(arm, 2600)
sleeve, sleeve_parts = sleeve_pieces(arm, 1900)
right = skin_piece(arm, "Skin", 5200, under=[(glove, 0.004), (sleeve, 0.004)]) + glove_parts + sleeve_parts
for piece in right:
    piece.move(WRIST)
pieces = right + [p.mirrored(p.name + "Left") for p in right]

elbow, shoulder = WRIST + Vector((0, 0.26, 0)), WRIST + Vector((0, 0.52, 0.03))
bones = {"root": Bone((0, 0, 0), (0, 0, 0.1), carries=False),
         "upperarm.R": Bone(shoulder, elbow, "root", 0.06, soft=0.05),
         "forearm.R": Bone(elbow, WRIST, "upperarm.R", 0.05, soft=0.05),
         **hand_bones(".R", "forearm.R", WRIST)}
mirror_bones(bones)


def arm_pose(pose, side, wrist, roll, pitch=0.0, yaw=0.0, elbow_out=0.5, **fingers):
    """wrist: where it is, for the right arm. roll lifts the thumb, pitch the fingertips, yaw turns the hand inwards.
    The left arm mirrors all of it."""
    way = 1 if side == ".R" else -1
    pose.reach("upperarm" + side, "forearm" + side, (way * wrist[0], wrist[1], wrist[2]), (-way * elbow_out, 0.2, -1))
    pose.bend("forearm" + side, 0, twist=way * roll * 0.55)
    pose.aim("hand" + side, x=-pitch, y=-way * roll, z=way * yaw)
    curl(pose, side, **fingers)


def idle(pose, t):
    breath = wave(t, 4)
    for side, late in ((".R", 0.0), (".L", 0.13)):
        sway = wave(t, 4, late)
        arm_pose(pose, side, (-0.245 + 0.002 * sway, -0.47, -0.260 + 0.005 * breath), 20 + 2 * sway, 16 + 2 * sway, 16,
                 amount=0.22 + 0.025 * sway, thumb=0.12, spread=0.6, lead=0.14)


def walk(pose, t):
    for side, late in ((".R", 0.0), (".L", 0.5)):
        swing = wave(t, 1, late)
        arm_pose(pose, side, (-0.245 + 0.012 * swing, -0.455 - 0.05 * swing, -0.265 + 0.016 * swing + 0.006 * wave(t, 0.5, 0.1)),
                 30 + 6 * swing, 12 + 7 * swing, 16, amount=0.32 + 0.04 * swing, thumb=0.2, spread=0.35, lead=0.14)


def sprint(pose, t):
    for side, late in ((".R", 0.0), (".L", 0.5)):
        swing = wave(t, 1, late)
        arm_pose(pose, side, (-0.215 + 0.045 * swing, -0.40 - 0.13 * swing, -0.235 + 0.075 * swing), 72, 24 + 22 * swing, 20,
                 elbow_out=0.7, amount=0.74, thumb=0.7, spread=0.0, lead=0.08)


def crouch(pose, t):
    for side, late in ((".R", 0.0), (".L", 0.2)):
        sway = wave(t, 4, late)
        arm_pose(pose, side, (-0.20, -0.43, -0.215 + 0.004 * sway), 26, 18 + 2 * sway, 22, elbow_out=0.9,
                 amount=0.20 + 0.02 * sway, thumb=0.1, spread=0.7, lead=0.08)


def air(pose, t):
    for side, late in ((".R", 0.0), (".L", 0.37)):
        sway = wave(t, 1.2, late)
        arm_pose(pose, side, (-0.30 + 0.006 * sway, -0.45, -0.185 + 0.012 * sway), 16 + 3 * sway, 24 + 4 * sway, -6, elbow_out=0.9,
                 amount=0.13 + 0.03 * sway, thumb=0.0, spread=1.2, lead=0.1)


def fidget(pose, t):
    """Looks at the back of the right glove, makes a fist twice, and goes back."""
    up = ease(t, 0.1, 0.8) * (1 - ease(t, 3.1, 3.9))
    fist = max(ease(t, 1.0, 1.25) * (1 - ease(t, 1.45, 1.75)), ease(t, 1.9, 2.1) * (1 - ease(t, 2.45, 2.85)))
    mix = lambda a, b: a + (b - a) * up
    arm_pose(pose, ".R", (mix(-0.245, -0.07), mix(-0.47, -0.40), mix(-0.260, -0.165)), mix(20, 12), mix(16, 58), mix(16, 30),
             elbow_out=mix(0.5, 1.4), amount=mix(0.22, 0.12) + fist * 0.85, thumb=mix(0.12, 0.05) + fist * 0.9,
             spread=mix(0.6, 0.8) * (1 - fist), lead=0.14 * (1 - fist))
    arm_pose(pose, ".L", (-0.245, -0.47, -0.260 - 0.02 * up), 20, 16, 16, amount=0.22, thumb=0.12, spread=0.6, lead=0.14)


clips = {"idle": Clip(4, idle), "walk": Clip(1, walk), "sprint": Clip(1, sprint), "crouch": Clip(4, crouch), "air": Clip(1.2, air),
         "fidget": Clip(4, fidget, loop=False)}

o = WRIST
views = [((0.25, 0.75, 1.0), o, 0.62), ((0, -0.35, 1), o + Vector((0, -0.13, 0)), 0.30), ((0.9, -0.6, 0.7), o + Vector((0.01, -0.12, 0)), 0.32),
         ((-1, 0, 0.5), o + Vector((0, 0.12, 0)), 0.5), ((0.4, -0.3, -1), o + Vector((0, -0.1, 0)), 0.34),
         ((0.3, -1, 0.5), o + Vector((0, -0.12, 0)), 0.30)]
front, low = (0, 1, 0.55), Vector((0, -0.46, -0.2))
pose_views = [("idle", 0, (front, low, 0.75)), ("walk", 0.25, (front, low, 0.75)), ("sprint", 0.25, (front, low, 0.75)),
              ("air", 0.3, (front, low, 0.75)), ("fidget", 1.3, (front, low, 0.75)), ("fidget", 1.8, ((0.5, -1, 0.5), low, 0.75))]
finish_character("player_arms", pieces, bones, clips, 2048, reach=0.003, max_tris=46000, views=views, pose_views=pose_views)
