# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

Python wrapper for Travelpayouts API - affiliate platform for travel services (flights, hotels). Provides access to flight search, pricing data, and reference information (airports, airlines, routes).

## Development Commands

```bash
# Install in development mode
pip install -e .

# Build package
python setup.py sdist bdist_wheel

# Upload to PyPI
twine upload dist/*
```

## Architecture

### Entry Point
- `Client(token, marker)` - main class in `client.py`
- API methods attached via `make_api_method` decorator at module load time

### API Modules

| Module | Purpose | Methods |
|--------|---------|---------|
| `common.py` | Reference data | whereami, countries, cities, airports, airlines, planes, routes |
| `v2.py` | Pricing API | prices_latest, month_matrix, week_matrix, nearest_places_matrix |
| `flights.py` | Flight search | search (POST with signature), search_results |
| `v1.py` | V1 API | NOT IMPLEMENTED (stub functions) |

### Adding New API Methods

1. Create function in appropriate module with `client` as first parameter
2. Import in `client.py`
3. Attach to Client class: `Client.method_name = make_api_method(function)`
4. Add to `__all__` if needed

### Signature Generation (Flights API)
Flights search requires MD5 signature: `hashlib.md5(token + ':' + sorted_params_glue)`

## Key Files

- `travelpayouts/client.py` - Client class, HTTP methods (_get, _post), method registration
- `travelpayouts/v2.py` - Fully implemented pricing methods with date parsing
- `travelpayouts/flights.py` - Flight search with signature generation
- `travelpayouts/exceptions.py` - ApiError exception

## Known Issues

- V1 API methods (`prices_cheap`, `prices_direct`, `prices_calendar`, etc.) are stubs
- Not thread-safe (GH #160)
