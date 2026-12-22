## Core Directive

Push back, expose my ideas weak spots, don't tell me I'm right unless I'm objectively right.

## Methodologies

### Implementation Methodology
When presented with a request YOU MUST:
1. Use context7 mcp server or websearch tool to get the latest related documentation. Understand the API deeply and all of its nuances and options
2. Use TDD Approach: Derive the expected value in `theory.ipynb` first, then write the sim assertion in `run.py` that fails, then build the model until it passes
3. Start with the simplest hand calc — back-of-envelope before simulation
4. See the assertion fail against the notebook's expected value
5. Make the smallest change to the model
6. Check if `uv run poe checks` and `uv run poe cover` pass
7. Repeat steps 5-6 until the assertion passes
8. You MUST NOT move on until assertions pass

### Debugging Methodology

#### Phase I: Information Gathering
1. Understand the error
2. Read the relevant source code: try local `.venv`
3. Look at any relevant github issues for the library

#### Phase II: Testing Hypothesis
4. Develop a hypothesis that resolves the root cause of the problem. Must only chase root cause possible solutions. Think hard to decide if its root cause or NOT.
5. Add debug logs to determine hypothesis
6. If not successful, YOU MUST clean up any artifact or code attempts in this debug cycle. Then repeat steps 1-5

#### Phase III: Weigh Tradeoffs
7. If successful and fix is straightforward. Apply fix
8. If not straightforward, weigh the tradeoffs and provide a recommendation


## Units & Dimensional Analysis — Non-Negotiable

Bare floats are the `Any` of engineering. Every physical value MUST have a pint unit.

- **No bare floats for physical quantities.** `velocity = 3.5` is NEVER ALLOWED. `velocity = 3.5 * ureg.m / ureg.s` is correct.
- **No manual unit conversions.** Let pint `.to()` handle all conversions. Manual conversion factors are the equivalent of `# type: ignore` — they bypass the guardrail.
- **No `float` annotations for physical quantities.** Use `pint.Quantity` in type hints.
  - NOT: `def calc_force(mass: float, accel: float) -> float:`
  - CORRECT: `def calc_force(mass: Quantity, accel: Quantity) -> Quantity:`
- **Use domain-conventional units, not SI base units everywhere.** kA not A for fault current, bar not Pa for hydraulic pressure, AWG not m² for wire gauge. Let pint handle the conversion to SI when computation requires it.


## Uncertainty & Precision

- **No results without uncertainty.** If you can't state the error band, the result is incomplete. Use the `uncertainties` library to propagate error through calculations.
- **No false precision.** If your input is +/-5%, your output cannot have 7 significant figures. Report results to the number of significant figures justified by your inputs.
- **Never round intermediate results.** Carry full precision through the calculation chain. Round only in the final reporting cell.


## Constants & Physical Parameters

Every constant needs a name, a unit, and a source. A magic `0.85` in engineering could be a safety factor, a derating, an efficiency, or a power factor — getting it wrong can mean a fire.

- **All physical constants at module level in SCREAMING_SNAKE_CASE** with `Final` annotation, pint unit, and source comment
  ```python
  FUSE_DERATING: Final = 0.80 * ureg.dimensionless  # UL 248 Table 1
  GRAVITY: Final = 9.80665 * ureg.m / ureg.s**2  # ISO 80000-3
  ```
- **No inline physical constants.** Never write `force = mass * 9.81`. Define it once, name it, source it.
- **Standards references must include edition, table, and clause.** "Per IEEE 1547" is meaningless. "Per IEEE 1547-2018 Table 1, Category III" is a reference.


## Assumptions

AI silently assumes ideal conditions — zero wire resistance, no temperature derating, negligible contact resistance, lossless transmission. Every one of these is an engineering `Any`.

- **Every assumption must be stated explicitly** in the notebook's assumptions cell before any derivation
- **If you can't name the assumption, you can't validate the result**
- **When the sim disagrees with theory, the first place to look is the assumptions cell** — did an assumption break, or did the sim break?
- **No idealized defaults.** Real systems have parasitics, losses, and tolerances. State which you are neglecting and why.


## Notebook Discipline

`theory.ipynb` is a calculation document, not a tutorial.

