"""Materials the shop sells, with sourced stock, rules and density.

Shop: SendCutSend. Values copied by hand on purpose: this repo must stand alone.
Each value names its page. Where two pages of the shop disagree, the stricter rule wins.
"""

from typing import Final

import pint
from pydantic import BaseModel, ConfigDict

from sim.constants import ureg


class Material(BaseModel):
    """One shop material. Stock maps thickness in inches to the shop's process for it."""

    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    name: str
    stock_in: dict[float, str]
    density: pint.Quantity
    density_tolerance: float  # fraction, +/-
    hole_ratio: float | None  # material page's own min hole, x thickness, if it has one
    edge_ratio: float | None  # material page's min hole-to-edge distance, x thickness


ALUMINUM_6061: Final = Material(
    name="6061-T6 aluminum",
    # Reason: https://sendcutsend.com/materials/6061-aluminum/ lists these 12, "Laser cut";
    # https://sendcutsend.com/materials/min-max/ gives "Fiber Laser" for every 6061 row.
    stock_in={
        t: "fiber_laser"
        for t in (
            0.040,
            0.063,
            0.080,
            0.100,
            0.125,
            0.187,
            0.250,
            0.313,
            0.375,
            0.500,
            0.625,
            0.750,
        )
    },
    # Reason: 2.7 g/cc "AA; Typical", Aerospace Metals 6061-T4 sheet
    # (aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T4-6061-T451.pdf). Assumes temper doesn't change density.
    density=2.70 * ureg.g / ureg.cm**3,
    density_tolerance=0.01,
    # Reason: 6061 page, "Design holes no smaller than material thickness." Stricter than the 50% laser rule.
    hole_ratio=1.0,
    # Reason: 6061 page, "Keep holes and cutouts 1.5-2x material thickness away from edges" (dash and x in ASCII). Low end.
    edge_ratio=1.5,
)

BALTIC_BIRCH: Final = Material(
    name="Baltic birch plywood",
    # Reason: https://sendcutsend.com/materials/baltic-birch-plywood/ thickness table:
    # .125" and .250" "Laser cut", .354" and .472" "CNC routed".
    stock_in={0.125: "laser", 0.250: "laser", 0.354: "cnc_router", 0.472: "cnc_router"},
    # Reason: European birch 660 (564-670) kg/m3 at 12% MC, WUR wood sheet
    # (wur.nl/upload_mm/d/5/1/e12efea4-976c-49c7-932e-63a8c756f51e_betpubf.pdf). Solid wood; plywood glue lines not counted.
    density=660 * ureg.kg / ureg.m**3,
    # Reason: covers the WUR low end (564 kg/m3 is -15%)
    density_tolerance=0.15,
    hole_ratio=None,  # birch page gives no hole rule
    edge_ratio=None,  # birch page gives no edge rule
)

MATERIALS: Final[dict[str, Material]] = {
    "aluminum_6061": ALUMINUM_6061,
    "baltic_birch": BALTIC_BIRCH,
}

# Reason: https://sendcutsend.com/guidelines/sheet-cutting/ "Laser Cutting | At least 50% of material thickness"
LASER_HOLE_RATIO: Final = 0.5
# Reason: SendCutSend composite, plastic and wood guide: 0.125" bit, "minimum hole size of .125"".
# Unverified: read from a search summary of the page, not the page itself.
ROUTER_MIN_HOLE: Final = 0.125 * ureg.inch
