"""Config gate: nothing gets built on a value nobody chose."""

from pathlib import Path

import pydantic
import pytest

from sim.config import load_design
from sim.constants import ureg


def test_quantity_strings_parse_to_mm(tmp_path: Path):
    """Arrange: inch thickness in cfg. Act: load. Assert: pint converts it, 0.250 in = 6.35 mm."""
    # Arrange
    cfg = tmp_path / "cfg.yml"
    cfg.write_text(Path("cfg.yml").read_text())

    # Act
    design = load_design(cfg)

    # Assert
    assert design.coaster.thickness.to(ureg.mm).magnitude == pytest.approx(6.35)


def test_null_material_is_refused(tmp_path: Path):
    """Arrange: material null. Act: load. Assert: validation error, not a default."""
    # Arrange
    cfg = tmp_path / "cfg.yml"
    cfg.write_text(
        Path("cfg.yml").read_text().replace("material: aluminum_6061", "material: null")
    )

    # Act / Assert
    with pytest.raises(pydantic.ValidationError):
        load_design(cfg)
