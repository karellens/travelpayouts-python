import datetime
import functools

import requests

from travelpayouts.exceptions import ApiError

API_BASE_URL = 'https://api.travelpayouts.com'


class Client(object):
    """Performs requests to the Travel Payouts API."""

    def __init__(self, token=None, marker=None):
        """
        :param token: Travel Payouts API token
        :type token: string
        :param marker: The unique identifier of the affiliate
        :type marker: string
        """
        self.token = token
        self.marker = marker
        self.default_headers = {
            'Accept': 'application/json',
            'Accept-Encoding': 'gzip,deflate,sdch',
            'Content-Type': 'application/json',
        }

        if self.token is not None:
            self.default_headers['X-Access-Token'] = self.token

    def _normalize_query_value(self, value):
        if isinstance(value, bool):
            return 'true' if value else 'false'

        if isinstance(value, datetime.datetime):
            return value.isoformat()

        if isinstance(value, datetime.date):
            return value.isoformat()

        if isinstance(value, (list, tuple)):
            return [self._normalize_query_value(one) for one in value if one is not None]

        return value

    def _prepare_params(self, params=None):
        merged = {}

        extra_params = getattr(self, '_extra_params', None) or {}
        if extra_params:
            merged.update(extra_params)

        if params:
            merged.update(params)

        prepared = {}
        for key, value in merged.items():
            if value is None:
                continue

            prepared[key] = self._normalize_query_value(value)

        return prepared or None

    def _build_api_error(self, response):
        payload = response.text

        try:
            payload = response.json()
        except ValueError:
            payload = response.text

        if isinstance(payload, dict):
            message = payload.get('error') or payload.get('errors') or payload.get('message') or payload
        else:
            message = payload

        return ApiError(message, status_code=response.status_code, payload=payload)

    def _request(self, method, url, params=None, json=None, response_type='json', headers=None):
        request_headers = dict(self.default_headers)
        if headers:
            request_headers.update(headers)

        response = requests.request(
            method,
            url,
            headers=request_headers,
            params=self._prepare_params(params),
            json=json,
        )

        if not response.ok:
            raise self._build_api_error(response)

        if response_type == 'text':
            return response.text

        if response_type == 'content':
            return response.content

        try:
            return response.json()
        except ValueError:
            raise ApiError('Expected JSON response', status_code=response.status_code, payload=response.text)

    def request(self, method, path, params=None, json=None, response_type='json', headers=None):
        if path.startswith('http://') or path.startswith('https://'):
            url = path
        else:
            url = API_BASE_URL + path

        return self._request(
            method,
            url,
            params=params,
            json=json,
            response_type=response_type,
            headers=headers,
        )

    def _get(self, url, params=None, response_type='json', headers=None):
        return self._request('GET', url, params=params, response_type=response_type, headers=headers)

    def _post(self, url, params=None, json=None, response_type='json', headers=None):
        return self._request(
            'POST',
            url,
            params=params,
            json=json,
            response_type=response_type,
            headers=headers,
        )


from travelpayouts.affiliate import finance_balance
from travelpayouts.affiliate import finance_payments
from travelpayouts.affiliate import get_user_actions_affecting_balance
from travelpayouts.affiliate import get_user_actions_affecting_payment
from travelpayouts.affiliate import get_user_balance
from travelpayouts.affiliate import get_user_next_payout
from travelpayouts.affiliate import get_user_payments
from travelpayouts.affiliate import partner_link
from travelpayouts.affiliate import convert_links
from travelpayouts.affiliate import statistics_execute_query
from travelpayouts.affiliate import statistics_fields_list
from travelpayouts.affiliate import statistics_bookings
from travelpayouts.common import airlines
from travelpayouts.common import airlines_alliances
from travelpayouts.common import airports
from travelpayouts.common import cities
from travelpayouts.common import countries
from travelpayouts.common import currency_rates
from travelpayouts.hotels import hotels_deals
from travelpayouts.hotels import hotels_photos
from travelpayouts.hotels import hotels_prices
from travelpayouts.hotels import hotels_search
from travelpayouts.hotels import hotellook_hotels
from travelpayouts.hotels import hotellook_locations
from travelpayouts.common import planes
from travelpayouts.common import routes
from travelpayouts.common import whereami
from travelpayouts.flights import search
from travelpayouts.flights import search_affiliate_results
from travelpayouts.flights import search_affiliate_start
from travelpayouts.flights import search_results
from travelpayouts.transfers import transfer_create_request
from travelpayouts.transfers import transfer_route_info
from travelpayouts.v1 import airline_directions
from travelpayouts.v1 import city_directions
from travelpayouts.v1 import prices_calendar
from travelpayouts.v1 import prices_cheap
from travelpayouts.v1 import prices_direct
from travelpayouts.v1 import prices_monthly
from travelpayouts.v2 import month_matrix
from travelpayouts.v2 import nearest_places_matrix
from travelpayouts.v2 import prices_latest
from travelpayouts.v2 import special_offers
from travelpayouts.v2 import week_matrix
from travelpayouts.v3 import prices_for_dates
from travelpayouts.weatlas import weatlas_search_prices_by_iata


