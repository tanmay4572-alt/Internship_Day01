
# Geographic API Discovery

## Project Overview

This project demonstrates the use of the OpenStreetMap (OSM) Overpass API to discover geographic information for selected cities.

The application allows users to select a city, category, record limit, and data mode. It supports both fixture-based demonstrations and live API requests.

The project was developed as part of the Day03 Geographic API Discovery task.

## Objectives

- Learn how to use the Python Requests library.
- Understand API query parameters and JSON responses.
- Use request timeouts and HTTP error handling.
- Build bounded Overpass API queries.
- Select geographic locations using configured bounding boxes.
- Map categories to OpenStreetMap tags.
- Handle HTTP 429 and 5xx errors using controlled retries.
- Enforce the requested record limit.
- Avoid generating fake records when API requests fail.
- Follow OpenStreetMap attribution and licence requirements.

## Project Structure

```text
Day03_Geographic_API/
│
├── app.py
├── demo.py
├── README.md
├── requirements.txt
│
├── config/
│   └── osm_mapping.json
│
├── connectors/
│   └── osm.py
│
├── fixtures/
│   ├── pune.json
│   └── goa.json
│
├── tests/
│   └── test_osm.py
│
└── evidence/
```

## Technologies Used

- Python
- Requests
- JSON
- OpenStreetMap
- Overpass API
- Python unittest

## API Information

The application uses the OpenStreetMap Overpass API.

API endpoint:

https://overpass-api.de/api/interpreter

The API is used to retrieve geographic elements such as nodes, ways, and relations based on selected city boundaries and category tags.

## Implementation Details

### 1. API Connector

The file `connectors/osm.py` contains the main API connector.

It implements the function:

```python
fetch(city, category, limit)
```

This function:

- Validates the requested record limit.
- Selects the configured city bounding box.
- Selects the appropriate OSM category tag.
- Builds a bounded Overpass query.
- Sends an HTTP request using the Requests library.
- Applies a request timeout.
- Handles HTTP errors.
- Extracts geographic records from the JSON response.
- Returns no more than the requested number of records.

### 2. City Configuration

The file `config/osm_mapping.json` contains the configured geographic bounding boxes for the pilot cities.

Supported cities:

- Pune
- Goa

The selected city determines the bounding box used in the Overpass query.

### 3. Category Mapping

Categories are mapped to documented OpenStreetMap tags.

For example, the restaurant category uses the OSM tag:

```text
amenity=restaurant
```

The mapping is stored in the configuration file rather than being hardcoded throughout the application.

### 4. Fixture Mode

The application supports fixture mode for reliable demonstrations without depending on the live API.

Fixture files:

- `fixtures/pune.json`
- `fixtures/goa.json`

The Pune fixture demonstrates 3 records, and the Goa fixture demonstrates 2 records.

Changing the selected city loads the corresponding fixture.

### 5. Live Mode

Live mode sends requests to the Overpass API and displays the returned geographic records.

Live record counts may vary depending on the API response and available OpenStreetMap data.

If the API request fails or times out, the application reports the failure and does not invent records.

### 6. Error Handling and Retry

The connector uses a request timeout to prevent indefinite waiting.

It handles HTTP 429 and 5xx responses using a controlled retry policy.

The implementation performs at most one retry for eligible HTTP errors and waits before retrying.

Other request failures are reported without generating fake data.

## Demonstration

Run the interactive application:

```powershell
python app.py
```

The application asks for:

1. City: Pune or Goa
2. Record limit
3. Mode: fixture or live

Run the demonstration script:

```powershell
python demo.py
```

The demonstration covers:

- Pune fixture with 3 records
- Goa fixture with 2 records
- City-specific query selection
- Simulated timeout
- Simulated HTTP 429
- Controlled retry behavior

## Unit Testing

The project includes automated tests in:

```text
tests/test_osm.py
```

Run the tests using:

```powershell
python -m unittest tests/test_osm.py -v
```

The tests verify:

- HTTP 429 controlled retry
- HTTP 503 controlled retry
- Correct Goa hospital query selection
- Record limit enforcement
- Timeout handling without invented records

All five unit tests passed during verification.

## OpenStreetMap Attribution and Licence

Geographic data is provided by OpenStreetMap contributors.

Attribution:

© OpenStreetMap contributors

OpenStreetMap data is available under the Open Database Licence (ODbL).

For more information:

https://www.openstreetmap.org/copyright

## Learning Resources

Python Requests documentation:

https://requests.readthedocs.io/en/latest/user/quickstart/

Overpass API documentation:

https://wiki.openstreetmap.org/wiki/Overpass_API

OpenStreetMap copyright and licence:

https://www.openstreetmap.org/copyright

## Conclusion

This project demonstrates how to build a Python application that retrieves geographic information from the OpenStreetMap Overpass API.

It includes configurable geographic queries, category mapping, fixture and live modes, record limits, timeout handling, controlled retries, automated tests, and proper data attribution.
