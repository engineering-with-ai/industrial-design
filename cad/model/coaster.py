"""Parametric coaster: a rounded square plate with a ring of holes.

The outline is a 2D sketch first and a solid second, so the laser DXF and the STEP come from one shape.
"""

import math

import cadquery as cq

from sim.config import CoasterParams
from sim.constants import ureg


def build_outline(params: CoasterParams) -> cq.Sketch:
    """Flat outline in the XY plane, centred on the origin: the rounded square minus the holes.

    Args:
        params: Shape inputs from cfg.yml.

    Returns:
        CadQuery Sketch of the cut profile.
    """
    side = params.side.to(ureg.mm).magnitude
    radius = params.corner_radius.to(ureg.mm).magnitude
    ring = params.hole_circle_diameter.to(ureg.mm).magnitude / 2.0
    hole_r = params.hole_diameter.to(ureg.mm).magnitude / 2.0
    n = params.hole_count
    centres = [
        (ring * math.cos(2 * math.pi * i / n), ring * math.sin(2 * math.pi * i / n))
        for i in range(n)
    ]
    return (
        cq.Sketch()
        .rect(side, side)
        .vertices()
        .fillet(radius)
        .reset()
        .push(centres)
        .circle(hole_r, mode="s")
    )


def build_coaster(params: CoasterParams) -> cq.Workplane:
    """Extrude the outline to the stock thickness. Bottom face sits on z = 0.

    Args:
        params: Shape inputs from cfg.yml.

    Returns:
        CadQuery Workplane holding one solid.
    """
    t = params.thickness.to(ureg.mm).magnitude
    return cq.Workplane("XY").placeSketch(build_outline(params)).extrude(t)
