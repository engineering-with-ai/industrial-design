"""poe render: output/renders/coaster_<material>.png for the website."""

from pathlib import Path
from typing import Final

from cad.render.scene import render_still
from sim.config import load_design

RENDERS_DIR: Final = Path("output/renders")
# Reason: 1600 x 1200 covers a 2x retina image at 800 px wide; 128 samples is clean for a matte scene
RESOLUTION: Final = (1600, 1200)
SAMPLES: Final = 128


def main() -> None:
    """Render the cfg.yml part in its material."""
    params = load_design().coaster
    RENDERS_DIR.mkdir(parents=True, exist_ok=True)
    path = RENDERS_DIR / f"coaster_{params.material}.png"
    render_still(params, path, RESOLUTION, SAMPLES)
    print(f"wrote {path}")


if __name__ == "__main__":
    main()
