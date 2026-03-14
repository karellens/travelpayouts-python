import hashlib


API_V1_URL = 'https://api.travelpayouts.com/v1'
TICKETS_API_URL = 'https://tickets-api.travelpayouts.com/search/affiliate'
ECONOMY_CLASS = 'Y'
BUSINESS_CLASS = 'C'


def _signature_value(value):
    if isinstance(value, bool):
        return 'true' if value else 'false'

    return str(value)


def _sorted_glue(od):
    vals = []
    for key, value in sorted(od.items()):
        if isinstance(value, dict):
            vals.append(_sorted_glue(value))
        elif isinstance(value, list):
            for one in value:
                if isinstance(one, dict):
                    vals.append(_sorted_glue(one))
                else:
                    vals.append(_signature_value(one))
        else:
            vals.append(_signature_value(value))

    return ':'.join(vals)


def _signature(body, token):
    digest = hashlib.md5()
    digest.update((token + ':' + _sorted_glue(body)).encode('utf-8'))
    return digest.hexdigest()


def _affiliate_headers(client, host=None, user_ip=None, signature=None, headers=None):
    request_headers = {}

    if host:
        request_headers['X-Real-Host'] = host
    if user_ip:
        request_headers['X-User-IP'] = user_ip
    if client.token:
        request_headers['X-Affiliate-User-Id'] = client.token
    if signature:
        request_headers['X-Signature'] = signature
    if headers:
        request_headers.update(headers)

    return request_headers or None


def search(client,
           segments,
           passengers,
           host,
           user_ip,
           locale='en',
           trip_class=ECONOMY_CLASS,
           currency='usd',
           know_english=False):
    passengers = {
        key: passengers[key]
        for key in passengers.keys()
        if key in ['adults', 'children', 'infants']
    }

    body = {
        'segments': segments,
        'passengers': passengers,
        'host': host,
        'user_ip': user_ip,
        'locale': locale,
        'trip_class': trip_class,
        'currency': currency,
        'marker': client.marker,
    }

    if know_english:
        body['know_english'] = know_english

    body['signature'] = _signature(body, client.token)
    return client._post(API_V1_URL + '/flight_search', json=body)


def search_affiliate_start(client,
                           segments,
                           passengers,
                           host,
                           user_ip,
                           locale='en',
                           trip_class=ECONOMY_CLASS,
                           currency='usd',
                           know_english=False,
                           marker=None,
                           signature=None,
                           headers=None,
                           **kwargs):
    passengers = {
        key: passengers[key]
        for key in passengers.keys()
        if key in ['adults', 'children', 'infants']
    }

    body = {
        'segments': segments,
        'passengers': passengers,
        'host': host,
        'user_ip': user_ip,
        'locale': locale,
        'trip_class': trip_class,
        'currency': currency,
        'marker': marker or client.marker,
    }

    if know_english:
        body['know_english'] = know_english

    body.update(kwargs)

    request_signature = signature
    if request_signature is None and client.token and body.get('marker'):
        request_signature = _signature(body, client.token)

    if request_signature is not None:
        body.setdefault('signature', request_signature)

    return client._post(
        TICKETS_API_URL + '/start',
        json=body,
        headers=_affiliate_headers(
            client,
            host=host,
            user_ip=user_ip,
            signature=request_signature,
            headers=headers,
        ),
    )


def search_results(client, search_uuid=None, search_id=None):
    if search_uuid is None and search_id is None:
        raise TypeError('search_uuid or search_id is required')

    params = {}
    if search_uuid is not None:
        params['uuid'] = search_uuid
    if search_id is not None:
        params['search_id'] = search_id

    return client._get(API_V1_URL + '/flight_search_results', params)


def search_affiliate_results(client,
                             search_id,
                             host=None,
                             user_ip=None,
                             signature=None,
                             headers=None,
                             **params):
    query = {'search_id': search_id}
    query.update(params)

    request_signature = signature
    if request_signature is None and client.token:
        request_signature = _signature(query, client.token)

    return client._get(
        TICKETS_API_URL + '/results',
        query,
        headers=_affiliate_headers(
            client,
            host=host,
            user_ip=user_ip,
            signature=request_signature,
            headers=headers,
        ),
    )
