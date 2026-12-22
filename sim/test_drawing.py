"""Shop drawing: every dimension a shop needs to quote the part, measured from the model."""

import pytest

from cad.drawing.drawing import build_drawing, write_svg


def test_drawing_dimensions_measure_the_part(params):
    """Arrange: 100 sq, r10, 4 x d8 on d60, 6.35 thick. Act: build drawing. Assert: each dim measures its feature."""
    # Arrange
    expected = [100.0, 10.0, 8.0, 60.0, 6.35]

    # Act
    doc = build_drawing(params)
    dims = doc.modelspace().query("DIMENSION")

    # Assert
    measured = sorted(d.get_measurement() for d in dims)
    assert measured == pytest.approx(sorted(expected), abs=0.01)


def test_svg_is_written(params, tmp_path):
    """Arrange: drawing. Act: write SVG. Assert: an SVG with content."""
    # Arrange
    doc = build_drawing(params)
    path = tmp_path / "coaster.svg"

    # Act
    write_svg(doc, path)

    # Assert
    text = path.read_text()
    assert text.lstrip().startswith("<?xml") and "<svg" in text and len(text) > 1000