def make_api_method(func):
    """
    Provides a single entry point for modifying all API methods.
    For now this is limited to allowing the client object to be modified
    with an `extra_params` keyword arg to each method, that is then used
    as the params for each web service request.

    Please note that this is an unsupported feature for advanced use only.
    It's also currently incompatibile with multiple threads, see GH #160.
    """

    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        args[0]._extra_params = kwargs.pop('extra_params', None)
        result = func(*args, **kwargs)
        try:
            del args[0]._extra_params
        except AttributeError:
            pass
        return result

    return wrapper


Client.whereami = make_api_method(whereami)
Client.countries = make_api_method(countries)
Client.cities = make_api_method(cities)
Client.airports = make_api_method(airports)
Client.airlines = make_api_method(airlines)
Client.airlines_alliances = make_api_method(airlines_alliances)
Client.planes = make_api_method(planes)
Client.routes = make_api_method(routes)
Client.currency_rates = make_api_method(currency_rates)
Client.prices_latest = make_api_method(prices_latest)
Client.month_matrix = make_api_method(month_matrix)
Client.week_matrix = make_api_method(week_matrix)
Client.nearest_places_matrix = make_api_method(nearest_places_matrix)
Client.special_offers = make_api_method(special_offers)
Client.prices_cheap = make_api_method(prices_cheap)
Client.prices_direct = make_api_method(prices_direct)
Client.prices_calendar = make_api_method(prices_calendar)
Client.prices_monthly = make_api_method(prices_monthly)
Client.airline_directions = make_api_method(airline_directions)
Client.city_directions = make_api_method(city_directions)
Client.search = make_api_method(search)
Client.search_affiliate_start = make_api_method(search_affiliate_start)
Client.search_affiliate_results = make_api_method(search_affiliate_results)
Client.search_results = make_api_method(search_results)
Client.prices_for_dates = make_api_method(prices_for_dates)
Client.statistics_fields_list = make_api_method(statistics_fields_list)
Client.statistics_execute_query = make_api_method(statistics_execute_query)
Client.statistics_bookings = make_api_method(statistics_bookings)
Client.get_user_balance = make_api_method(get_user_balance)
Client.get_user_actions_affecting_balance = make_api_method(get_user_actions_affecting_balance)
Client.get_user_next_payout = make_api_method(get_user_next_payout)
Client.get_user_payments = make_api_method(get_user_payments)
Client.get_user_actions_affecting_payment = make_api_method(get_user_actions_affecting_payment)
Client.finance_balance = make_api_method(finance_balance)
Client.finance_payments = make_api_method(finance_payments)
Client.convert_links = make_api_method(convert_links)
Client.partner_link = make_api_method(partner_link)
Client.hotels_search = make_api_method(hotels_search)
Client.hotels_prices = make_api_method(hotels_prices)
Client.hotellook_locations = make_api_method(hotellook_locations)
Client.hotels_deals = make_api_method(hotels_deals)
Client.hotellook_hotels = make_api_method(hotellook_hotels)
Client.hotels_photos = make_api_method(hotels_photos)
Client.weatlas_search_prices_by_iata = make_api_method(weatlas_search_prices_by_iata)
Client.transfer_route_info = make_api_method(transfer_route_info)
Client.transfer_create_request = make_api_method(transfer_create_request)
