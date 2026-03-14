from travelpayouts._utils import ensure_api_success
from travelpayouts._utils import format_date
from travelpayouts._utils import normalize_record

API_V3_URL = 'https://api.travelpayouts.com/aviasales/v3'


def _normalize_prices_for_dates_data(data):
    records = data.get('data')

    if isinstance(records, list):
        for record in records:
            if isinstance(record, dict):
                normalize_record(
                    record,
                    datetime_keys=('departure_at', 'return_at', 'expires_at', 'found_at'),
                )
        return

    if isinstance(records, dict):
        for record_group in records.values():
            if isinstance(record_group, dict):
                normalize_record(
                    record_group,
                    datetime_keys=('departure_at', 'return_at', 'expires_at', 'found_at'),
                )
                continue

            if not isinstance(record_group, list):
                continue

            for record in record_group:
                if isinstance(record, dict):
                    normalize_record(
                        record,
                        datetime_keys=('departure_at', 'return_at', 'expires_at', 'found_at'),
                    )


def prices_for_dates(client,
                     origin,
                     destination,
                     departure_at=None,
                     return_at=None,
                     unique=None,
                     sorting=None,
                     direct=None,
                     currency=None,
                     market=None,
                     limit=None,
                     page=1,
                     one_way=None,
                     **kwargs):
    """Returns cached prices for the selected route and dates."""
    params = {
        'origin': origin,
        'destination': destination,
        'departure_at': format_date(departure_at),
        'return_at': format_date(return_at),
        'unique': unique,
        'sorting': sorting,
        'direct': direct,
        'currency': currency,
        'market': market,
        'limit': limit,
        'page': page,
        'one_way': one_way,
    }
    params.update(kwargs)

    data = ensure_api_success(client._get(API_V3_URL + '/prices_for_dates', params))
    _normalize_prices_for_dates_data(data)
    return data
