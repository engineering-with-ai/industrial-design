"""Design inputs loaded from cfg.yml.

No defaults on purpose: a null entry raises a validation error, so nothing
gets built on a value nobody chose.
"""

from pathlib import Path
from typing import Final

import pint
import yaml
from pydantic import BaseModel, ConfigDict, field_validator

from sim.constants import ureg

CFG_PATH: Final = Path("cfg.yml")


class CoasterParams(BaseModel):
    """The part's shape and material. Lengths are pint Quantities."""

    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    material: str  # key into sim/materials.py MATERIALS
    thickness: pint.Quantity  # must be a stock thickness for the material
    side: pint.Quantity
    corner_radius: pint.Quantity
    hole_diameter: pint.Quantity
    hole_count: int
    hole_circle_diameter: pint.Quantity

    @field_validator("*", mode="before")
    @classmethod
    def _parse_quantity_string(cls, value: object) -> object:
        """Parse strings like '2.0 mm' or '0.250 in' via pint. Other values pass to the type check."""
        if isinstance(value, str) and value.split()[-1] in {"mm", "in"}:
            return ureg.Quantity(value)
        return value


class Design(BaseModel):
    """Everything cfg.yml holds. prototype_signoff stays None until the owner signs off."""

    model_config = ConfigDict(frozen=True)

    coaster: CoasterParams
    prototype_signoff: str | None


def load_design(path: Path = CFG_PATH) -> Design:
    """Read cfg.yml.

    Args:
        path: YAML file with a `coaster:` mapping and a `prototype_signoff:` entry.

    Returns:
        Validated Design.

    Raises:
        pydantic.ValidationError: if any coaster field is null or missing.
    """
    return Design(**yaml.safe_load(path.read_text()))