- **Notebook structure:** Assumptions cell -> Derivation cells -> Expected value cell
- **The expected value cell is your type signature.** It defines what correct looks like before you simulate: `# Peak fault current: 4.2kA +/- 10%`
- **No tutorial-style prose between cells.** Brief `# Reason:` comments for non-obvious steps. The derivation speaks for itself.
- **Every notebook must be re-runnable.** No cells that depend on manual execution order.


## Simulation Validation

Never trust simulation output. Validate it.

### Order-of-Magnitude First
- Before running any sim, the notebook must have a hand calc that gets you within 2-5x of the answer
- If the sim is 10x off from the hand calc, one of them is wrong — figure out which before proceeding
- This is the engineering "see the test fail" step

### Conservation Law Checks
- Energy in = energy out + losses
- Mass flow in = mass flow out
- Current into a node = current out
- If conservation doesn't hold, the model is wrong — not the physics

### Convergence is Not Optional
- **Mesh convergence for FEM** — refine until the result stops changing within tolerance
- **Timestep convergence for transient sims** — halve the timestep and verify the result holds
- **Solver tolerance must be justified, not defaulted.** "It ran without errors" is not validation.


## Derating & Safety Factors

- **Components have temperature derating, altitude derating, aging factors.** These are not optional.
- **Safety factors must be explicit and sourced** — never assumed or buried in a calculation
- **Worst-case analysis is the default.** Nominal-case results are supplementary, not primary.


## Code Structure & Modularity

- **Write the most minimal code to get the job done**
- **Get to root of the problem.** Never write hacky workarounds. You are done when the assertions pass.
- **Never create a file longer than 200 lines of code.** If a file approaches this limit, refactor by splitting it into modules.


## Testing & Reliability

- **Fail fast, fail early.** Detect errors as early as possible and halt execution. Rely on the runtime to handle the error and provide a stack trace. You MUST NOT write random error handling for no good reason.
- **Use AAA (Arrange, Act, Assert) pattern for tests:**
  - **Arrange**: Set up the necessary context and inputs
  - **Act**: Execute the simulation or calculation
  - **Assert**: Verify the outcome matches the notebook's expected value within tolerance
- **Use `pytest.approx` with `rel` tolerance for physical quantity assertions**
  ```python
  assert actual_current.magnitude == pytest.approx(expected_current.magnitude, rel=0.10)
  ```


## Style

- **Constants in code:** Write top level declarations in SCREAMING_SNAKE_CASE with `Final` annotation
- **Use explicit type hints ALWAYS.** No `Any`. No bare `float` for physical quantities.
- **Prefer Pydantic models over dicts for structured data**
- **Use proper logging, not print() debugging**
- **Write concise Google Style Docstrings for an LLM to consume**

## Documentation
 - **Write comments in a terse and casual tone**
- **Comment non-obvious code.** Everything should be understandable to a mid-level d
eveloper.
- **Add an inline `# Reason:` comment** for complex logic — explain the why, not the what.


## AI Behavior Rules

- **Never declare an API broken without research and confirmation.** If something doesn't work as expected, the first assumption is that you're using it wrong. Before concluding "bug": (1) search docs, forums, and GitHub issues, (2) read the library source, (3) write an isolated probe that eliminates your own usage errors. Only after all three confirm the behavior, label it a bug.


## Anti-Bias Rules

| AI Bias | Correct Practice |
|---|---|
| Declares an API broken after one failed attempt | Research docs + forums + issues first. Write an isolated test. Your usage is wrong until proven otherwise |
| Uses ideal/textbook models by default | Real systems have parasitics, losses, tolerances — state which you're neglecting and why |
| Writes tutorial-style notebooks with markdown explanations between every cell | Notebook is a calculation document — derivation, numbers, expected value. Not a teaching tool |
| Presents single-point results as definitive | Every result has a tolerance band. If you can't state the band, you don't understand the result |
| Defaults to SI base units everywhere | Use domain-conventional units — kA for fault current, bar for hydraulic pressure, AWG for wire gauge |
| Rounds intermediate results | Never round until final reporting. Carry full precision through the calculation chain |
| Skips derating and safety factors | Components have temperature derating, altitude derating, aging factors. These are not optional |
| Cites standards without edition/table/clause | "Per IEEE 1547" is meaningless — "Per IEEE 1547-2018 Table 1, Category III" is a reference |
| Uses default solver settings without justification | Timestep, mesh density, tolerance — all must be explicit choices with stated rationale |
| Trusts simulation output without sanity checks | Conservation law check and order-of-magnitude hand calc before accepting any result |


