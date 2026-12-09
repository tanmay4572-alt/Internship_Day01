
import requests
from unittest.mock import patch

from app import load_fixture
from connectors.osm import fetch


def demo_fixtures():
    print("\n" + "=" * 45)
    print("DEMO 1: PUNE FIXTURE - 3 RECORDS")
    print("=" * 45)

    load_fixture("Pune", 3)

    print("\n" + "=" * 45)
    print("DEMO 2: GOA FIXTURE - 2 RECORDS")
    print("=" * 45)

    load_fixture("Goa", 2)


def demo_city_selection():
    print("\n" + "=" * 45)
    print("DEMO 3: CITY AND QUERY SELECTION")
    print("=" * 45)

    for city in ["Pune", "Goa"]:
        print(f"\nSelected city: {city}")
        print("Selected category: restaurant")

        try:
            records = fetch(city, "restaurant", 1)
            print("Live records returned:", len(records))

        except requests.exceptions.RequestException as error:
            print("Live API unavailable:", error)
            print("No invented records added.")


def demo_timeout():
    print("\n" + "=" * 45)
    print("DEMO 4: SIMULATED TIMEOUT")
    print("=" * 45)

    with patch(
        "connectors.osm.requests.post",
        side_effect=requests.exceptions.Timeout(
            "Simulated timeout"
        )
    ):
        try:
            fetch("Pune", "restaurant", 3)

        except requests.exceptions.Timeout:
            print("Timeout detected.")
            print("Job failed safely.")
            print("No invented records added.")


def demo_429():
    print("\n" + "=" * 45)
    print("DEMO 5: SIMULATED HTTP 429")
    print("=" * 45)

    rate_limited = requests.Response()
    rate_limited.status_code = 429
    rate_limited.url = "https://overpass-api.de/api/interpreter"
    rate_limited.headers["Retry-After"] = "0"

    successful = requests.Response()
    successful.status_code = 200
    successful.url = "https://overpass-api.de/api/interpreter"
    successful._content = b'{"elements": []}'

    with patch(
        "connectors.osm.requests.post",
        side_effect=[rate_limited, successful]
    ) as mocked_post:

        with patch("connectors.osm.time.sleep"):
            records = fetch("Pune", "restaurant", 3)

        print("HTTP 429 handled.")
        print("Retry count:", mocked_post.call_count - 1)
        print("Records returned:", len(records))
        print("No invented records added.")


def main():
    print("=" * 45)
    print("GEOGRAPHIC API DISCOVERY - LIVE DEMO")
    print("=" * 45)

    demo_fixtures()
    demo_city_selection()
    demo_timeout()
    demo_429()

    print("\nDEMONSTRATION COMPLETED")


if __name__ == "__main__":
    main()
