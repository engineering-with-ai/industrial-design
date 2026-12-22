"""The owner's gate: no shop files until someone has held the printed prototype and signed off."""

import pytest

from cad.model.fab import write_fab
from sim.config import Design


def test_fab_refuses_without_signoff(params, tmp_path):
    """Arrange: signoff null. Act / Assert: refused, and nothing written."""
    # Arrange
    design = Design(coaster=params, prototype_signoff=None)

    # Act / Assert
    with pytest.raises(PermissionError, match="prototype_signoff"):
        write_fab(design, tmp_path)
    assert list(tmp_path.iterdir()) == []


def test_fab_writes_shop_files_after_signoff(params, tmp_path):
    """Arrange: signed off. Act: fab. Assert: STEP, laser DXF and drawing PDF are written."""
    # Arrange
    design = Design(coaster=params, prototype_signoff="2026-12-22 test")

    # Act
    write_fab(design, tmp_path)

    # Assert
    assert {p.name for p in tmp_path.iterdir()} == {
        "coaster.step",
        "coaster.dxf",
        "coaster_drawing.pdf",
    }
