.. begin_intro

TravelPayouts
=============

.. image:: https://badge.fury.io/py/travelpayouts.svg
    :target: https://badge.fury.io/py/travelpayouts

`TravelPayouts API <https://support.travelpayouts.com/hc/en-us/categories/200358578-API-and-data>`__ wrapper.

.. end_intro

.. begin_installation

Installation
------------

The recommended way to install is via `pip <http://pypi.python.org/pypi/pip>`_

.. code-block:: bash

   $ pip install travelpayouts

.. end_installation

Development
-----------

Install the project in editable mode when working on the repository itself:

.. code-block:: bash

   $ pip install -e .

Build source and wheel distributions with:

.. code-block:: bash

   $ python setup.py sdist bdist_wheel

Testing
-------

Run the unit test suite with:

.. code-block:: bash

   $ python -m unittest discover -v

Run a single test module with:

.. code-block:: bash

   $ python -m unittest tests.test_utils -v

Run a single test with:

.. code-block:: bash

   $ python -m unittest tests.test_utils.UtilsTests.test_format_date_formats_date_and_datetime -v

.. begin_usage

Usage
---------------

.. code-block:: python

    from travelpayouts import Client

    client = Client('TOKEN', 'MARKER')

    client.countries(locale='en')
    client.prices_latest(origin='MOW', destination='HKT', period_type='year')
    client.prices_for_dates(origin='MOW', destination='HKT', departure_at='2026-05')
    client.statistics_fields_list()
    client.request('GET', '/statistics/v1/get_fields_list')


How the wrapper is organized
^^^^^^^^^^^^^^^^^^^^^^^^^^^^

- ``Client`` is the only public entry point exported by the package.
- ``travelpayouts/client.py`` owns the HTTP transport layer and dynamically registers endpoint functions on ``Client`` via ``make_api_method(...)``.
- API methods are grouped by family in ``common.py``, ``v1.py``, ``v2.py``, ``v3.py``, ``flights.py``, ``affiliate.py``, ``hotels.py``, ``transfers.py``, and ``weatlas.py``.
- ``travelpayouts/_utils.py`` contains shared helpers for date formatting/parsing and for normalizing API responses after fetches.


Entrypoints
^^^^^^^^^^^^^^^

Reference data and utility routes:

- `whereami <https://support.travelpayouts.com/hc/en-us/articles/205895898-How-to-determine-the-user-s-location-by-IP-address>`_

- `countries <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_countries>`_

- `cities <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_city>`_

- `airports <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_airport>`_

- `airlines <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_airline>`_

- `airlines_alliances <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_alliance>`_

- `planes <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_airplane>`_

- `routes <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#data_of_routes>`_

- ``currency_rates``

Flight Data API v1:

- ``prices_cheap``

- ``prices_direct``

- ``prices_calendar``

- ``prices_monthly``

- ``airline_directions``

- ``city_directions``

Flight Data API v2:

- `prices_latest <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#the_prices_for_the_airline_tickets>`_

- `month_matrix <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#the_calendar_of_prices_for_a_month>`_

- `week_matrix <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#the_calendar_of_prices_for_a_week>`_

- `nearest_places_matrix <https://support.travelpayouts.com/hc/en-us/articles/203956163-Travel-insights-with-Travelpayouts-Data-API#the_prices_for_the_alternative_directions>`_

- ``special_offers``

Flight Data API v3:

- ``prices_for_dates``

`Flights <https://support.travelpayouts.com/hc/en-us/articles/203956173-Flights-search-API-Real-time-and-multi-city-search#03>`_:

- ``search``

- ``search_affiliate_start``

- ``search_affiliate_results``

- ``search_results``

Affiliate and partner APIs:

- ``statistics_fields_list``

- ``statistics_execute_query``

- ``statistics_bookings``

- ``get_user_balance``

- ``get_user_actions_affecting_balance``

- ``get_user_next_payout``

- ``get_user_payments``

- ``get_user_actions_affecting_payment``

- ``finance_balance``

- ``finance_payments``

- ``convert_links``

- ``partner_link``

Compatibility aliases over the current affiliate routes:

- ``statistics_bookings`` -> ``statistics_execute_query``

- ``finance_balance`` -> ``get_user_balance``

- ``finance_payments`` -> ``get_user_payments``

- ``partner_link`` -> ``convert_links``

Hotels and other vertical APIs:

- ``hotels_search``

- ``hotels_prices``

- ``hotellook_locations``

- ``hotels_deals``

- ``hotellook_hotels``

- ``hotels_photos``

- ``weatlas_search_prices_by_iata``

- ``transfer_route_info``

- ``transfer_create_request``

Generic request access:

- ``request`` can be used to call public or partner-specific Travelpayouts routes directly when you already have the exact path and schema from official documentation.

Notes
^^^^^^^^^^^^^^^

- ``Client.request(...)`` is the generic escape hatch for documented routes that do not yet have a dedicated typed wrapper.
- Reference dataset methods follow the current ``/data/*.json`` routes and optionally pass ``locale`` as a query parameter. Example: ``client.countries(locale='en')``.
- ``special_offers`` returns the XML payload from the API as text.
- ``prices_for_dates`` uses the current ``/aviasales/v3/prices_for_dates`` route.
- ``search`` wraps the legacy ``/v1/flight_search`` route; ``search_affiliate_start`` and ``search_affiliate_results`` wrap the newer ``tickets-api`` affiliate search surface.
- ``search_results`` accepts either ``search_uuid`` or ``search_id``.
- ``hotels_photos`` is a compatibility helper over ``hotellook_hotels``.
- Car rentals are provided through DiscoverCars partner APIs and still require partner-specific documentation. For those routes, use ``client.request(...)`` once you have the official endpoint schema from your Travelpayouts account.

.. end_usage
