from __future__ import annotations

import voluptuous as vol

from homeassistant.config_entries import ConfigFlow
from homeassistant.const import CONF_NAME
from homeassistant.helpers.aiohttp_client import async_get_clientsession

from .clientlib import InvalidAccountError, KunlunGasClient, ServiceError
from .const import (
    CONF_USER_CODE,
    DEFAULT_NAME,
    DOMAIN,
    REGIONS,
)


class KunlunGasConfigFlow(ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input: dict | None = None):
        errors: dict[str, str] = {}
        if user_input is not None:
            account = str(user_input[CONF_USER_CODE]).strip()
            region = REGIONS["gansu"]
            try:
                async with KunlunGasClient(
                    session=async_get_clientsession(self.hass)
                ) as client:
                    await client.fetch_balance(account, region.key)
            except InvalidAccountError:
                errors["base"] = "invalid_account"
            except (ServiceError, OSError):
                errors["base"] = "cannot_connect"
            else:
                await self.async_set_unique_id(f"{region.mdm_code}:{account}")
                self._abort_if_unique_id_configured()
                title = str(user_input.get(CONF_NAME) or DEFAULT_NAME).strip()
                return self.async_create_entry(
                    title=title,
                    data={CONF_USER_CODE: account, "region": region.key},
                )

        return self.async_show_form(
            step_id="user",
            data_schema=vol.Schema(
                {
                    vol.Optional(CONF_NAME, default=DEFAULT_NAME): str,
                    vol.Required(CONF_USER_CODE): str,
                }
            ),
            errors=errors,
            description_placeholders={"region": REGIONS["gansu"].name},
        )
