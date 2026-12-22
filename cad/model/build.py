"""poe build: cad/coaster.step to inspect, output/prototype/coaster.stl for the owner's print."""

from pathlib import Path
from typing import Final

from cad.model.coaster import build_coaster
from cad.model.exports import write_step, write_stl
from sim.config import load_design

STEP_PATH: Final = Path("cad/coaster.step")
PROTOTYPE_DIR: Final = Path("output/prototype")


def main() -> None:
    """Build the solid from cfg.yml and write the inspection STEP and the prototype STL."""
    solid = build_coaster(load_design().coaster)
    PROTOTYPE_DIR.mkdir(parents=True, exist_ok=True)
    write_step(solid, STEP_PATH)
    write_stl(solid, PROTOTYPE_DIR / "coaster.stl")
    print(f"wrote {STEP_PATH} and {PROTOTYPE_DIR}/coaster.stl")


if __name__ == "__main__":
    main()
