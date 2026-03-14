import datetime
import unittest

from travelpayouts._utils import ensure_api_success
from travelpayouts._utils import format_date
from travelpayouts._utils import normalize_record
from travelpayouts._utils import parse_date
from travelpayouts._utils import parse_datetime
from travelpayouts.exceptions import ApiError


class UtilsTests(unittest.TestCase):

    def test_format_date_formats_date_and_datetime(self):
        self.assertEqual(format_date(datetime.date(2026, 3, 14)), '2026-03-14')
        self.assertEqual(
            format_date(datetime.datetime(2026, 3, 14, 9, 35, 12)),
            '2026-03-14',
        )
        self.assertIsNone(format_date(None))

    def test_parse_date_handles_date_instances_and_strings(self):
        value = datetime.date(2026, 3, 14)

        self.assertIs(parse_date(value), value)
        self.assertEqual(parse_date('2026-03-14T09:35:12Z'), value)
        self.assertIsNone(parse_date(None))

    def test_parse_datetime_handles_iso_and_plain_datetime_strings(self):
        self.assertEqual(
            parse_datetime('2026-03-14T09:35:12Z'),
            datetime.datetime(2026, 3, 14, 9, 35, 12, tzinfo=datetime.timezone.utc),
        )
        self.assertEqual(
            parse_datetime('2026-03-14 09:35:12'),
            datetime.datetime(2026, 3, 14, 9, 35, 12),
        )
        self.assertIsNone(parse_datetime(None))

    def test_ensure_api_success_returns_data_or_raises(self):
        payload = {'success': True, 'data': {'ok': True}}

        self.assertIs(ensure_api_success(payload), payload)

        with self.assertRaises(ApiError) as raised:
            ensure_api_success({'success': False, 'error': 'boom'})

        self.assertEqual(str(raised.exception), 'boom')

    def test_normalize_record_converts_dates_and_datetimes(self):
        record = {
            'depart_date': '2026-03-14',
            'departure_at': '2026-03-14T09:35:12Z',
        }

        normalized = normalize_record(
            record,
            date_keys=('depart_date',),
            datetime_keys=('departure_at',),
        )

        self.assertIs(normalized, record)
        self.assertEqual(normalized['depart_date'], datetime.date(2026, 3, 14))
        self.assertEqual(
            normalized['departure_at'],
            datetime.datetime(2026, 3, 14, 9, 35, 12, tzinfo=datetime.timezone.utc),
        )
