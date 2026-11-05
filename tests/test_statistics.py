import importlib.util
from datetime import date
from pathlib import Path
from types import SimpleNamespace as NS


def module():
    path = Path(__file__).parents[1] / 'custom_components/petkit_litter_stats/statistics.py'
    assert path.exists(), 'Read-only litter statistics adapter is not implemented'
    spec = importlib.util.spec_from_file_location('litter_statistics', path)
    result = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(result)
    return result


def fixture():
    pets = [NS(id=11, name='First', avatar=None), NS(id=22, name='Second', avatar=None)]
    stats = NS(statistic_time='20261105', times=3, statistic_info=[
        NS(statistic_date=20261105, pet_id=0, pet_name='', pet_times=1),
        NS(statistic_date=20261105, pet_id=-2, pet_name=None, pet_times=1),
        NS(statistic_date=20261105, pet_id=22, pet_name='Second', pet_times=1),
    ])
    return stats, pets


def test_all_pets_and_explicit_unidentified_visits_sum_to_today_total():
    stats, pets = fixture()
    value = module().summarize(stats, pets, date(2026, 11, 5))
    assert value['complete'] is True
    assert value['total'] == 3
    assert value['unidentified'] == 2
    assert [(p['name'], p['count']) for p in value['pets']] == [('First', 0), ('Second', 1)]
    assert sum(p['count'] for p in value['pets']) + value['unidentified'] == value['total']


def test_yesterday_is_not_presented_as_today_and_missing_rows_are_not_zero():
    stats, pets = fixture()
    value = module().summarize(stats, pets, date(2026, 11, 6))
    assert value['complete'] is False and value['total'] is None
    assert all(p['count'] is None for p in value['pets'])
    stats.statistic_info.pop()
    value = module().summarize(stats, pets, date(2026, 11, 5))
    assert value['complete'] is False and value['total'] == 3
    assert all(p['count'] is None for p in value['pets'])
    assert value['unidentified'] is None


def test_zero_is_real_only_when_the_day_and_total_are_explicit():
    stats, pets = fixture()
    stats.times = 0
    stats.statistic_info = []
    result = module().summarize(stats, pets, date(2026, 11, 5))
    assert result['complete'] and result['unidentified'] == 0
    assert all(p['count'] == 0 for p in result['pets'])
    assert module().summarize(None, pets, date(2026, 11, 5))['total'] is None


def test_unlisted_identified_pet_is_included_without_using_weight_to_guess():
    stats, pets = fixture()
    stats.statistic_info[-1].pet_id = 33
    stats.statistic_info[-1].pet_name = 'Third'
    result = module().summarize(stats, pets, date(2026, 11, 5))
    assert result['complete']
    assert next(p for p in result['pets'] if p['id'] == '33')['count'] == 1
    assert result['unidentified'] == 2


def test_invalid_or_negative_counts_fail_closed_and_private_fields_are_not_exported():
    stats, pets = fixture()
    stats.secret = 'not-for-the-card'
    stats.password = 'private'
    pets[0].secret = 'private'
    valid = module().summarize(stats, pets, date(2026, 11, 5))
    assert valid['complete'] and 'secret' not in str(valid) and 'password' not in str(valid)
    for invalid in [-1, True, 'unknown', None, 1.5]:
        stats.times = invalid
        result = module().summarize(stats, pets, date(2026, 11, 5))
        assert not result['complete'] and result['total'] is None
        assert 'secret' not in str(result) and 'password' not in str(result)


def test_no_warning_source_or_empty_name_is_assigned_to_a_known_pet():
    stats, pets = fixture()
    stats.statistic_info[-1].pet_id = 999
    stats.statistic_info[-1].pet_name = ''
    result = module().summarize(stats, pets, date(2026, 11, 5))
    assert result['complete'] and result['unidentified'] == 3


def test_dict_data_matches_model_data():
    stats, pets = fixture()
    stats = {**vars(stats), 'statistic_info': [vars(p) for p in stats.statistic_info]}
    assert module().summarize(stats, [vars(p) for p in pets], date(2026, 11, 5))['complete']
