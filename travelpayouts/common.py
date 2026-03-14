BASE_URL = 'https://www.travelpayouts.com'
API_DATA_URL = 'https://api.travelpayouts.com/data'
CURRENCY_URL = 'http://yasen.aviasales.ru/adaptors/currency.json'
SUPPORTED_LOCALES = ('en', 'ru', 'de', 'fr', 'it', 'pl', 'th')


def _normalize_locale(locale):
    if locale is None:
        return None

    return locale if locale in SUPPORTED_LOCALES else 'en'


def _data_url(resource):
    return '{}/{}.json'.format(API_DATA_URL, resource)


def _data_params(locale=None):
    normalized_locale = _normalize_locale(locale)

    if normalized_locale is None:
        return None

    return {'locale': normalized_locale}


def whereami(client, ip=None, locale=None, callback=None):
    params = {
        'locale': _normalize_locale(locale),
        'ip': ip,
        'callback': callback,
    }

    if callback:
        return client._get(BASE_URL + '/whereami', params, response_type='text')

    return client._get(BASE_URL + '/whereami', params)


def countries(client, locale=None):
    """Returns a file with a list of countries from the database.

    :rtype: list of countries
    """
    return client._get(_data_url('countries'), _data_params(locale))


def cities(client, locale=None):
    """Returns a file with a list of cities from the database.

    :rtype: list of cities
    """
    return client._get(_data_url('cities'), _data_params(locale))


def airports(client, locale=None):
    """Returns a file with a list of airports from the database.

    :rtype: list of airports
    """
    return client._get(_data_url('airports'), _data_params(locale))


def airlines(client, locale=None):
    """Returns a file with a list of airlines from the database.

    :rtype: list of airlines
    """
    return client._get(_data_url('airlines'), _data_params(locale))


def airlines_alliances(client, locale=None):
    """Returns a file with a list of alliances from the database.

    :rtype: list of alliances
    """
    return client._get(_data_url('airlines_alliances'), _data_params(locale))


def planes(client):
    """Returns a file with a list of airplanes from the database.

    :rtype: list of airplanes
    """
    return client._get(API_DATA_URL + '/planes.json')


def routes(client):
    """Returns a file with a list of routes from the database.

    :rtype: list of routes
    """
    return client._get(API_DATA_URL + '/routes.json')


def currency_rates(client):
    """Returns the current rates of popular currencies to RUB.

    :rtype: dict
    """
    return client._get(CURRENCY_URL)
