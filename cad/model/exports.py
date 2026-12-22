"""Shop file writers: STEP for 3D shops, STL for the owner's prototype print, DXF for laser cutting.

All three come from build_coaster's one solid, so they can't drift apart.
"""

from pathlib import Path
from typing import Final

import cadquery as cq
from cadquery.occ_impl.exporters.dxf import DxfDocument

from cad.model.coaster import build_coaster
from sim.config import CoasterParams

# Reason: the laser reads one layer; anything else in the file is noise to the shop
CUT_LAYER: Final = "CUT"
# Reason: R2010 is the widest-supported version in cutting software (mechanical-packaging uses it too)
DXF_VERSION: Final = "R2010"


def write_step(solid: cq.Workplane, path: Path) -> None:
    """Write the solid as STEP (mm).

    Args:
        solid: Workplane holding the part.
        path: Destination .step file.
    """
    solid.export(str(path))


def write_stl(solid: cq.Workplane, path: Path) -> None:
    """Write the solid as STL for a prototype print.

    Args:
        solid: Workplane holding the part.
        path: Destination .stl file.
    """
    solid.export(str(path))


def write_laser_dxf(params: CoasterParams, path: Path) -> None:
    """Write the cut profile (outline and holes) on the CUT layer, mm, true circles kept as circles.

    Args:
        params: Shape inputs from cfg.yml.
        path: Destination .dxf file.
    """
    # Reason: the bottom face of the solid is the cut profile; the plate is flat so "<Z" is unambiguous
    face = build_coaster(params).faces("<Z").val()
    dxf = (
        DxfDocument(dxfversion=DXF_VERSION)
        .add_layer(CUT_LAYER)
        .add_shape(face, CUT_LAYER)
    )
    dxf.document.saveas(path)
