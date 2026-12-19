from __future__ import annotations

from dataclasses import dataclass

DOMAIN = "kunlun_gas"
CONF_USER_CODE = "user_code"
CONF_REGION = "region"
CONF_NAME = "name"
DEFAULT_NAME = "昆仑燃气"
DEFAULT_SCAN_INTERVAL_HOURS = 6


@dataclass(frozen=True)
class Region:
    key: str
    name: str
    mdm_code: str
    company_id: int


# 当前仅列入已验证可用的“甘肃省·甘肃昆仑燃气”。
REGIONS = {
    "gansu": Region(
        key="gansu",
        name="甘肃省·甘肃昆仑燃气",
        mdm_code="9AX2",
        company_id=5000000961,
    )
}
