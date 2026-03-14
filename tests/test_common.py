import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from travelpayouts import common


class CommonTests(unittest.TestCase):

    def test_normalize_locale_accepts_supported_and_falls_back_to_en(self):
        self.assertEqual(common._normalize_locale('ru'), 'ru')
        self.assertEqual(common._normalize_locale('xx'), 'en')
        self.assertIsNone(common._normalize_locale(None))

    def test_data_helpers_use_root_route_and_optional_locale_param(self):
        self.assertEqual(
            common._data_url('countries'),
            'https://api.travelpayouts.com/data/countries.json',
        )
        self.assertEqual(common._data_params('ru'), {'locale': 'ru'})
        self.assertEqual(common._data_params('xx'), {'locale': 'en'})
        self.assertIsNone(common._data_params(None))

    def test_whereami_uses_text_response_when_callback_is_present(self):
        client = SimpleNamespace(_get=Mock(return_value='callback(...)'))

        result = common.whereami(client, ip='1.2.3.4', locale='ru', callback='cb')

        self.assertEqual(result, 'callback(...)')
        client._get.assert_called_once_with(
            common.BASE_URL + '/whereami',
            {'locale': 'ru', 'ip': '1.2.3.4', 'callback': 'cb'},
            response_type='text',
        )

    def test_whereami_defaults_to_json_mode(self):
        client = SimpleNamespace(_get=Mock(return_value={'iata': 'MOW'}))

        result = common.whereami(client, ip='1.2.3.4')

        self.assertEqual(result, {'iata': 'MOW'})
        client._get.assert_called_once_with(
            common.BASE_URL + '/whereami',
            {'locale': None, 'ip': '1.2.3.4', 'callback': None},
        )

    def test_countries_uses_canonical_data_route(self):
        client = SimpleNamespace(_get=Mock(return_value=[]))

        common.countries(client, locale='de')

        client._get.assert_called_once_with(
            'https://api.travelpayouts.com/data/countries.json',
            {'locale': 'de'},
        )
