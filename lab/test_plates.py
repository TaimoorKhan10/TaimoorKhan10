"""Checks for the figures in What the camera missed. No third-party imports."""

from fractions import Fraction
import unittest
from xml.etree import ElementTree

from plates import image, pool, pitch, strip


class CameraTests(unittest.TestCase):
    def test_both_matches_have_identical_observations(self):
        def visible_dots(answer):
            tree = ElementTree.fromstring(pitch(answer))
            return [(node.get("cx"), node.get("cy")) for node in tree.findall(".//{*}circle")
                    if node.get("r") == "6"]

        dots = visible_dots(False)
        self.assertEqual(len(dots), 20)
        self.assertEqual(visible_dots("turn"), dots)
        self.assertEqual(visible_dots("cross"), dots)
        self.assertNotEqual(pitch("turn"), pitch("cross"))

    def test_matching_costs(self):
        for step in range(21):
            progress = Fraction(step, 20)
            predicted = (138 + 84 * progress, 222 - 84 * progress)
            same = abs(predicted[0] - 138) + abs(predicted[1] - 222)
            cross = abs(predicted[0] - 222) + abs(predicted[1] - 138)
            self.assertEqual(same < cross, step < 10)
            self.assertEqual(same == cross, step == 10)

    def test_exposures(self):
        film = ElementTree.fromstring(strip())
        mounts = [g.get("transform") for g in film.findall(".//{*}g")]
        recorded = [int(s[7:-1]) for s in mounts if s and s.startswith("rotate(")]
        for degrees in (-45, 315):
            self.assertEqual(recorded, [(degrees * i) % 360 for i in range(5)])
        self.assertEqual((315 - (-45)) / 2, 180)

    def test_crop_alignment(self):
        def changed(size, offset):
            def thumbnail(word):
                rows = image(word)
                shifted = [r[offset:] + r[:offset] for r in rows[offset:] + rows[:offset]]
                return pool(shifted, size)

            a, b = thumbnail("PASS"), thumbnail("SHOOT")
            return sum(x != y for left, right in zip(a, b) for x, y in zip(left, right))

        self.assertEqual(changed(2, 0), 200)
        self.assertEqual([changed(4, i) for i in range(4)], [0, 154, 154, 154])
        for word in ("PASS", "SHOOT"):
            self.assertEqual(pool(image(word), 4), [[0.5] * 33 for _ in range(11)])


if __name__ == "__main__":
    unittest.main()
