"""Website render: the part in its material, as a PNG at the asked size."""

import struct

from cad.render.scene import render_still


def _png_size(path) -> tuple[int, int]:
    """Width and height from the PNG IHDR chunk."""
    with open(path, "rb") as f:
        header = f.read(24)
    assert header[:8] == b"\x89PNG\r\n\x1a\n"
    return struct.unpack(">II", header[16:24])


def test_render_writes_png_at_requested_size(params, tmp_path):
    """Arrange: coaster, tiny size and few samples for speed. Act: render. Assert: PNG of that size."""
    # Arrange
    path = tmp_path / "coaster.png"

    # Act
    render_still(params, path, resolution=(320, 240), samples=4)

    # Assert
    assert _png_size(path) == (320, 240)
