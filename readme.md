# [industrial-design] (DRAFT)

Does it look and feel right, can a shop make it, does it show well?

Demo: a parametric coaster, a rounded square plate with a ring of holes, in 6061 aluminum or Baltic birch plywood. The material is a setting. Shop rules are SendCutSend's, sourced page by page.

## Workflow

```
cfg.yml (shape, material) ─► CadQuery solid ─► cad/coaster.step            (inspect in FreeCAD)
                                            ├► output/prototype/coaster.stl (owner prints it)
                                            ├► drawing: DXF + SVG + PDF     (ezdxf dimensions)
                                            └► render: PNG                  (Blender, Cycles CPU)

            ┌─────────────────────────────────────────────────────────────┐
            │  OWNER: print it, hold it, write prototype_signoff in cfg   │
            └─────────────────────────────────────────────────────────────┘

poe fab ─► gates pass? signed off? ─► output/fab/: STEP, laser DXF, drawing PDF
```

## Inputs

- **Design choices** (`cfg.yml`): material, stock thickness, size, corner radius, holes. `null` until chosen; every command refuses to run on null.
- **Shop rules and materials** (`sim/materials.py`): stock thicknesses and process per thickness, hole and edge rules, density with tolerance. Each value names its page; the stricter page wins.
- **Looks** (`cad/render/looks.py`): render colours and roughness. Choices tuned by eye, not sourced.
- **Sign-off** (`cfg.yml` `prototype_signoff`): written by hand by the owner after holding the print.

## Commands

```bash
uv sync
uv run poe checks          # black + ruff
uv run poe sim             # 19 tests
uv run poe validate-model  # gates, solid validity, mass
uv run poe build           # STEP + prototype STL
uv run poe drawing         # dimensioned drawing
uv run poe render          # website PNG
uv run poe fab             # shop files, refused until signed off
```

## Nominal result (cfg.yml as committed)

| Gate | Designed | Limit |
|---|---|---|
| Stock | 0.250 in 6061, fiber laser | in the shop's list |
| Min hole | 8.00 mm | 6.35 mm (1 x thickness, 6061 page) |
| Edge distance | 16.00 mm | 9.52 mm (1.5 x thickness) |
| Mass | 164 +/- 2 g | — |

## Status

| Piece | State |
|---|---|
| Config gate, shop rules, design gates | done, tested |
| Solid vs hand-calc volume, bbox | done, tested |
| STEP round trip, laser DXF on CUT | done, tested |
| Dimensioned drawing (DXF, SVG, PDF) | done, tested, checked by eye |
| Render | done, tested, checked by eye |
| Sign-off gate on fab | done, tested |
| Inside-corner rule (router, mill) | not needed by the demo; in CLAUDE.md for parts that have inside corners |
| Router min hole (.125") | **unverified**: read from a search summary, not the page |

## Sources

- SendCutSend 6061 aluminum: https://sendcutsend.com/materials/6061-aluminum/
- SendCutSend min/max chart (process per stock): https://sendcutsend.com/materials/min-max/
- SendCutSend Baltic birch plywood: https://sendcutsend.com/materials/baltic-birch-plywood/
- SendCutSend sheet-cutting guide (laser hole rule): https://sendcutsend.com/guidelines/sheet-cutting/
- SendCutSend CNC machining guide (inside radius): https://sendcutsend.com/guidelines/cnc-machining/
- 6061 density: Aerospace Metals 6061-T4 sheet, https://www.aerospacemetals.com/wp-content/uploads/2023/06/Aluminum-6061-T4-6061-T451.pdf
- Birch density: WUR wood sheet, https://wur.nl/upload_mm/d/5/1/e12efea4-976c-49c7-932e-63a8c756f51e_betpubf.pdf
