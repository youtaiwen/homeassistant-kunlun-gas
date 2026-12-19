from __future__ import annotations

import asyncio
from typing import Any

import aiohttp

from .errors import InvalidAccountError, ServiceError
from .regions import REGIONS, Region

API_URL = "https://bol.grs.petrochina.com.cn/api/v1/open/recharge/getUserDebtByUserCode"
ORIGIN = "https://bol.grs.petrochina.com.cn"
USER_AGENT = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
    "(KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 MicroMessenger/7.0"
)

# Deliberately whitelist meter and account-balance fields. Identity/contact fields
# in the upstream response are neither returned nor written to logs.
DATA_FIELDS = (
    "meterType",
    "meterTypeDesc",
    "remoteMeterBalance",
    "remoteMeterLastCommunicationTime",
    "readingLastTime",
    "oweAmount",
    "endBalance",
    "beginBalance",
    "averagePrice",
    "overdue",
    "gasFee",
    "gasVolume",
    "payPermitted",
    "isRemoteTransmit",
)


class KunlunGasClient:
    """Async client for the verified Kunlun Gas quick-query endpoint.

    The client supports the Gansu branch confirmed in this project. The account
    number is sent to PetroChina's endpoint and is not persisted by this client.
    """

    def __init__(
        self,
        session: aiohttp.ClientSession | None = None,
        *,
        timeout: float = 30,
    ) -> None:
        self._session = session
        self._owns_session = session is None
        self._timeout = aiohttp.ClientTimeout(total=timeout)

    async def __aenter__(self) -> KunlunGasClient:
        await self._get_session()
        return self

    async def __aexit__(self, exc_type: Any, exc: Any, traceback: Any) -> None:
        await self.close()

    async def close(self) -> None:
        if self._owns_session and self._session is not None and not self._session.closed:
            await self._session.close()
            self._session = None

    async def _get_session(self) -> aiohttp.ClientSession:
        if self._session is None or self._session.closed:
            if not self._owns_session:
                raise ServiceError("The supplied HTTP session is closed")
            self._session = aiohttp.ClientSession()
        return self._session

    async def fetch_balance(
        self,
        user_code: str,
        region: str | Region = "gansu",
    ) -> dict[str, Any]:
        """Fetch meter and balance fields for an account.

        Args:
            user_code: The gas account number shown by the gas provider.
            region: A supported region key or :class:`Region` object. Currently
                only ``"gansu"`` is verified.

        Returns:
            A dictionary containing only whitelisted meter and balance fields.

        Raises:
            InvalidAccountError: The account is empty or the response belongs to
                another account or region.
            ServiceError: The endpoint is unreachable or returns unusable data.
        """
        account = str(user_code).strip()
        if not account or len(account) > 64:
            raise InvalidAccountError("Enter a valid gas account number")
        selected = self._resolve_region(region)
        session = await self._get_session()
        headers = {
            "Accept": "application/json, text/plain, */*",
            "Content-Type": "application/json;charset=UTF-8",
            "Origin": ORIGIN,
            "Referer": f"{ORIGIN}/h5/",
            "User-Agent": USER_AGENT,
        }
        body = {
            "cid": selected.company_id,
            "userCode": account,
            "terminalType": "6",
        }

        try:
            async with session.post(
                API_URL,
                headers=headers,
                json=body,
                timeout=self._timeout,
            ) as response:
                response.raise_for_status()
                payload = await response.json(content_type=None)
        except asyncio.TimeoutError as err:
            raise ServiceError("The gas service request timed out") from err
        except (aiohttp.ClientError, ValueError) as err:
            raise ServiceError("Could not communicate with the gas service") from err

        if not isinstance(payload, dict):
            raise ServiceError("The gas service returned an unexpected response")
        if str(payload.get("code")) != "1" or payload.get("success") is False:
            raise ServiceError("The gas service could not complete the account query")

        raw = payload.get("data")
        if not isinstance(raw, dict):
            raise ServiceError("The gas service returned no meter data")
        if str(raw.get("userCode", "")).strip() != account:
            raise InvalidAccountError("The returned account does not match")
        if str(raw.get("mdmCode", "")) != selected.mdm_code:
            raise InvalidAccountError("The returned region does not match")

        result = {key: raw[key] for key in DATA_FIELDS if key in raw}
        if all(
            result.get(key) in (None, "")
            for key in ("readingLastTime", "remoteMeterBalance", "endBalance", "oweAmount")
        ):
            raise ServiceError("The gas service returned no reading or balance")
        if str(result.get("meterType")) == "101003" and not result.get("meterTypeDesc"):
            result["meterTypeDesc"] = "物联网燃气表"
        return result

    @staticmethod
    def _resolve_region(region: str | Region) -> Region:
        if isinstance(region, Region):
            return region
        try:
            return REGIONS[region]
        except (KeyError, TypeError) as err:
            raise ValueError(f"Unsupported region: {region!r}") from err


async def async_fetch_balance(
    user_code: str,
    region: str | Region = "gansu",
) -> dict[str, Any]:
    """One-shot convenience wrapper that manages its own HTTP session."""
    async with KunlunGasClient() as client:
        return await client.fetch_balance(user_code, region)
