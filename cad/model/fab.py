"""Shop files (poe fab): STEP, laser DXF and drawing PDF, written only after the owner's sign-off.

Reason: looks and feel are a human call. The owner prints the prototype from output/prototype/,
holds it, and records the sign-off in cfg.yml. Until then nothing a shop could cut leaves this repo.
"""

import sys
from pathlib import Path
from typing import Final

from cad.drawing.drawing import build_drawing, write_pdf
from cad.model.coaster import build_coaster
from cad.model.exports import write_laser_dxf, write_step
from sim.config import Design, load_design
from sim.gates import run_gates

FAB_DIR: Final = Path("output/fab")


def write_fab(design: Design, out_dir: Path) -> None:
    """Write the shop files for a signed-off design that passes every gate.

    Args:
        design: Everything cfg.yml holds.
        out_dir: Destination folder; must exist.

    Raises:
        PermissionError: prototype_signoff is null.
        ValueError: a design gate fails.
    """
    if design.prototype_signoff is None:
        raise PermissionError(
            "prototype_signoff is null: print and hold the prototype first"
        )
    failed = [g for g in run_gates(design.coaster) if not g.passed]
    if failed:
        raise ValueError(f"design gates failed: {failed}")
    params = design.coaster
    write_step(build_coaster(params), out_dir / "coaster.step")
    write_laser_dxf(params, out_dir / "coaster.dxf")
    write_pdf(build_drawing(params), out_dir / "coaster_drawing.pdf")


def main() -> int:
    """Write output/fab/ from cfg.yml. Exits non-zero, with the reason, when refused."""
    FAB_DIR.mkdir(parents=True, exist_ok=True)
    try:
        write_fab(load_design(), FAB_DIR)
    except (PermissionError, ValueError) as refused:
        print(f"fab refused: {refused}")
        return 1
    print(f"wrote {FAB_DIR}/coaster.step, coaster.dxf, coaster_drawing.pdf")
    return 0


if __name__ == "__main__":
    sys.exit(main())
