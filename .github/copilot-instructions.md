# GitHub Copilot Instructions

## Build and test commands

- Install in editable mode: `pip install -e .`
- Build source and wheel distributions: `python setup.py sdist bdist_wheel`
- Run the full unit test suite: `python -m unittest discover -v`
- Run a single test module: `python -m unittest tests.test_utils -v`
- Run a single test: `python -m unittest tests.test_utils.UtilsTests.test_format_date_formats_date_and_datetime -v`

## High-level architecture

- The public library surface is the `travelpayouts.Client` class. `travelpayouts/__init__.py` only exports `Client`, so users access the wrapper through instance methods rather than importing endpoint modules directly.
- `travelpayouts/client.py` is both the transport layer and the method registry. `_request()` centralizes header setup, query param normalization, JSON/text handling, and `ApiError` creation. Endpoint functions are imported into this file and attached to `Client` with `make_api_method(...)` at import time.
- Endpoint modules are organized by API family:
  - `common.py` for datasets and utility routes like `whereami`
  - `v1.py`, `v2.py`, `v3.py` for flight data endpoints
  - `flights.py` for flight search and tickets affiliate search
  - `affiliate.py`, `hotels.py`, `transfers.py`, `weatlas.py` for partner and vertical APIs
- `_utils.py` is the shared normalization layer. Wrappers use `format_date()` for outbound params, `ensure_api_success()` for APIs that return `{"success": false}`, and `normalize_record()` / local normalization helpers to convert date and datetime strings after fetches.
- `Client.request()` is the generic escape hatch for documented routes that do not yet have a dedicated typed wrapper.

## Key conventions

- When adding a new API method, define it as a free function with `client` as the first argument, place it in the relevant endpoint module, import it in `travelpayouts/client.py`, and register it with `Client.method_name = make_api_method(function)`. Update `README.rst` when the public surface changes.
- Keep current route shapes aligned with the latest public API mapping used in this repository:
  - dataset endpoints use `/data/*.json` and pass `locale` as an optional query parameter
  - `prices_for_dates` uses `https://api.travelpayouts.com/aviasales/v3/prices_for_dates`
  - current affiliate routes live under `/statistics/v1`, `/finance/v2`, and `/utility/v1/convert_links`
- Some exported names are intentional compatibility aliases over newer routes: `statistics_bookings`, `finance_balance`, `finance_payments`, `partner_link`, and `hotels_photos`. Preserve those aliases unless you are deliberately changing the public API.
- Not every endpoint returns JSON. `special_offers()` is XML and should request text with `Accept: application/xml`. `whereami()` returns text when `callback` is provided and JSON otherwise.
- Flight search signing is part of the contract. `travelpayouts/flights.py` builds the MD5 signature from `token + ':' + sorted_glue(body)`, keeps boolean values as lowercase `true`/`false`, and uses `BUSINESS_CLASS = 'C'`.
- `make_api_method()` temporarily writes `_extra_params` onto the `Client` instance to support per-call query injection. This is the reason the client is not thread-safe.
- Tests in this repo use stdlib `unittest` and `unittest.mock`, and current tests focus on helper logic and mocked transport behavior rather than live API calls.
