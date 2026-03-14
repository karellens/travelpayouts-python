from travelpayouts._utils import ensure_api_success
from travelpayouts._utils import format_date
from travelpayouts._utils import normalize_record

API_V1_URL = 'https://api.travelpayouts.com/v1'


def _normalize_nested_price_data(node):
    if isinstance(node, dict):
        if 'price' in node or 'flight_number' in node or 'departure_at' in node:
            normalize_record(
                node,
                datetime_keys=('departure_at', 'return_at', 'expires_at', 'found_at'),
            )
            return node

        for value in node.values():
            _normalize_nested_price_data(value)

    elif isinstance(node, list):
        for item in node:
            _normalize_nested_price_data(item)

    return node


def prices_cheap(client,
                 origin,
                 destination='-',
                 depart_date=None,
                 return_date=None,
                 page=None,
                 currency='rub'):
    params = {
        'origin': origin,
        'destination': destination,
        'depart_date': format_date(depart_date),
        'return_date': format_date(return_date),
        'page': page,
        'currency': currency,
    }
    data = ensure_api_success(client._get(API_V1_URL + '/prices/cheap', params))
    _normalize_nested_price_data(data.get('data', {}))
    return data


def prices_direct(client,
                  origin,
                  destination='-',
                  depart_date=None,
                  return_date=None,
                  currency='rub'):
    params = {
        'origin': origin,
        'destination': destination,
        'depart_date': format_date(depart_date),
        'return_date': format_date(return_date),
        'currency': currency,
    }
    data = ensure_api_success(client._get(API_V1_URL + '/prices/direct', params))
    _normalize_nested_price_data(data.get('data', {}))
    return data


def prices_calendar(client,
                    origin,
                    destination,
                    departure_date=None,
                    depart_date=None,
                    return_date=None,
                    calendar_type='departure_date',
                    length=None,
                    currency='rub'):
    departure_value = departure_date if departure_date is not None else depart_date
    if departure_value is None:
        raise ValueError('departure_date or depart_date is required')

    params = {
        'origin': origin,
        'destination': destination,
        'depart_date': format_date(departure_value),
        'return_date': format_date(return_date),
        'calendar_type': calendar_type,
        'length': length,
        'currency': currency,
    }
    data = ensure_api_success(client._get(API_V1_URL + '/prices/calendar', params))
    _normalize_nested_price_data(data.get('data', {}))
    return data


def prices_monthly(client, origin, destination, currency='rub'):
    params = {
        'origin': origin,
        'destination': destination,
        'currency': currency,
    }
    data = ensure_api_success(client._get(API_V1_URL + '/prices/monthly', params))
    _normalize_nested_price_data(data.get('data', {}))
    return data


def airline_directions(client, airline_code, limit=None):
    params = {
        'airline_code': airline_code,
        'limit': limit,
    }
    return ensure_api_success(client._get(API_V1_URL + '/airline-directions', params))


def city_directions(client, origin, currency='rub'):
    params = {
        'origin': origin,
        'currency': currency,
    }
    data = ensure_api_success(client._get(API_V1_URL + '/city-directions', params))
    _normalize_nested_price_data(data.get('data', {}))
    return data
