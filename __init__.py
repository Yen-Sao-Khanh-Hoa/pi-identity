
"""Initialize Pi Identity integration."""

import logging
from pathlib import Path

from homeassistant.core import HomeAssistant
from homeassistant.config_entries import ConfigEntry

from .const import DOMAIN, DATA_PI_SERIAL, PLATFORMS

_LOGGER = logging.getLogger(__name__)

CPUINFO_PATH = Path("/proc/cpuinfo")


def get_pi_serial() -> str | None:
    """Read Raspberry Pi serial from /proc/cpuinfo."""

    try:
        with CPUINFO_PATH.open("r", encoding="utf-8") as file:
            for line in file:
                key, separator, value = line.partition(":")

                if separator and key.strip() == "Serial":
                    serial = value.strip()

                    if serial:
                        return serial

                    _LOGGER.warning("Pi serial is empty")
                    return None

    except (OSError, UnicodeError):
        _LOGGER.warning(
            "Unable to read /proc/cpuinfo",
            exc_info=True,
        )

    _LOGGER.warning(
        "Serial field not found in /proc/cpuinfo"
    )
    return None


async def async_setup(
    hass: HomeAssistant,
    config: dict,
) -> bool:
    """Set up the integration."""

    hass.data.setdefault(DOMAIN, {})

    return True


async def async_setup_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Set up a config entry."""

    # File I/O chạy ngoài event loop của Home Assistant.
    serial = await hass.async_add_executor_job(get_pi_serial)

    # Lưu serial dùng chung trong runtime.
    hass.data[DOMAIN][entry.entry_id] = {
        DATA_PI_SERIAL: serial,
    }

    if serial:
        _LOGGER.info("Pi serial detected")
    else:
        _LOGGER.warning("Pi serial is unavailable")

    # Khởi tạo sensor platform.
    await hass.config_entries.async_forward_entry_setups(
        entry,
        PLATFORMS,
    )

    return True


async def async_unload_entry(
    hass: HomeAssistant,
    entry: ConfigEntry,
) -> bool:
    """Unload a config entry."""

    if not await hass.config_entries.async_unload_platforms(
        entry,
        PLATFORMS,
    ):
        return False

    hass.data[DOMAIN].pop(entry.entry_id, None)

    return True
