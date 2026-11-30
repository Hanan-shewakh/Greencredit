"""Owner: Hanan. Parsing of the country data, using made-up API replies (no internet)."""
import unittest

from src import country_data


class CountryDataTests(unittest.TestCase):
    def test_world_bank(self):
        reply = [{}, [{"countryiso3code": "EGY", "value": 1.5, "date": "2024"},
                      {"countryiso3code": "KEN", "value": None, "date": "2024"}]]
        table = country_data.parse_world_bank(reply, "x")
        self.assertEqual(list(table.columns), country_data.COLUMNS)
        self.assertEqual(table["country"].tolist(), ["Egypt"])

    def test_imf(self):
        reply = {"values": {"C": {"EGY": {country_data.IMF_YEAR: 2.0}, "USA": {}}}}
        table = country_data.parse_imf(reply, "C", "x")
        self.assertEqual(table["iso3"].tolist(), ["EGY"])

    def test_bad_reply(self):
        with self.assertRaises(ValueError):
            country_data.parse_world_bank([{"message": "error"}], "x")


if __name__ == "__main__":
    unittest.main()
