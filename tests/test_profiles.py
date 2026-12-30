import unittest

from research.round7.profiles import detect, distinguish, saved


class RuntimeObservations(unittest.TestCase):
    def test_discovery(self):
        profiles = saved()
        actual = distinguish(profiles)
        self.assertEqual((actual["cases"], actual["differences"]), (3279, 72))
        probe = actual["probe"]
        self.assertEqual(len(probe), 6)
        self.assertEqual(len(set(actual["readings"].values())), 2)
        self.assertIn(detect(verify=True), profiles)
        for w, value in profiles["echo"].items():
            if len(w) < len(probe):
                self.assertEqual(value, profiles["silent"][w])

    def test_other_matched_observations(self):
        values = {"001": "a", "21": "b", "22": "c"}
        self.assertIsNone(distinguish({"a": values, "b": values})["probe"])
        other = {"001": "x", "21": "x", "22": "x"}
        self.assertEqual(distinguish({"a": values, "b": other})["probe"], "21")
        with self.assertRaises(ValueError):
            distinguish({"a": values, "b": {"21": "b"}})
