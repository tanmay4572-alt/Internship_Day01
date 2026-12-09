
import json
import time
from pathlib import Path

import requests


OVERPASS_URL = "https://overpass-api.de/api/interpreter"


# Bounding boxes:
# south, west, north, east
CITY_BOUNDS = {
    "pune": (18.40, 73.70, 18.65, 74.00),
    "goa": (15.30, 73.70, 15.60, 74.00),
}


# Category mapped to documented OSM tags
CATEGORY_TAGS = {
    "hospital": ("amenity", "hospital"),
    "restaurant": ("amenity", "restaurant"),
    "school": ("amenity", "school"),
    "park": ("leisure", "park"),
}


def load_fixture(city):
    """Load sample data for the selected city."""

    fixture_dir = (
        Path(__file__).resolve().parent.parent / "fixtures"
    )

    filename = f"{city.lower()}.json"
    fixture_path = fixture_dir / filename

    with fixture_path.open("r", encoding="utf-8") as file:
        return json.load(file)


def build_query(city, category, limit):
    """Build a bounded Overpass query."""

    city_key = city.lower()

    if city_key not in CITY_BOUNDS:
        raise ValueError(f"Unsupported city: {city}")

    if category not in CATEGORY_TAGS:
        raise ValueError(f"Unsupported category: {category}")

    if not isinstance(limit, int) or limit <= 0:
        raise ValueError("limit must be a positive integer")

    south, west, north, east = CITY_BOUNDS[city_key]
    tag_key, tag_value = CATEGORY_TAGS[category]

    bbox = f"{south},{west},{north},{east}"

    query = f"""
    [out:json][timeout:25];
    (
      node["{tag_key}"="{tag_value}"]({bbox});
      way["{tag_key}"="{tag_value}"]({bbox});
      relation["{tag_key}"="{tag_value}"]({bbox});
    );
    out center {limit};
    """

    return query


def fetch(city, category, limit):
    """
    Fetch records from the Overpass API.

    Returns a list of geographic records.
    Raises an error if the request fails.
    """

    query = build_query(city, category, limit)

    # At most two attempts
    for attempt in range(2):

        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            headers={
                "User-Agent": "Internship-Geographic-API-Discovery/1.0"
            },
            timeout=(5, 30),
        )

        # Handle rate limits and server errors
        if response.status_code == 429 or response.status_code >= 500:

            if attempt == 1:
                response.raise_for_status()

            retry_after = response.headers.get("Retry-After")

            if retry_after and retry_after.isdigit():
                delay = min(int(retry_after), 30)
            else:
                delay = 2

            print(
                f"HTTP {response.status_code}. "
                f"Waiting {delay} seconds before retry."
            )

            time.sleep(delay)
            continue

        # Raise error for other unsuccessful HTTP responses
        response.raise_for_status()
        break

    payload = response.json()
    elements = payload.get("elements", [])

    records = []

    for element in elements:

        tags = element.get("tags", {})
        center = element.get("center", {})

        lat = element.get("lat", center.get("lat"))
        lon = element.get("lon", center.get("lon"))

        records.append({
            "id": f"osm-{element['type']}-{element['id']}",
            "source": "OpenStreetMap",
            "source_id": element["id"],
            "osm_type": element["type"],
            "name": tags.get("name", "Unnamed"),
            "category": category,
            "lat": lat,
            "lon": lon,
            "attribution": "© OpenStreetMap contributors",
        })

    # Never return more than the requested limit
    return records[:limit]

    for attempt in range(2):

        response = requests.post(
            OVERPASS_URL,
            data={"data": query},
            headers={
                "User-Agent": "Internship-Geographic-API-Discovery/1.0"
            },
            timeout=(5, 30),
        )

        if response.status_code == 429 or response.status_code >= 500:

            if attempt == 1:
                response.raise_for_status()

            retry_after = response.headers.get("Retry-After")

            if retry_after and retry_after.isdigit():
                delay = min(int(retry_after), 30)
            else:
                delay = 2

            print(f"Waiting {delay} seconds before retry")

            time.sleep(delay)
            continue

        response.raise_for_status()
        break
