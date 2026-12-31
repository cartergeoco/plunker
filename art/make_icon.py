"""Renders the icon of the game out of its own models. Run it with Blender after changing the bucket or the apple:

  blender --background --factory-startup --python art/make_icon.py
"""
import math
from pathlib import Path

import bpy
from mathutils import Vector

ROOT = Path(__file__).resolve().parent.parent
MODELS = ROOT / "assets" / "models"
SIZE = 512


def place(name, location, scale=1.0, turn=(0.0, 0.0, 0.0)):
    bpy.ops.import_scene.gltf(filepath=str(MODELS / f"{name}.glb"))
    new = list(bpy.context.selected_objects)
    holder = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(holder)
    for thing in new:
        if thing.parent is None:
            thing.parent = holder
    holder.location, holder.rotation_euler, holder.scale = location, turn, (scale,) * 3
    bpy.context.view_layer.update()
    corners = [thing.matrix_world @ Vector(c) for thing in new if thing.type == "MESH" for c in thing.bound_box]
    return [min(c[i] for c in corners) for i in range(3)], [max(c[i] for c in corners) for i in range(3)]


def glow(name, color):
    """A flat colour that no light or shadow touches."""
    made = bpy.data.materials.new(name)
    made.use_nodes = True
    nodes, links = made.node_tree.nodes, made.node_tree.links
    surface = nodes.new("ShaderNodeEmission")
    surface.inputs["Color"].default_value = (*color, 1.0)
    links.new(surface.outputs[0], nodes["Material Output"].inputs["Surface"])
    return made


def light(kind, energy, turn, color=(1, 1, 1), angle=0.2):
    data = bpy.data.lights.new(kind, "SUN")
    data.energy, data.color, data.angle = energy, color, angle
    thing = bpy.data.objects.new(kind, data)
    thing.rotation_euler = [math.radians(a) for a in turn]
    bpy.context.collection.objects.link(thing)


bpy.ops.wm.read_factory_settings(use_empty=True)
low, high = place("bucket", (0, 0, 0))
width, height = high[0] - low[0], high[2] - low[2]
print("bucket", low, high)
print("apple", *place("apple", (0.05 * width, -0.08 * width, high[2] + 0.18 * height), 1.9, (0.25, 0.35, 0.4)))

scene = bpy.context.scene
view = Vector((0.35, -1.0, 0.62)).normalized()
aim = Vector((0, 0, low[2] + 0.72 * height))
eye = bpy.data.objects.new("eye", bpy.data.cameras.new("eye"))
eye.data.type = "ORTHO"
eye.data.ortho_scale = 1.45 * width
eye.location = aim + view * 10
eye.rotation_euler = (-view).to_track_quat("-Z", "Y").to_euler()
bpy.context.collection.objects.link(eye)
scene.camera = eye

# The tile behind: a square with round corners that faces the camera, as systems do not round icons by themselves.
bpy.ops.mesh.primitive_plane_add(size=eye.data.ortho_scale * 0.94, location=aim - view * 5, rotation=eye.rotation_euler)
tile = bpy.context.object
corners = tile.modifiers.new("round", "BEVEL")
corners.affect, corners.width, corners.segments = "VERTICES", eye.data.ortho_scale * 0.2, 24
tile.data.materials.append(glow("tile", (0.045, 0.27, 0.30)))
tile.visible_shadow = False

light("key", 4.0, (48, 0, 35), (1.0, 0.93, 0.8))
light("rim", 2.0, (-60, 0, 20), (0.7, 0.9, 1.0))
scene.world = bpy.data.worlds.new("sky")
scene.world.use_nodes = True
scene.world.node_tree.nodes["Background"].inputs[0].default_value = (0.75, 0.85, 1.0, 1.0)
scene.world.node_tree.nodes["Background"].inputs[1].default_value = 0.7
scene.render.engine = "CYCLES"
scene.cycles.samples = 128
scene.render.film_transparent = True
scene.view_settings.view_transform = "Standard"
scene.render.resolution_x = scene.render.resolution_y = SIZE
scene.render.image_settings.color_mode = "RGBA"
scene.render.filepath = str(ROOT / "assets" / "icon.png")
bpy.ops.render.render(write_still=True)
