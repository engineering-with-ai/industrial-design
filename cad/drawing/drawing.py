"""Shop drawing: top view, side view, dimensions and one note, as DXF, rendered to SVG.

Reason: a flat part needs only two views, and ezdxf (already used for the laser DXF) draws real
DIMENSION entities headless. A 3D part needs more views; add them from the solid when a part needs them.
"""

import subprocess
from pathlib import Path
from typing import Final

from cadquery.occ_impl.exporters.dxf import DxfDocument
from ezdxf.addons.drawing import Frontend, RenderContext, layout, svg
from ezdxf.addons.drawing.config import BackgroundPolicy, ColorPolicy, Configuration
from ezdxf.document import Drawing

from cad.model.coaster import build_coaster
from sim.config import CoasterParams
from sim.constants import ureg
from sim.dfm import process_for
from sim.materials import MATERIALS

DXF_VERSION: Final = "R2010"
VIEW_GAP_MM: Final = 25.0  # top view to side view
DIM_OFFSET_MM: Final = 12.0  # part edge to dimension line
# Reason: ISO 3098 lettering, 3.5 mm is the common size for A4/A3 shop drawings
TEXT_MM: Final = 3.5
# Reason: ezdxf's EZDXF styles assume 1 unit = 1 m and print cm (dimlfac 100). We draw in mm and print mm,
# so every size here is in mm and the factor is 1. dimzin 8 drops trailing zeros: 100.00 -> 100.
DIM_STYLE: Final = {
    "dimlfac": 1.0,
    "dimtxt": TEXT_MM,
    "dimasz": 2.5,
    "dimexo": 1.0,
    "dimexe": 2.0,
    "dimgap": 1.0,
    "dimdec": 2,
    "dimzin": 8,
}


def _dim(override: dict[str, float]) -> dict:
    """Common dimension kwargs: style override and the DIM layer."""
    return {"override": DIM_STYLE | override, "dxfattribs": {"layer": "DIM"}}


def build_drawing(params: CoasterParams) -> Drawing:
    """Build the drawing from the solid and cfg params.

    Args:
        params: Shape and material from cfg.yml.

    Returns:
        ezdxf document with VIEW, CENTER, DIM and NOTE layers.
    """
    s = params.side.to(ureg.mm).magnitude
    r = params.corner_radius.to(ureg.mm).magnitude
    t = params.thickness.to(ureg.mm).magnitude
    d = params.hole_diameter.to(ureg.mm).magnitude
    ring = params.hole_circle_diameter.to(ureg.mm).magnitude / 2.0

    face = build_coaster(params).faces("<Z").val()
    dxf = (
        DxfDocument(dxfversion=DXF_VERSION, setup=True)
        .add_layer("VIEW")
        .add_layer("CENTER", linetype="CENTER")
        .add_layer("DIM", color=1)
        .add_layer("NOTE")
        .add_shape(face, "VIEW")
    )
    msp = dxf.document.modelspace()

    # Side view below the top view: a flat plate seen edge-on is a side x thickness rectangle
    y_top = -s / 2 - VIEW_GAP_MM
    y_bot = y_top - t
    corners = [(-s / 2, y_bot), (s / 2, y_bot), (s / 2, y_top), (-s / 2, y_top)]
    msp.add_lwpolyline(corners, close=True, dxfattribs={"layer": "VIEW"})
    msp.add_circle((0, 0), ring, dxfattribs={"layer": "CENTER"})

    msp.add_linear_dim(
        base=(0, s / 2 + DIM_OFFSET_MM),
        p1=(-s / 2, s / 2),
        p2=(s / 2, s / 2),
        **_dim({}),
    ).render()
    msp.add_linear_dim(
        base=(s / 2 + DIM_OFFSET_MM, y_top),
        p1=(s / 2, y_bot),
        p2=(s / 2, y_top),
        angle=90,
        **_dim({}),
    ).render()
    msp.add_radius_dim(
        center=(s / 2 - r, s / 2 - r), radius=r, angle=45, **_dim({})
    ).render()
    msp.add_diameter_dim(center=(ring, 0), radius=d / 2, angle=45, **_dim({})).render()
    msp.add_diameter_dim(
        center=(0, 0), radius=ring, angle=180 + 360 / params.hole_count / 2, **_dim({})
    ).render()

    material = MATERIALS[params.material]
    t_in = params.thickness.to(ureg.inch).magnitude
    process = process_for(params.material, params.thickness)
    note = (
        f"{params.hole_count} x %%c{d:g} THRU, EQUALLY SPACED   "
        f"{material.name.upper()}, {t_in:.3f} IN STOCK, {process.replace('_', ' ').upper()}"
    )
    msp.add_text(note, height=TEXT_MM, dxfattribs={"layer": "NOTE"}).set_placement(
        (-s / 2, y_bot - 3 * TEXT_MM)
    )
    return dxf.document


def svg_string(doc: Drawing) -> str:
    """Render the drawing to SVG text, black lines on white, page sized to the content plus a margin.

    Args:
        doc: ezdxf document from build_drawing.

    Returns:
        SVG document as a string.
    """
    backend = svg.SVGBackend()
    config = Configuration(
        background_policy=BackgroundPolicy.WHITE, color_policy=ColorPolicy.BLACK
    )
    Frontend(RenderContext(doc), backend, config=config).draw_layout(doc.modelspace())
    return backend.get_string(
        layout.Page(0, 0, layout.Units.mm, margins=layout.Margins.all(10))
    )


def write_svg(doc: Drawing, path: Path) -> None:
    """Write the drawing as SVG, for the web.

    Args:
        doc: ezdxf document from build_drawing.
        path: Destination .svg file.
    """
    path.write_text(svg_string(doc), encoding="utf8")


def write_pdf(doc: Drawing, path: Path) -> None:
    """Write the drawing as PDF, for the shop. rsvg-convert (librsvg) turns the SVG into PDF.

    Args:
        doc: ezdxf document from build_drawing.
        path: Destination .pdf file.
    """
    subprocess.run(
        ["rsvg-convert", "--format", "pdf", "--output", str(path)],
        input=svg_string(doc).encode(),
        check=True,
    )
