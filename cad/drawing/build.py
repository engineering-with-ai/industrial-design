"""poe drawing: output/drawings/coaster_drawing.{dxf,svg,pdf}. The SVG is for the web, the PDF for shops."""

from pathlib import Path
from typing import Final

from cad.drawing.drawing import build_drawing, write_pdf, write_svg
from sim.config import load_design

DRAWINGS_DIR: Final = Path("output/drawings")


def main() -> None:
    """Build the drawing from cfg.yml and write it three ways."""
    DRAWINGS_DIR.mkdir(parents=True, exist_ok=True)
    doc = build_drawing(load_design().coaster)
    doc.saveas(DRAWINGS_DIR / "coaster_drawing.dxf")
    write_svg(doc, DRAWINGS_DIR / "coaster_drawing.svg")
    write_pdf(doc, DRAWINGS_DIR / "coaster_drawing.pdf")
    print(f"wrote {DRAWINGS_DIR}/coaster_drawing.dxf, .svg, .pdf")


if __name__ == "__main__":
    main()
