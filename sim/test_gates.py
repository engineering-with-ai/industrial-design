"""Design gates: the part as designed is one the shop will make."""

from sim.constants import ureg
from sim.gates import run_gates


def test_fixture_design_passes_every_gate(params):
    """Arrange: d8 holes in .250 in aluminum, 16 mm from the edge. Act: gates. Assert: all pass."""
    # Arrange: min hole 6.35 mm, min edge 9.525 mm; designed edge = 50 - 30 - 4 = 16 mm

    # Act
    results = run_gates(params)

    # Assert
    assert all(r.passed for r in results), results


def test_hole_smaller_than_thickness_fails_in_aluminum(params):
    """Arrange: 5 mm holes in 6.35 mm aluminum. Act: gates. Assert: the hole gate fails."""
    # Arrange
    small = params.model_copy(update={"hole_diameter": 5.0 * ureg.mm})

    # Act
    results = {r.name: r for r in run_gates(small)}

    # Assert
    assert not results["min_hole"].passed


def test_holes_too_close_to_edge_fail(params):
    """Arrange: ring at 80 mm, edge = 50 - 40 - 4 = 6 mm < 9.525 mm. Act: gates. Assert: edge gate fails."""
    # Arrange
    wide = params.model_copy(update={"hole_circle_diameter": 80.0 * ureg.mm})

    # Act
    results = {r.name: r for r in run_gates(wide)}

    # Assert
    assert not results["edge_distance"].passed
