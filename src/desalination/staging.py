"""Pressure-vessel array sizing from the required membrane area."""
from __future__ import annotations

import math
from dataclasses import dataclass


@dataclass(frozen=True)
class ArrayLayout:
    membrane_area_m2: float
    element_area_m2: float
    elements: int
    elements_per_vessel: int
    vessels: int
    installed_area_m2: float

    @property
    def area_utilization(self) -> float:
        return self.membrane_area_m2 / self.installed_area_m2


def size_array(membrane_area_m2: float, element_area_m2: float,
               elements_per_vessel: int = 7) -> ArrayLayout:
    """Round the required area up to whole elements and vessels."""
    if membrane_area_m2 <= 0 or element_area_m2 <= 0:
        raise ValueError("areas must be positive")
    if elements_per_vessel < 1:
        raise ValueError("elements_per_vessel must be >= 1")
    elements = math.ceil(membrane_area_m2 / element_area_m2)
    vessels = math.ceil(elements / elements_per_vessel)
    return ArrayLayout(
        membrane_area_m2=membrane_area_m2,
        element_area_m2=element_area_m2,
        elements=elements,
        elements_per_vessel=elements_per_vessel,
        vessels=vessels,
        installed_area_m2=elements * element_area_m2,
    )
