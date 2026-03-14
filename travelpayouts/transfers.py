GETTRANSFER_API_URL = 'https://gettransfer.com/api'


def transfer_route_info(client, **params):
    """Returns transfer route availability and pricing."""
    return client._get(GETTRANSFER_API_URL + '/route_info', params)


def transfer_create_request(client, payload=None, **kwargs):
    """Creates a transfer request with the GetTransfer API."""
    body = payload if payload is not None else kwargs
    return client._post(GETTRANSFER_API_URL + '/create_request', json=body)
