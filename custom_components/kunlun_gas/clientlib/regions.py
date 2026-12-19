from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class Region:
    key: str
    name: str
    mdm_code: str
    company_id: int


GANSU = Region(
    key="gansu",
    name="甘肃省·甘肃昆仑燃气",
    mdm_code="9AX2",
    company_id=5000000961,
)

REGIONS: dict[str, Region] = {GANSU.key: GANSU}
