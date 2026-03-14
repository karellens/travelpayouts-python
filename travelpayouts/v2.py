import datetime

from travelpayouts._utils import ensure_api_success
from travelpayouts._utils import format_date
from travelpayouts._utils import normalize_record

API_V2_URL = 'https://api.travelpayouts.com/v2'


def _normalize_v2_prices(records):
    for record in records:
        normalize_record(
            record,
            date_keys=('depart_date', 'return_date'),
            datetime_keys=('found_at',),
        )

    return records


def _normalize_nearest_places(data):
    prices = data.get('prices', [])
    for record in prices:
        normalize_record(
            record,
            date_keys=('depart_date', 'return_date'),
            datetime_keys=('found_at',),
        )

    return data


def prices_latest(client,
                  currency='usd',
                  origin=None,
                  destination=None,
                  beginning_of_period=None,
                  period_type='month',
                  one_way=False,
                  page=1,
                  limit=30,
                  show_to_affiliates=True,
                  sorting='price',
                  trip_class=0,
                  trip_duration=None):
    """Returns the prices found by users during the most recent 48 hours."""
    params = {
        'currency': currency,
        'origin': origin,
        'destination': destination,
        'period_type': period_type,
        'one_way': one_way,
        'page': page,
        'limit': limit,
        'show_to_affiliates': show_to_affiliates,
        'sorting': sorting,
        'trip_class': trip_class,
        'trip_duration': trip_duration,
    }

    if beginning_of_period is None and period_type == 'month':
        params['beginning_of_period'] = datetime.date.today().replace(day=1)
    else:
        params['beginning_of_period'] = format_date(beginning_of_period)

    data = ensure_api_success(client._get(API_V2_URL + '/prices/latest', params))
    _normalize_v2_prices(data.get('data', []))
    return data


def month_matrix(client,
                 currency='usd',
                 origin=None,
                 destination=None,
                 show_to_affiliates=True,
                 month=None):
    """Brings back the prices for each day of a month, grouped together by number of transfers."""
    params = {
        'currency': currency,
        'origin': origin,
        'destination': destination,
        'show_to_affiliates': show_to_affiliates,
    }

    if month is None:
        params['month'] = datetime.date.today().replace(day=1)
    else:
        params['month'] = format_date(month)

    data = ensure_api_success(client._get(API_V2_URL + '/prices/month-matrix', params))
    _normalize_v2_prices(data.get('data', []))
    return data


def week_matrix(client,
                currency='usd',
                origin=None,
                destination=None,
                show_to_affiliates=True,
                depart_date=None,
                return_date=None):
    """Brings back the prices for the nearest dates to the target ones."""
    params = {
        'currency': currency,
        'origin': origin,
        'destination': destination,
        'show_to_affiliates': show_to_affiliates,
        'depart_date': format_date(depart_date),
        'return_date': format_date(return_date),
    }

    data = ensure_api_success(client._get(API_V2_URL + '/prices/week-matrix', params))
    _normalize_v2_prices(data.get('data', []))
    return data


def nearest_places_matrix(client,
                          currency='usd',
                          origin=None,
                          destination=None,
                          limit=1,
                          show_to_affiliates=True,
                          depart_date=None,
                          return_date=None,
                          flexibility=0,
                          distance=1):
    """Brings back the prices for directions between the nearest target cities."""
    params = {
        'currency': currency,
        'origin': origin,
        'destination': destination,
        'limit': limit,
        'show_to_affiliates': show_to_affiliates,
        'depart_date': format_date(depart_date),
        'return_date': format_date(return_date),
        'flexibility': flexibility,
        'distance': distance,
    }

    data = client._get(API_V2_URL + '/prices/nearest-places-matrix', params)
    return _normalize_nearest_places(data)


def special_offers(client):
    """Returns the recent special offers from airlines in XML format."""
    return client._get(
        API_V2_URL + '/prices/special-offers',
        response_type='text',
        headers={'Accept': 'application/xml'},
    )
