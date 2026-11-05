"""Allowlisted, date-scoped summaries of existing Petkit statistics."""
from collections.abc import Mapping


def field(value, key, default=None):
    return value.get(key, default) if isinstance(value, Mapping) else getattr(value, key, default)


def count(value):
    return value if isinstance(value, int) and not isinstance(value, bool) and value >= 0 else None


def pet_id(value):
    try:
        number = int(value)
        return str(number) if number > 0 else None
    except (ValueError, TypeError):
        return None


def summarize(stats, profiles, today):
    date_key = today.strftime('%Y%m%d')
    pets = {}
    for profile in profiles:
        key = pet_id(field(profile, 'id'))
        if key:
            pets[key] = {'id': key, 'name': str(field(profile, 'name') or f'Pet {key}'), 'count': None}
    result = {'date': today.isoformat(), 'source_date': str(field(stats, 'statistic_time') or ''),
              'total': None, 'unidentified': None, 'pets': list(pets.values()), 'complete': False}
    if result['source_date'] != date_key or count(field(stats, 'times')) is None:
        return result
    result['total'] = field(stats, 'times')
    rows = field(stats, 'statistic_info')
    if not isinstance(rows, list):
        return result
    visits = {key: 0 for key in pets}
    unknown = 0
    for row in rows:
        if str(field(row, 'statistic_date')) != date_key:
            continue
        amount = count(field(row, 'pet_times'))
        if amount is None:
            return result
        key = pet_id(field(row, 'pet_id'))
        name = field(row, 'pet_name')
        if key and (key in pets or (isinstance(name, str) and name.strip())):
            if key not in pets:
                pets[key] = {'id': key, 'name': name.strip(), 'count': None}
            visits[key] = visits.get(key, 0) + amount
        else:
            unknown += amount
    result['pets'] = list(pets.values())
    if sum(visits.values()) + unknown != result['total']:
        return result
    for key, pet in pets.items():
        pet['count'] = visits.get(key, 0)
    result['unidentified'] = unknown
    result['complete'] = True
    return result
