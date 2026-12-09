
import unittest
import requests
from unittest.mock import Mock, patch
from connectors.osm import fetch


class TestOSM429(unittest.TestCase):

    @patch("connectors.osm.time.sleep")
    @patch("connectors.osm.requests.post")
    def test_429_controlled_retry(self, mock_post, mock_sleep):

        # First response: API returns HTTP 429
        first_response = Mock()
        first_response.status_code = 429
        first_response.headers = {"Retry-After": "5"}
        first_response.raise_for_status.side_effect = requests.exceptions.HTTPError("HTTP 429")

        # Second response: API succeeds
        second_response = Mock()
        second_response.status_code = 200
        second_response.raise_for_status.return_value = None
        second_response.json.return_value = {
            "elements": [
                {
                    "type": "node",
                    "id": 12345,
                    "lat": 18.52,
                    "lon": 73.85,
                    "tags": {
                        "name": "Test Restaurant",
                        "amenity": "restaurant"
                    }
                }
            ]
        }

        mock_post.side_effect = [first_response, second_response]

        records = fetch("Pune", "restaurant", 3)

        self.assertEqual(len(records), 1)
        self.assertEqual(mock_post.call_count, 2)
        mock_sleep.assert_called_once_with(5.0)

        print("HTTP 429 detected.")
        print("Waited before retrying.")
        print("Only one retry was made.")
        print("Successful response received.")

class TestOSMRecordLimit(unittest.TestCase):
    @patch("connectors.osm.requests.post")
    def test_record_limit(self, mock_post):
        elements = []

        for i in range(5):
            elements.append({
                "type": "node",
                "id": 1000 + i,
                "lat": 18.52 + i * 0.01,
                "lon": 73.85 + i * 0.01,
                "tags": {
                    "name": f"Test Restaurant {i + 1}",
                    "amenity": "restaurant"
                }
            })

        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"elements": elements}
        mock_post.return_value = response

        records = fetch("Pune", "restaurant", 2)

        self.assertEqual(len(records), 2)

        print("Simulated API records: 5")
        print("Requested limit: 2")
        print("Records returned: 2")
        print("Record limit correctly enforced.")
class TestOSMQuerySelection(unittest.TestCase):
    @patch("connectors.osm.requests.post")
    def test_goa_hospital_query(self, mock_post):
        response = Mock()
        response.raise_for_status.return_value = None
        response.json.return_value = {"elements": []}
        mock_post.return_value = response

        fetch("Goa", "hospital", 3)

        request_data = mock_post.call_args.kwargs["data"]
        query = request_data["data"]

        self.assertIn('["amenity"="hospital"]', query)
        self.assertIn("(14.9,73.68,15.8,74.25)", query)

        print("City selected: Goa")
        print("Category selected: hospital")
        print("Correct Goa bounding box and hospital tag used.")
class TestOSMTimeout(unittest.TestCase):
    @patch("connectors.osm.requests.post")
    def test_timeout(self, mock_post):
        mock_post.side_effect = requests.exceptions.Timeout(
            "Simulated API timeout"
        )

        with self.assertRaises(requests.exceptions.Timeout):
            fetch("Pune", "restaurant", 3)

        self.assertEqual(mock_post.call_count, 1)

        print("Timeout correctly detected.")
        print("No records were invented.")
        print("Failed job reported successfully.")

class TestOSM5xx(unittest.TestCase):

    @patch("connectors.osm.time.sleep")
    @patch("connectors.osm.requests.post")
    def test_503_controlled_retry(self, mock_post, mock_sleep):

        # First response: simulate HTTP 503
        first_response = Mock()
        first_response.status_code = 503
        first_response.headers = {}
        first_response.raise_for_status.side_effect = (
            requests.exceptions.HTTPError("HTTP 503")
        )

        # Second response: simulate successful API response
        second_response = Mock()
        second_response.status_code = 200
        second_response.raise_for_status.return_value = None
        second_response.json.return_value = {
            "elements": [
                {
                    "type": "node",
                    "id": 67890,
                    "lat": 18.52,
                    "lon": 73.85,
                    "tags": {
                        "name": "Test Restaurant 503",
                        "amenity": "restaurant"
                    }
                }
            ]
        }

        mock_post.side_effect = [first_response, second_response]

        records = fetch("Pune", "restaurant", 3)

        self.assertEqual(len(records), 1)
        self.assertEqual(mock_post.call_count, 2)
        mock_sleep.assert_called_once_with(2)

        print("HTTP 503 detected.")
        print("Waited before retrying.")
        print("Only one retry was made.")
        print("Successful response received.")

if __name__ == "__main__":
    unittest.main()
