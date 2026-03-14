HOTELS_V2_URL = 'https://api.travelpayouts.com/hotels/v2'
HOTELLOOK_STATIC_V2_URL = 'https://api.travelpayouts.com/hotellook_static/v2'


def hotels_search(client, **params):
    """Searches hotels through the public hotels API."""
    return client._get(HOTELS_V2_URL + '/search', params)


def hotels_prices(client, **params):
    """Returns hotel prices through the public hotels API."""
    return client._get(HOTELS_V2_URL + '/prices', params)


def hotellook_locations(client, **params):
    """Returns hotellook location data for autocomplete and lookups."""
    return client._get(HOTELLOOK_STATIC_V2_URL + '/locations', params)


def hotels_deals(client, **params):
    """Returns public hotel deal data."""
    return client._get(HOTELS_V2_URL + '/deals', params)


def hotellook_hotels(client, **params):
    """Returns hotellook hotel records, including photo metadata."""
    return client._get(HOTELLOOK_STATIC_V2_URL + '/hotels', params)


def hotels_photos(client, **params):
    """Compatibility helper for the hotellook hotel details route."""
    return hotellook_hotels(client, **params)
