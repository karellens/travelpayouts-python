import hashlib
import unittest
from types import SimpleNamespace
from unittest.mock import Mock

from travelpayouts import flights


class FlightsTests(unittest.TestCase):

    def test_sorted_glue_handles_nested_structures(self):
        value = {
            'segments': [
                {'origin': 'MOW', 'destination': 'LED', 'date': '2026-03-20'},
            ],
            'passengers': {'adults': 1, 'children': 0},
            'marker': 'marker',
            'know_english': True,
        }

        self.assertEqual(
            flights._sorted_glue(value),
            'true:marker:1:0:2026-03-20:LED:MOW',
        )

    def test_signature_matches_expected_digest(self):
        body = {
            'marker': 'marker',
            'passengers': {'adults': 1},
            'segments': [
                {'origin': 'MOW', 'destination': 'LED', 'date': '2026-03-20'},
            ],
        }
        expected = hashlib.md5(
            b'token:marker:1:2026-03-20:LED:MOW'
        ).hexdigest()

        self.assertEqual(flights._signature(body, 'token'), expected)

    def test_affiliate_headers_include_public_auth_fields(self):
        client = SimpleNamespace(token='token')

        headers = flights._affiliate_headers(
            client,
            host='example.com',
            user_ip='1.2.3.4',
            signature='sig',
            headers={'X-Test': '1'},
        )

        self.assertEqual(headers, {
            'X-Real-Host': 'example.com',
            'X-User-IP': '1.2.3.4',
            'X-Affiliate-User-Id': 'token',
            'X-Signature': 'sig',
            'X-Test': '1',
        })

    def test_search_filters_passengers_and_signs_body(self):
        client = SimpleNamespace(marker='marker', token='token', _post=Mock(return_value={'ok': True}))

        result = flights.search(
            client,
            segments=[{'origin': 'MOW', 'destination': 'LED', 'date': '2026-03-20'}],
            passengers={'adults': 1, 'children': 0, 'infants': 0, 'pets': 1},
            host='example.com',
            user_ip='1.2.3.4',
            know_english=True,
        )

        self.assertEqual(result, {'ok': True})
        client._post.assert_called_once()
        url = client._post.call_args.args[0]
        body = client._post.call_args.kwargs['json']
        self.assertEqual(url, flights.API_V1_URL + '/flight_search')
        self.assertEqual(body['passengers'], {'adults': 1, 'children': 0, 'infants': 0})
        self.assertTrue(body['know_english'])
        self.assertEqual(body['marker'], 'marker')
        self.assertIn('signature', body)

    def test_search_results_requires_identifier(self):
        client = SimpleNamespace(_get=Mock())

        with self.assertRaises(TypeError):
            flights.search_results(client)

    def test_search_results_accepts_uuid_and_search_id(self):
        client = SimpleNamespace(_get=Mock(return_value={'ok': True}))

        result = flights.search_results(client, search_uuid='uuid-1', search_id='search-1')

        self.assertEqual(result, {'ok': True})
        client._get.assert_called_once_with(
            flights.API_V1_URL + '/flight_search_results',
            {'uuid': 'uuid-1', 'search_id': 'search-1'},
        )

    def test_search_affiliate_start_builds_signature_and_headers(self):
        client = SimpleNamespace(marker='marker', token='token', _post=Mock(return_value={'ok': True}))

        result = flights.search_affiliate_start(
            client,
            segments=[{'origin': 'MOW', 'destination': 'LED', 'date': '2026-03-20'}],
            passengers={'adults': 1, 'children': 0, 'unknown': 5},
            host='example.com',
            user_ip='1.2.3.4',
        )

        self.assertEqual(result, {'ok': True})
        client._post.assert_called_once()
        url = client._post.call_args.args[0]
        body = client._post.call_args.kwargs['json']
        headers = client._post.call_args.kwargs['headers']
        self.assertEqual(url, flights.TICKETS_API_URL + '/start')
        self.assertEqual(body['passengers'], {'adults': 1, 'children': 0})
        self.assertEqual(body['marker'], 'marker')
        self.assertEqual(headers['X-Real-Host'], 'example.com')
        self.assertEqual(headers['X-User-IP'], '1.2.3.4')
        self.assertEqual(headers['X-Affiliate-User-Id'], 'token')
        self.assertEqual(headers['X-Signature'], body['signature'])
