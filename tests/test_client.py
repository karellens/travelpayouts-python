import datetime
import unittest
from unittest.mock import Mock
from unittest.mock import patch

from travelpayouts.client import Client
from travelpayouts.exceptions import ApiError


class FakeResponse(object):

    def __init__(self, ok=True, json_data=None, text='', status_code=200, json_error=None):
        self.ok = ok
        self._json_data = json_data
        self.text = text
        self.status_code = status_code
        self._json_error = json_error

    def json(self):
        if self._json_error is not None:
            raise self._json_error

        return self._json_data


class ClientTests(unittest.TestCase):

    def setUp(self):
        self.client = Client('token', 'marker')

    def test_prepare_params_merges_extra_params_and_normalizes_values(self):
        self.client._extra_params = {'lang': 'en'}

        try:
            prepared = self.client._prepare_params({
                'enabled': True,
                'depart_date': datetime.date(2026, 3, 14),
                'items': [False, None, datetime.date(2026, 3, 15)],
                'skip': None,
            })
        finally:
            del self.client._extra_params

        self.assertEqual(prepared, {
            'lang': 'en',
            'enabled': 'true',
            'depart_date': '2026-03-14',
            'items': ['false', '2026-03-15'],
        })

    def test_request_builds_relative_api_url(self):
        self.client._request = Mock(return_value='ok')

        result = self.client.request('GET', '/utility/v1/convert_links', params={'page': 1})

        self.assertEqual(result, 'ok')
        self.client._request.assert_called_once_with(
            'GET',
            'https://api.travelpayouts.com/utility/v1/convert_links',
            params={'page': 1},
            json=None,
            response_type='json',
            headers=None,
        )

    def test_request_keeps_absolute_url(self):
        self.client._request = Mock(return_value='ok')

        result = self.client.request('GET', 'https://example.com/test')

        self.assertEqual(result, 'ok')
        self.client._request.assert_called_once_with(
            'GET',
            'https://example.com/test',
            params=None,
            json=None,
            response_type='json',
            headers=None,
        )

    def test_build_api_error_uses_json_payload_when_available(self):
        error = self.client._build_api_error(FakeResponse(
            ok=False,
            json_data={'error': 'denied'},
            text='forbidden',
            status_code=403,
        ))

        self.assertIsInstance(error, ApiError)
        self.assertEqual(error.message, 'denied')
        self.assertEqual(error.status_code, 403)
        self.assertEqual(error.payload, {'error': 'denied'})
        self.assertEqual(str(error), '403: denied')

    def test_build_api_error_falls_back_to_text(self):
        error = self.client._build_api_error(FakeResponse(
            ok=False,
            text='bad gateway',
            status_code=502,
            json_error=ValueError('not json'),
        ))

        self.assertEqual(error.message, 'bad gateway')
        self.assertEqual(error.payload, 'bad gateway')
        self.assertEqual(str(error), '502: bad gateway')

    @patch('travelpayouts.client.requests.request')
    def test_request_normalizes_params_and_returns_json(self, request):
        request.return_value = FakeResponse(json_data={'ok': True}, text='{"ok": true}')

        result = self.client._request(
            'GET',
            'https://example.com/test',
            params={
                'enabled': False,
                'depart_date': datetime.date(2026, 3, 14),
                'skip': None,
            },
            json={'x': 1},
        )

        self.assertEqual(result, {'ok': True})
        request.assert_called_once()
        _, kwargs = request.call_args
        self.assertEqual(kwargs['params'], {
            'enabled': 'false',
            'depart_date': '2026-03-14',
        })
        self.assertEqual(kwargs['json'], {'x': 1})
        self.assertEqual(kwargs['headers']['X-Access-Token'], 'token')

    @patch('travelpayouts.client.requests.request')
    def test_request_returns_text_payload_when_requested(self, request):
        request.return_value = FakeResponse(
            json_data=None,
            text='plain text payload',
            json_error=ValueError('not json'),
        )

        result = self.client._request(
            'GET',
            'https://example.com/test',
            response_type='text',
        )

        self.assertEqual(result, 'plain text payload')
