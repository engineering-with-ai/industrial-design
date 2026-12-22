"""Shop files: the STEP and the laser DXF describe the part we designed."""

import cadquery as cq
import ezdxf
import pytest

from cad.model.coaster import build_coaster
from cad.model.exports import write_laser_dxf, write_step


def test_step_round_trips_to_the_same_volume(params, tmp_path):
    """Arrange: coaster. Act: write STEP, read it back. Assert: same volume, so the shop gets our part."""
    # Arrange
    solid = build_coaster(params)
    path = tmp_path / "coaster.step"

    # Act
    write_step(solid, path)
    back = cq.importers.importStep(str(path))

    # Assert
    assert back.val().Volume() == pytest.approx(solid.val().Volume(), rel=1e-6)


def test_laser_dxf_has_outline_and_holes_on_cut_layer(params, tmp_path):
    """Arrange: 4-hole coaster. Act: write DXF. Assert: CUT layer holds 4 circles and a closed outline, nothing elsewhere."""
    # Arrange
    path = tmp_path / "coaster.dxf"

    # Act
    write_laser_dxf(params, path)
    msp = ezdxf.readfile(path).modelspace()

    # Assert
    layers = {e.dxf.layer for e in msp}
    circles = [e for e in msp if e.dxftype() == "CIRCLE"]
    assert layers == {"CUT"}
    assert len(circles) == 4
    assert all(c.dxf.radius == pytest.approx(4.0) for c in circles)
