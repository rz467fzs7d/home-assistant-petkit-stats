"""Read-only statistics, using the existing Petkit integration's connection."""
from homeassistant.const import Platform
from homeassistant.exceptions import ConfigEntryNotReady

DOMAIN = 'petkit_litter_stats'


async def async_setup_entry(hass, entry):
    source = hass.config_entries.async_get_entry(entry.data['source_entry_id'])
    if source is None or source.state.value != 'loaded' or not getattr(source, 'runtime_data', None):
        raise ConfigEntryNotReady('The selected Petkit integration is not loaded')
    await hass.config_entries.async_forward_entry_setups(entry, [Platform.SENSOR])
    return True


async def async_unload_entry(hass, entry):
    return await hass.config_entries.async_unload_platforms(entry, [Platform.SENSOR])
