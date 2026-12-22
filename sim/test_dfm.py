"""Shop rules: stock thickness and minimum hole, per material and process."""

import pytest

from sim.constants import ureg
from sim.dfm import min_edge_distance, min_hole, process_for


def test_quarter_inch_aluminum_is_fiber_laser_stock():
    """Arrange: 6061 at .250 in. Act: look up. Assert: the shop lasers it."""
    # Arrange
    thickness = 0.250 * ureg.inch

    # Act
    process = process_for("aluminum_6061", thickness)

    # Assert
    assert process == "fiber_laser"


def test_non_stock_thickness_is_refused():
    """Arrange: .200 in, which the shop doesn't stock. Act / Assert: refused, never rounded."""
    # Arrange
    thickness = 0.200 * ureg.inch

    # Act / Assert
    with pytest.raises(ValueError, match="not a stock thickness"):
        process_for("aluminum_6061", thickness)


def test_aluminum_min_hole_is_one_thickness():
    """Arrange: 6061 at .250 in. Act: min hole. Assert: 6.35 mm, the 6061 page's rule (stricter than 50%)."""
    # Arrange
    thickness = 0.250 * ureg.inch

    # Act
    hole = min_hole("aluminum_6061", thickness)

    # Assert
    assert hole.to(ureg.mm).magnitude == pytest.approx(6.35)


def test_routed_birch_min_hole_is_eighth_inch():
    """Arrange: birch at .354 in, which the shop routes. Act: min hole. Assert: the .125 in bit."""
    # Arrange
    thickness = 0.354 * ureg.inch

    # Act
    hole = min_hole("baltic_birch", thickness)

    # Assert
    assert hole.to(ureg.inch).magnitude == pytest.approx(0.125)


def test_aluminum_edge_distance_is_one_and_a_half_thickness():
    """Arrange: 6061 at .250 in. Act: edge distance. Assert: 1.5 x 6.35 mm."""
    # Arrange
    thickness = 0.250 * ureg.inch

    # Act
    edge = min_edge_distance("aluminum_6061", thickness)

    # Assert
    assert edge.to(ureg.mm).magnitude == pytest.approx(9.525)
