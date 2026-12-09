## Geographic API Discovery

### Objective

Build a Python connector to discover geographic data from OpenStreetMap using the Overpass API.

### Implementation

- Connector: `connectors/osm.py`
- Function: `fetch(city, category, limit)`
- Geographic configuration: `CITY_BOUNDS`
- Category mapping: `CATEGORY_TAGS`
- Sample data: `fixtures/pune.json` and `fixtures/goa.json`

### Testing

Fixture A contains 3 Pune sample records.

Fixture B contains 2 Goa sample records.

The tests verify fixture loading and city-specific query configuration.

### Error Handling

- Request timeout is configured.
- HTTP errors are checked using `raise_for_status()`.
- HTTP 429 and 5xx responses use controlled retry behavior.
- Failed requests do not create invented records.

### Attribution

Live geographic data is sourced from OpenStreetMap.

Attribution: © OpenStreetMap contributors

OpenStreetMap data is available under the Open Database License (ODbL).

https://www.openstreetmap.org/copyright

Fixture data is sample data and is not verified live OSM data.