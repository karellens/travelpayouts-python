STATISTICS_V1_URL = 'https://api.travelpayouts.com/statistics/v1'
FINANCE_V2_URL = 'https://api.travelpayouts.com/finance/v2'
UTILITY_V1_URL = 'https://api.travelpayouts.com/utility/v1'


def statistics_fields_list(client, data_type=None, campaign_id=None, **params):
    """Returns the public field catalog for the statistics API."""
    query = {
        'data_type': data_type,
        'campaign_id': campaign_id,
    }
    query.update(params)
    return client._get(STATISTICS_V1_URL + '/get_fields_list', query)


def statistics_execute_query(client, payload=None, **kwargs):
    """Executes a statistics query against the current public statistics API."""
    body = payload if payload is not None else kwargs
    return client._post(STATISTICS_V1_URL + '/execute_query', json=body)


def get_user_balance(client, **params):
    """Returns the current affiliate account balance."""
    return client._get(FINANCE_V2_URL + '/get_user_balance', params)


def get_user_actions_affecting_balance(client, **params):
    """Returns balance-affecting actions from the finance API."""
    return client._get(FINANCE_V2_URL + '/get_user_actions_affecting_balance', params)


def get_user_next_payout(client, **params):
    """Returns the next payout summary."""
    return client._get(FINANCE_V2_URL + '/get_user_next_payout', params)


def get_user_payments(client, **params):
    """Returns the affiliate payout history."""
    return client._get(FINANCE_V2_URL + '/get_user_payments', params)


def get_user_actions_affecting_payment(client, payment_uuid=None, **params):
    """Returns finance actions linked to a specific payout."""
    query = dict(params)
    if payment_uuid is not None:
        query['payment_uuid'] = payment_uuid

    return client._get(FINANCE_V2_URL + '/get_user_actions_affecting_payment', query)


def convert_links(client, payload=None, **kwargs):
    """Converts Travelpayouts partner links via the current utility API."""
    body = payload if payload is not None else kwargs
    return client._post(UTILITY_V1_URL + '/convert_links', json=body)


def statistics_bookings(client, payload=None, **kwargs):
    """Compatibility alias for the current statistics query endpoint."""
    return statistics_execute_query(client, payload=payload, **kwargs)


def finance_balance(client, **params):
    """Compatibility alias for the current balance endpoint."""
    return get_user_balance(client, **params)


def finance_payments(client, **params):
    """Compatibility alias for the current payments endpoint."""
    return get_user_payments(client, **params)


def partner_link(client, payload=None, **kwargs):
    """Compatibility alias for the current link conversion endpoint."""
    return convert_links(client, payload=payload, **kwargs)
