
import json
import time
from pathlib import Path

import requests


# 1. Overpass API endpoint
OVERPASS_URL = "https://overpass-api.de/api/interpreter"

# 2. Request timeout in seconds
REQUEST_TIMEOUT = 30

# 3. Load OSM configuration
PROJECT_ROOT = Path(__file__).resolve().parent.parent
CONFIG_PATH = PROJECT_ROOT / "config" / "osm_mapping.json"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    CONFIG = json.load(file)


def fetch(city, category, limit):

    # 4. Validate requested limit
    if not isinstance(limit, int) or isinstance(limit, bool) or limit <= 0:
        raise ValueError("Limit must be a positive integer")

    # 5. Select city configuration
    city_names = {
        name.lower(): name
        for name in CONFIG["cities"]
    }

    city_key = city_names.get(city.strip().lower())

    if city_key is None:
        raise ValueError(f"Unsupported city: {city}")

    bbox = CONFIG["cities"][city_key]["bbox"]

    # 6. Select category mapping
    category_names = {
        name.lower(): name
        for name in CONFIG["categories"]
    }

    category_key = category_names.get(category.strip().lower())

    if category_key is None:
        raise ValueError(f"Unsupported category: {category}")

    tag = CONFIG["categories"][category_key]

    tag_key = tag["key"]
    tag_value = tag["value"]

    south, west, north, east = bbox

    # 7. Build bounded Overpass query
    query = f"""
    [out:json][timeout:25];
    (
      node["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      way["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
      relation["{tag_key}"="{tag_value}"]({south},{west},{north},{east});
    );
    out center tags;
    """

    # 8. Send request with controlled retry
    for attempt in range(2):

        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            headers={
                "User-Agent": "Day03GeographicAPI/1.0"
            },
            timeout=REQUEST_TIMEOUT
        )

        try:
            response.raise_for_status()

        except requests.exceptions.HTTPError:

            status = response.status_code

            if attempt == 0 and (
                status == 429 or 500 <= status <= 599
            ):
                retry_after = response.headers.get("Retry-After")

                try:
                    delay = float(retry_after) if retry_after else (
                        5 if status == 429 else 2
                    )
                except ValueError:
                    delay = 5 if status == 429 else 2

                print(
                    f"HTTP {status}. Waiting {delay} seconds before one retry."
                )

                time.sleep(delay)
                continue

            raise

        break

    # 9. Convert API response into JSON data
    data = response.json()

    elements = data.get("elements", [])

    # 10. Extract records and enforce requested limit
    records = []

    for element in elements:

        tags = element.get("tags", {})

        # Nodes contain direct coordinates.
        # Ways and relations may contain center coordinates.
        coordinates = element.get("center", element)

        latitude = coordinates.get("lat")
        longitude = coordinates.get("lon")

        if latitude is None or longitude is None:
            continue

        record = {
            "source_id": f"{element['type']}/{element['id']}",
            "source": "OpenStreetMap",
            "name": tags.get("name"),
            "city": city_key,
            "category": category_key,
            "latitude": latitude,
            "longitude": longitude,
            "tags": tags,
            "attribution": "© OpenStreetMap contributors"
        }

        records.append(record)

        if len(records) >= limit:
            break

    return records