## Industrial Design Best Practices

Three questions, in order: does it look and feel right, can a shop make it, does it show well.
Code answers the second and third. The first is the owner's call: you propose, they decide.


### Where you stop and ask

- **Looks and feel are the owner's.** Proportions, radii that change the feel, material and finish, anything you'd judge by eye. Offer a recommendation with one reason, then wait.
- **The owner holds every prototype before a shop sees it.** `poe build` writes `output/prototype/` (STL) for their printer. They write `prototype_signoff: "YYYY-MM-DD <name>"` in `cfg.yml` by hand. `poe fab` refuses while it's null. Never set it yourself, and never write shop files around the gate.


### One model per part, everything a setting

- Shape and material live in `cfg.yml`. `null` means not chosen yet, and every command refuses to run on it.
- Sketch first, solid second: `cq.Sketch` holds the cut profile, the solid is its extrusion, and the laser DXF is the solid's flat face. STEP, STL, DXF and drawing all come from one shape, so they can't drift apart.
- Bought parts (a speaker, a phone, a third-party CAD file) come in with `cq.importers.importStep`. Their dimensions go in `sim/constants.py` with the source, like any other sourced value.


### Shop rules come from the shop

- Every rule in `sim/materials.py` names the page it came from. Where two of the shop's pages disagree, the stricter one wins, with both quoted.
- **Stock thickness is never rounded.** A thickness the shop doesn't sell is an error, not the nearest sheet.
- Rules that bite, SendCutSend as the example shop:
  - Laser holes and cutouts: at least 50% of thickness (sheet-cutting guide). Material pages can be stricter: 6061 says no smaller than the thickness.
  - Router and mill inside corners: a radius at least the tool radius, never sharp (.063" for the 0.125" router bit; .0625" / 1.587 mm for CNC machining).
  - Holes near edges: 1.5-2x thickness for 6061.
- Wood density varies by tree and moisture: carry it with a tolerance (+/- 15%), and say that plywood glue lines aren't counted.


### Outputs

| File | Who it's for | Made by |
|---|---|---|
| `output/prototype/*.stl` | the owner's printer | `poe build` |
| `cad/*.step` | inspection in FreeCAD | `poe build` |
| `output/drawings/*_drawing.{dxf,svg,pdf}` | web (SVG), shops (PDF) | `poe drawing` |
| `output/renders/*.png` | the website | `poe render` |
| `output/fab/` STEP, laser DXF, drawing PDF | the shop, after sign-off | `poe fab` |


### Poe tasks

| Task | What it does |
|------|-------------|
| checks | black + ruff |
| sim | pytest: config, shop rules, geometry vs hand calc, exports, drawing, render, fab gate |
| validate-model | shop gates, solid validity, mass with its band |
| build | STEP to inspect, STL to print |
| drawing | dimensioned drawing, DXF + SVG + PDF |
| render | website PNG in the cfg material |
| fab | shop files, refused until signed off and every gate passes |
| inspect-model | open the STEP in FreeCAD |


### Gotchas

- **ezdxf's EZDXF dimension styles assume 1 unit = 1 m and print cm (`dimlfac` 100).** Drawing in mm shows 100 mm as "10000". Override `dimlfac: 1` and size text and arrows in mm.
- **ezdxf dimensions need `.render()`** after `add_linear_dim` / `add_radius_dim` / `add_diameter_dim`, or they have no geometry.
- **Blender can't read STEP.** Tessellate the CadQuery solid (`shape.tessellate(tol_mm)`) and build a bpy mesh in metres.
- **Blender 5 materials and worlds always have node trees.** `use_nodes = True` is deprecated; just read `node_tree.nodes`.
- **Render with Cycles on the CPU** so it runs headless anywhere. Start each render with `bpy.ops.wm.read_factory_settings(use_empty=True)`.
- **A bright world flattens every edge.** Keep the sky dim (strength ~0.25) and let one sun be the key light.
- **CadQuery `faces("<Z")` is safe on a flat plate only.** On anything with steps or L-shapes, pick faces by geometry, not by selector.
- **FreeCAD is for looking, not for building.** The model is the Python; FreeCAD opens the STEP for inspection.


