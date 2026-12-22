"""poe validate-model: shop gates, solid validity and mass. Exits non-zero on any failure."""

import sys

from uncertainties import ufloat

from cad.model.coaster import build_coaster
from sim.config import load_design
from sim.constants import ureg
from sim.gates import run_gates
from sim.materials import MATERIALS


def validate() -> bool:
    """Print every gate, check the solid is valid, report mass with its band.

    Returns:
        True if every gate passes and the solid is valid.
    """
    params = load_design().coaster
    results = run_gates(params)
    for g in results:
        print(
            f"[{g.name}] designed {g.designed:.2f~P} vs limit {g.limit:.2f~P}: {'PASS' if g.passed else 'FAIL'}"
        )

    shape = build_coaster(params).val()
    valid = shape.isValid()
    print(f"[solid] valid BRep: {'PASS' if valid else 'FAIL'}")

    material = MATERIALS[params.material]
    density = material.density.to(ureg.g / ureg.mm**3).magnitude
    mass_g = ufloat(density, density * material.density_tolerance) * shape.Volume()
    print(f"[mass] {material.name}: {mass_g:.1uS} g")
    return valid and all(g.passed for g in results)


if __name__ == "__main__":
    sys.exit(0 if validate() else 1)
