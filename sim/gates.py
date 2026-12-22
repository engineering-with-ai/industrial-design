"""Design gates: stock thickness, minimum hole, hole-to-edge distance.

Each gate compares a designed value with the shop's limit. A non-stock thickness raises
in process_for before any gate runs, so the other gates never see a thickness the shop can't supply.
"""

import pint
from pydantic import BaseModel, ConfigDict

from sim.config import CoasterParams
from sim.constants import ureg
from sim.dfm import min_edge_distance, min_hole, process_for


class GateResult(BaseModel):
    """One gate: what we designed, the shop's limit, and whether designed >= limit."""

    model_config = ConfigDict(arbitrary_types_allowed=True, frozen=True)

    name: str
    designed: pint.Quantity
    limit: pint.Quantity
    passed: bool


def _gate(name: str, designed: pint.Quantity, limit: pint.Quantity) -> GateResult:
    """Pass when designed >= limit, compared in mm."""
    d, lim = designed.to(ureg.mm), limit.to(ureg.mm)
    return GateResult(
        name=name, designed=d, limit=lim, passed=d.magnitude >= lim.magnitude
    )


def edge_distance(params: CoasterParams) -> pint.Quantity:
    """Closest hole edge to the part edge.

    Reason: a hole at angle a sits side/2 - ring*cos(a) - d/2 from the nearest straight edge, smallest
    at a = 0, so side/2 - ring - d/2 bounds every hole. Valid while the holes stay clear of the corner arcs.
    """
    return params.side / 2 - params.hole_circle_diameter / 2 - params.hole_diameter / 2


def run_gates(params: CoasterParams) -> list[GateResult]:
    """Run every gate against the design.

    Args:
        params: Shape and material from cfg.yml.

    Returns:
        One GateResult per gate.

    Raises:
        ValueError: thickness isn't stock for the material.
    """
    process_for(params.material, params.thickness)
    return [
        _gate(
            "min_hole",
            params.hole_diameter,
            min_hole(params.material, params.thickness),
        ),
        _gate(
            "edge_distance",
            edge_distance(params),
            min_edge_distance(params.material, params.thickness),
        ),
    ]
