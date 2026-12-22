"""Shop rules for the chosen material and thickness: process, minimum hole, edge distance."""

import pint

from sim.constants import ureg
from sim.materials import LASER_HOLE_RATIO, MATERIALS, ROUTER_MIN_HOLE

# Reason: the shop lists stock to 3 decimals in inches, so match at half a thousandth
STOCK_MATCH_IN = 0.0005


def process_for(material: str, thickness: pint.Quantity) -> str:
    """Shop process for a stock thickness.

    Args:
        material: Key into MATERIALS.
        thickness: Sheet thickness, pint length.

    Returns:
        Process name, e.g. "fiber_laser" or "cnc_router".

    Raises:
        KeyError: unknown material.
        ValueError: the shop doesn't stock this thickness. Never rounded to the nearest stock.
    """
    stock = MATERIALS[material].stock_in
    t_in = thickness.to(ureg.inch).magnitude
    for stock_in, process in stock.items():
        if abs(stock_in - t_in) <= STOCK_MATCH_IN:
            return process
    raise ValueError(
        f"{t_in:.3f} in is not a stock thickness for {material}: {sorted(stock)}"
    )


def min_hole(material: str, thickness: pint.Quantity) -> pint.Quantity:
    """Smallest hole or cutout the shop makes in this stock: the stricter of the process and material rules.

    Args:
        material: Key into MATERIALS.
        thickness: Sheet thickness, pint length. Must be stock.

    Returns:
        Minimum hole diameter, pint length in mm.
    """
    process = process_for(material, thickness)
    by_process = (
        ROUTER_MIN_HOLE if process == "cnc_router" else LASER_HOLE_RATIO * thickness
    )
    ratio = MATERIALS[material].hole_ratio
    by_material = ratio * thickness if ratio is not None else 0 * ureg.mm
    return max(by_process.to(ureg.mm), by_material.to(ureg.mm))


def min_edge_distance(material: str, thickness: pint.Quantity) -> pint.Quantity:
    """Smallest distance from a hole's edge to the part's edge. Zero where the shop gives no rule.

    Args:
        material: Key into MATERIALS.
        thickness: Sheet thickness, pint length.

    Returns:
        Minimum edge distance, pint length in mm.
    """
    ratio = MATERIALS[material].edge_ratio
    return (ratio * thickness).to(ureg.mm) if ratio is not None else 0 * ureg.mm
