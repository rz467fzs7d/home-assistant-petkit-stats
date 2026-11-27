from types import SimpleNamespace as Model

from test_statistics import module


def visit_observations(records):
    return module().visit_observations(records)


def test_visits_include_unknown_preserve_raw_measurements_and_exclude_private_fields():
    known = Model(event_type=10, timestamp=200, pet_id=123,
                  content=Model(pet_weight=4820, time_in=100, time_out=200))
    unknown = {'event_type': 10, 'timestamp': 100, 'pet_id': -1,
               'content': {'pet_weight': 1656, 'time_in': 81, 'time_out': 100},
               'aes_key': 'secret', 'sub_content': [known]}
    assert visit_observations([unknown, known, {'event_type': 5, 'timestamp': 105}]) == [
        {'id': 'visit:100', 'ts': 100, 'kind': 'visit', 'pet_id': '-1',
         'weight': 1.656, 'duration': 19, 'source': 'petkit_record'},
        {'id': 'visit:200', 'ts': 200, 'kind': 'visit', 'pet_id': '123',
         'weight': 4.82, 'duration': 100, 'source': 'petkit_record'},
    ]


def test_incomplete_and_malformed_records_do_not_make_up_data():
    assert visit_observations([None, {'event_type': 10, 'timestamp': float('inf')}]) == []
    assert visit_observations([{'event_type': 10, 'timestamp': 100}])[0] == {
        'id': 'visit:100', 'ts': 100, 'kind': 'visit', 'pet_id': '',
        'weight': None, 'duration': None, 'source': 'petkit_record',
    }
