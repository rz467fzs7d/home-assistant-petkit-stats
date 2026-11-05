"""Select an already configured Petkit litter box; no credentials required."""
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers import selector
from . import DOMAIN
from .statistics import field


class ConfigFlow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        choices = {}
        for source in self.hass.config_entries.async_entries('petkit'):
            coordinator = field(field(source, 'runtime_data'), 'coordinator')
            if source.state.value != 'loaded' or not coordinator:
                continue
            for device in (coordinator.data or {}).values():
                if field(device, 'device_stats') is not None and field(device, 'sn'):
                    key = f'{source.entry_id}:{device.sn}'
                    choices[key] = (source.entry_id, str(device.sn), str(device.name))
        if not choices:
            return self.async_abort(reason='no_litter_boxes')
        if user_input is not None:
            key = user_input['litter_box']
            if key in choices:
                source_id, serial, name = choices[key]
                await self.async_set_unique_id(key)
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title=name, data={'source_entry_id': source_id, 'serial': serial})
        return self.async_show_form(step_id='user', data_schema=vol.Schema({
            vol.Required('litter_box'): selector.SelectSelector(selector.SelectSelectorConfig(
                options=[{'value': key, 'label': value[2]} for key, value in choices.items()]))}))
