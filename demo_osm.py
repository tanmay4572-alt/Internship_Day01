
from connectors.osm import load_fixture, build_query


def show_fixture(city):
    data = load_fixture(city)

    print(f"\nSelected city: {data['city']}")
    print(f"Data source: {data['source']}")
    print(f"Record count: {len(data['records'])}")

    for record in data["records"]:
        print(record["id"], record["name"])


def show_query(city, category, limit):
    query = build_query(city, category, limit)

    print(f"\nCity: {city}")
    print(f"Category: {category}")
    print(f"Limit: {limit}")
    print("\nOverpass query:")
    print(query)


if __name__ == "__main__":
    show_fixture("Pune")
    show_fixture("Goa")

    show_query("Pune", "hospital", 3)
    show_query("Goa", "restaurant", 2)
