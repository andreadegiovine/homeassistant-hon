import logging
from typing import Any

from homeassistant.helpers.entity import EntityCategory
from homeassistant.components.switch import SwitchEntityDescription

from .const import DOMAIN, SENSORS_DEFAULT
from .base import HonBaseSwitch

_LOGGER = logging.getLogger(__name__)

async def async_setup_entry(hass, entry, async_add_entities) -> None:
    hon = hass.data[DOMAIN][entry.unique_id]
    appliances = []

    for appliance in hon.appliances:

        coordinator = hon.async_get_coordinator(appliance)

        for key in coordinator.device.sensors["switch"]:
            default_value = SENSORS_DEFAULT.get(key, {})
            description = SwitchEntityDescription(
                key=key,
                name=key,
                entity_category=EntityCategory.CONFIG,
                translation_key=key.lower(),
                icon=default_value.get("icon", None),
            )
            appliances.extend([HonBaseSwitch(coordinator, appliance, description)])

        if "select" in coordinator.device.sensors and "delayTime" in coordinator.device.sensors["select"]:
            default_value = SENSORS_DEFAULT.get("delay", {})
            description = SwitchEntityDescription(
                key="delay",
                name="delay",
                entity_category=EntityCategory.DIAGNOSTIC,
                translation_key='delayswitch',
                icon=default_value.get("icon", None),
            )
            appliances.extend([HonDelaySwitch(coordinator, appliance, description)])

    async_add_entities(appliances)


class HonDelaySwitch(HonBaseSwitch):
    @property
    def available(self) -> bool:
        param = self._device.get_current_program_param("delayTime")
        return bool(param) and "type" in param and self._device.is_available and (not self._device.is_running) and bool(self._device.delay_target) and self._device.delay_allowed

    @property
    def is_on(self) -> bool | None:
        return self.available and self._device.delay_enabled

    async def async_turn_on(self, **kwargs: Any) -> None:
        self._device.set_delay_enabled(True)

    async def async_turn_off(self, **kwargs: Any) -> None:
        self._device.set_delay_enabled(False)

    def coordinator_update(self):
        self._attr_is_on = self.available and self._device.delay_enabled