"""Blender scene for website renders: the part on a light floor, one sun, a camera framing it.

Reason: Blender reads meshes, not STEP, so the CadQuery solid is tessellated straight into a bpy mesh.
Cycles on the CPU, so it renders headless on any machine. 1 Blender unit = 1 m.
"""

from pathlib import Path
from typing import Final

import bpy

from cad.model.coaster import build_coaster
from cad.render.looks import LOOKS
from sim.config import CoasterParams

MM_TO_M: Final = 0.001
# Reason: 0.05 mm chord error keeps hole edges smooth at website sizes without a huge mesh
TESSELLATION_MM: Final = 0.05
FLOOR_COLOR: Final = (0.93, 0.93, 0.93, 1.0)
# Reason: a dim sky keeps the sun as the key light; a bright one flattens every edge
WORLD_STRENGTH: Final = 0.25
# Reason: camera sits this many part-sizes away, up and to the front-right, a common product angle
CAMERA_OFFSET: Final = (1.1, -1.5, 1.3)


def _part_mesh(params: CoasterParams) -> bpy.types.Object:
    """Tessellate the coaster solid into a Blender object, in metres."""
    shape = build_coaster(params).val()
    verts, tris = shape.tessellate(TESSELLATION_MM)
    mesh = bpy.data.meshes.new("part")
    mesh.from_pydata(
        [(v.x * MM_TO_M, v.y * MM_TO_M, v.z * MM_TO_M) for v in verts], [], tris
    )
    mesh.update()
    obj = bpy.data.objects.new("part", mesh)
    bpy.context.scene.collection.objects.link(obj)
    return obj


def _apply_look(obj: bpy.types.Object, material: str) -> None:
    """Give the object the Principled material for its cfg material."""
    look = LOOKS[material]
    mat = bpy.data.materials.new(material)
    bsdf = mat.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value = look.base_color
    bsdf.inputs["Metallic"].default_value = look.metallic
    bsdf.inputs["Roughness"].default_value = look.roughness
    obj.data.materials.append(mat)


def _floor_and_light(size_m: float) -> None:
    """A floor plane just under z = 0 and one sun."""
    bpy.ops.mesh.primitive_plane_add(size=size_m * 20, location=(0.0, 0.0, -1e-5))
    floor = bpy.context.active_object
    mat = bpy.data.materials.new("floor")
    mat.node_tree.nodes["Principled BSDF"].inputs[
        "Base Color"
    ].default_value = FLOOR_COLOR
    floor.data.materials.append(mat)
    bpy.ops.object.light_add(
        type="SUN", location=(0.0, 0.0, 1.0), rotation=(0.6, 0.2, 0.8)
    )
    bpy.context.active_object.data.energy = 4.0


def _camera(size_m: float) -> None:
    """Camera at CAMERA_OFFSET part-sizes, tracking the part's centre."""
    bpy.ops.object.empty_add(location=(0.0, 0.0, 0.0))
    target = bpy.context.active_object
    bpy.ops.object.camera_add(location=tuple(k * size_m for k in CAMERA_OFFSET))
    camera = bpy.context.active_object
    track = camera.constraints.new(type="TRACK_TO")
    track.target = target
    track.track_axis = "TRACK_NEGATIVE_Z"
    track.up_axis = "UP_Y"
    bpy.context.scene.camera = camera


def render_still(
    params: CoasterParams, path: Path, resolution: tuple[int, int], samples: int
) -> None:
    """Render one PNG of the part in its material.

    Args:
        params: Shape and material from cfg.yml.
        path: Destination .png file.
        resolution: Width and height in pixels.
        samples: Cycles samples per pixel; more is cleaner and slower.
    """
    bpy.ops.wm.read_factory_settings(use_empty=True)
    part = _part_mesh(params)
    _apply_look(part, params.material)
    size_m = max(part.dimensions)
    _floor_and_light(size_m)
    _camera(size_m)

    world = bpy.data.worlds.new("world")
    background = world.node_tree.nodes["Background"]
    background.inputs["Color"].default_value = FLOOR_COLOR
    background.inputs["Strength"].default_value = WORLD_STRENGTH
    scene = bpy.context.scene
    scene.world = world
    scene.render.engine = "CYCLES"
    scene.cycles.device = "CPU"
    scene.cycles.samples = samples
    scene.render.resolution_x, scene.render.resolution_y = resolution
    scene.render.resolution_percentage = 100
    scene.render.filepath = str(path)
    bpy.ops.render.render(write_still=True)
