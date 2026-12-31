"""Config flow for Property Sales France."""

from __future__ import annotations

from typing import Any

import voluptuous as vol
from homeassistant.config_entries import ConfigFlow, ConfigFlowResult

from .const import CONF_COMMUNE, CONF_RADIUS_M, DEFAULT_RADIUS_M, DOMAIN


class DvfConfigFlow(ConfigFlow, domain=DOMAIN):
    """Handle config flow for Property Sales France."""

    VERSION = 1

    async def async_step_user(self, user_input: dict[str, Any] | None = None) -> ConfigFlowResult:
        errors: dict[str, str] = {}
        if user_input is not None:
            code = str(user_input[CONF_COMMUNE]).strip()
            if len(code) != 5 or not code.isalnum():
                errors[CONF_COMMUNE] = "invalid_commune"
            else:
                await self.async_set_unique_id(f"{DOMAIN}_{code}")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(
                    title=f"DVF {code}",
                    data={CONF_COMMUNE: code, CONF_RADIUS_M: int(user_input[CONF_RADIUS_M])},
                )

        schema = vol.Schema(
            {
                vol.Required(CONF_COMMUNE, default="35238"): str,
                vol.Optional(CONF_RADIUS_M, default=DEFAULT_RADIUS_M): vol.All(int, vol.Range(min=100, max=5000)),
            }
        )
        return self.async_show_form(step_id="user", data_schema=schema, errors=errors)
