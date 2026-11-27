"""A native sensor with safe per-pet daily counters, and no polling or commands."""
from datetime import datetime, timedelta, time
from zoneinfo import ZoneInfo
from homeassistant.components.sensor import SensorEntity
from homeassistant.core import callback
from homeassistant.helpers.event import async_track_point_in_time
from .statistics import field, summarize, visit_observations


async def async_setup_entry(hass, entry, async_add_entities):
    source = hass.config_entries.async_get_entry(entry.data['source_entry_id'])
    async_add_entities([LitterStatistics(entry, source)])


class LitterStatistics(SensorEntity):
    _attr_has_entity_name = True
    _attr_name = 'Today visits'
    _attr_icon = 'mdi:counter'
    _attr_should_poll = False
    _unrecorded_attributes = frozenset({'visit_records'})

    def __init__(self, entry, source):
        self.source = source
        self.serial = entry.data['serial']
        self._attr_unique_id = f'{source.entry_id}_{self.serial}_today_visits'
        self._attr_device_info = {'identifiers': {('petkit', self.serial)}}
        self._coordinator = None
        self._unsubscribe = None
        self._midnight = None

    async def async_added_to_hass(self):
        await super().async_added_to_hass()
        self._connect()
        self.async_on_remove(self.source.async_on_state_change(self._source_changed))
        self.async_on_remove(self._cleanup)
        self._schedule_midnight()

    def _cleanup(self):
        if self._unsubscribe:
            self._unsubscribe()
        if self._midnight:
            self._midnight()

    @callback
    def _source_changed(self, *_):
        self._connect()
        self.async_write_ha_state()

    def _connect(self):
        coordinator = field(field(self.source, 'runtime_data'), 'coordinator')
        if coordinator is self._coordinator:
            return
        if self._unsubscribe:
            self._unsubscribe()
        self._coordinator = coordinator
        self._unsubscribe = coordinator.async_add_listener(self.async_write_ha_state) if coordinator else None

    def _zone(self):
        return ZoneInfo(self.source.data.get('time_zone') or self.hass.config.time_zone)

    def _schedule_midnight(self):
        now = datetime.now(self._zone())
        midnight = datetime.combine(now.date() + timedelta(days=1), time.min, self._zone())
        self._midnight = async_track_point_in_time(self.hass, self._at_midnight, midnight)

    @callback
    def _at_midnight(self, _):
        self.async_write_ha_state()
        self._schedule_midnight()

    def _device(self):
        data = field(self._coordinator, 'data') or {}
        return next((d for d in data.values() if str(field(d, 'sn')) == self.serial), None)

    @property
    def available(self):
        return (self.source.state.value == 'loaded' and bool(field(self._coordinator, 'last_update_success'))
                and self._device() is not None)

    def _summary(self):
        profiles = [d for d in (field(self._coordinator, 'data') or {}).values()
                    if str(field(field(d, 'device_nfo'), 'device_type', '')).upper() == 'PET']
        return summarize(field(self._device(), 'device_stats'), profiles, datetime.now(self._zone()).date())

    @property
    def native_value(self):
        return self._summary()['total']

    @property
    def extra_state_attributes(self):
        return {**self._summary(), 'time_zone': str(self._zone()),
                'visit_records': visit_observations(field(self._device(), 'device_records'))}
