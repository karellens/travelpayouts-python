import datetime

from travelpayouts.exceptions import ApiError


def format_date(value):
    if value is None:
        return None

    if isinstance(value, datetime.datetime):
        value = value.date()

    if isinstance(value, datetime.date):
        return value.strftime('%Y-%m-%d')

    return value


def parse_date(value):
    if not value:
        return None

    if isinstance(value, datetime.date) and not isinstance(value, datetime.datetime):
        return value

    return datetime.date.fromisoformat(str(value)[:10])


def parse_datetime(value):
    if not value:
        return None

    if isinstance(value, datetime.datetime):
        return value

    normalized = str(value).replace('Z', '+00:00')

    try:
        return datetime.datetime.fromisoformat(normalized)
    except ValueError:
        if 'T' in normalized:
            return datetime.datetime.strptime(
                '{:0<26.26}'.format(normalized + '.'),
                '%Y-%m-%dT%H:%M:%S.%f',
            )

        return datetime.datetime.strptime(
            '{:0<26.26}'.format(normalized + '.'),
            '%Y-%m-%d %H:%M:%S.%f',
        )


def ensure_api_success(data):
    if isinstance(data, dict) and 'success' in data and not data['success']:
        raise ApiError(data.get('error') or data.get('errors') or data)

    return data


def normalize_record(record, date_keys=(), datetime_keys=()):
    for key in date_keys:
        if key in record:
            record[key] = parse_date(record[key])

    for key in datetime_keys:
        if key in record:
            record[key] = parse_datetime(record[key])

    return record
