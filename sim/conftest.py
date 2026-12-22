"""Shared fixtures. Params here are test inputs chosen to make the algebra visible, not design values."""

import pytest

from sim.config import CoasterParams
from sim.constants import ureg


@pytest.fixture
def params() -> CoasterParams:
    """Aluminum at .250 in stock, round numbers so hand calcs stay readable."""
    return CoasterParams(
        material="aluminum_6061",
        thickness=0.250 * ureg.inch,
        side=100.0 * ureg.mm,
        corner_radius=10.0 * ureg.mm,
        hole_diameter=8.0 * ureg.mm,
        hole_count=4,
        hole_circle_diameter=60.0 * ureg.mm,
    )
