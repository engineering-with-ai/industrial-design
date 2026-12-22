"""How each material looks in a render. Choices tuned by eye, not sourced values."""

from typing import Final

from pydantic import BaseModel, ConfigDict


class Look(BaseModel):
    """Principled BSDF inputs for one material."""

    model_config = ConfigDict(frozen=True)

    base_color: tuple[float, float, float, float]
    metallic: float
    roughness: float


LOOKS: Final[dict[str, Look]] = {
    # Reason: bead-blasted 6061 reads as light, slightly rough metal
    "aluminum_6061": Look(
        base_color=(0.91, 0.92, 0.93, 1.0), metallic=1.0, roughness=0.35
    ),
    "baltic_birch": Look(
        base_color=(0.78, 0.62, 0.42, 1.0), metallic=0.0, roughness=0.6
    ),
}
