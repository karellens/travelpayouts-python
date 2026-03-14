WEATLAS_V1_URL = 'http://api.travelpayouts.com/weatlas/v1'


def weatlas_search_prices_by_iata(client, **params):
    """Returns WeAtlas offers for the provided IATA code and date range."""
    return client._get(WEATLAS_V1_URL + '/search_prices_by_iata', params)
