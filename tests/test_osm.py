
from connectors.osm import load_fixture, build_query


def test_pune_fixture():
    data = load_fixture("Pune")

    assert data["city"] == "Pune"
    assert len(data["records"]) == 3

    print("Pune fixture: 3 records")


def test_goa_fixture():
    data = load_fixture("Goa")

    assert data["city"] == "Goa"
    assert len(data["records"]) == 2

    print("Goa fixture: 2 records")


def test_city_query():
    pune_query = build_query("Pune", "hospital", 3)
    goa_query = build_query("Goa", "restaurant", 2)

    assert "18.4,73.7,18.65,74.0" in pune_query
    assert "15.3,73.7,15.6,74.0" in goa_query

    print("City query configuration: passed")


if __name__ == "__main__":
    test_pune_fixture()
    test_goa_fixture()
    test_city_query()

    print("\nAll tests passed.")
