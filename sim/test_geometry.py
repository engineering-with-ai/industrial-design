"""The CAD solid matches the hand calc, so the shop files describe the part we designed."""

import math

import pytest

from cad.model.coaster import build_coaster
from sim.constants import ureg


def test_volume_matches_hand_calc(params):
    """Arrange: 100 mm square, r10 corners, 4 x d8 holes, 6.35 mm thick. Act: build. Assert: CAD volume = closed form."""
    # Arrange: rounded square loses (4 - pi) r^2 at the corners; each hole removes pi (d/2)^2
    area = 100.0**2 - (4 - math.pi) * 10.0**2 - 4 * math.pi * 4.0**2
    expected = area * 6.35

    # Act
    solid = build_coaster(params)

    # Assert
    assert solid.val().Volume() == pytest.approx(expected, rel=1e-6)


def test_bounding_box_is_side_by_side_by_thickness(params):
    """Arrange: params. Act: build. Assert: bbox is 100 x 100 x 6.35 mm."""
    # Arrange
    t = params.thickness.to(ureg.mm).magnitude

    # Act
    bb = build_coaster(params).val().BoundingBox()

    # Assert
    assert (bb.xlen, bb.ylen, bb.zlen) == pytest.approx((100.0, 100.0, t))
