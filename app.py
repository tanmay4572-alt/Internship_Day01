
import json
import requests
from pathlib import Path
from connectors.osm import fetch

PROJECT_ROOT = Path(__file__).resolve().parent

# Available city-to-fixture mapping
FIXTURE_FILES = {
    "Pune": "pune.json",
    "Goa": "goa.json"
}


def get_user_input():
    """Ask the user for city, record limit, and data mode."""

    print("=" * 45)
    print("       GEOGRAPHIC API DISCOVERY")
    print("=" * 45)

    # Ask for city
    while True:
        city = input("Enter city (Pune/Goa): ").strip().title()

        if city in FIXTURE_FILES:
            break

        print("Invalid city. Please enter Pune or Goa.")

    # Ask for record limit
    while True:
        try:
            limit = int(input("Enter record limit: "))

            if limit > 0:
                break

            print("Limit must be greater than zero.")

        except ValueError:
            print("Please enter a valid whole number.")

    # Ask for fixture or live mode
    while True:
        mode = input("Select mode (fixture/live): ").strip().lower()

        if mode in ("fixture", "live"):
            break

        print("Invalid mode. Enter fixture or live.")

    return city, limit, mode


def load_fixture(city, limit):
    """Load the correct city fixture and display limited records."""

    fixture_file = FIXTURE_FILES[city]
    fixture_path = PROJECT_ROOT / "fixtures" / fixture_file

    with open(fixture_path, "r", encoding="utf-8") as file:
        fixture_data = json.load(file)

    records = fixture_data["records"][:limit]

    print("\nFIXTURE DEMONSTRATION")
    print("City:", city)
    print("Fixture:", fixture_data["fixture"])
    print("Fixture file:", fixture_file)
    print("Source:", fixture_data["source"])
    print("Requested limit:", limit)
    print("Records displayed:", len(records))

    for record in records:
        print("\n--------------------")
        print("Source ID:", record["source_id"])
        print("Name:", record["name"])
        print("Category:", record["category"])
        print("Attribution:", record["attribution"])


def fetch_live_data(city, limit):
    """Fetch live records from OpenStreetMap."""

    category = "restaurant"

    print("\nLIVE OPENSTREETMAP DEMONSTRATION")
    print("City:", city)
    print("Category:", category)
    print("Requested limit:", limit)

    try:
        records = fetch(city, category, limit)

        print("Live records retrieved:", len(records))

        for record in records:
            print("\n--------------------")
            print("Source ID:", record["source_id"])
            print("Name:", record["name"])
            print("Latitude:", record["latitude"])
            print("Longitude:", record["longitude"])
            print("Attribution:", record["attribution"])

    except requests.exceptions.RequestException as error:
        print("\nAPI REQUEST FAILED:", error)
        print("No invented records were added.")

    except Exception as error:
        print("\nAPPLICATION ERROR:", error)


def main():
    city, limit, mode = get_user_input()

    print("\nSelected city:", city)
    print("Selected limit:", limit)
    print("Selected mode:", mode)

    if mode == "fixture":
        load_fixture(city, limit)

    elif mode == "live":
        fetch_live_data(city, limit)


if __name__ == "__main__":
    main()
