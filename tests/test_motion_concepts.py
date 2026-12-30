import unittest

try:
    import numpy as np
except ImportError:
    np = None


@unittest.skipUnless(np is not None, "physical replay uses optional NumPy")
class SensorDiscovery(unittest.TestCase):
    def test_overlaps(self):
        from research.round7.motion import count

        stream = np.array([[[1, 1, 1, 0], [1, 0, 1, 1]]])
        np.testing.assert_array_equal(count(stream, (0, (1, 1))), [2, 1])
        with self.assertRaises(ValueError):
            count(stream, (0, (1,) * 5))

    def test_equal_bags_different_order(self):
        from research.round7.motion import grow, measure, shuffle

        stream = np.array([[[0, 1, 0, 1], [1, 1, 0, 0]] * 18])
        y = np.array([0, 1] * 18)
        initial, second = grow(stream, y, bins=2, rounds=1)
        self.assertEqual(initial[2], 18)
        self.assertEqual(second[2], 36)
        np.testing.assert_array_equal(
            measure(stream, initial[0]), measure(shuffle(stream, 11), initial[0])
        )
