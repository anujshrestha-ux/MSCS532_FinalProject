import unittest

from layouts import LAYOUTS, make_data


class LayoutTests(unittest.TestCase):
    def test_all_layouts_agree(self):
        xs, vs = make_data(1000)
        results = []
        for name, (build, step, total) in LAYOUTS.items():
            data = build(xs, vs)
            for _ in range(3):
                step(data, 0.1)
            results.append(total(data))
        for r in results[1:]:
            self.assertAlmostEqual(r, results[0], places=6)

    def test_expected_value(self):
        xs, vs = [1.0, 2.0], [10.0, 20.0]
        for name, (build, step, total) in LAYOUTS.items():
            data = build(xs, vs)
            step(data, 0.5)
            self.assertAlmostEqual(total(data), 1 + 5 + 2 + 10, msg=name)

    def test_empty_like_small(self):
        xs, vs = [3.0], [0.0]
        for name, (build, step, total) in LAYOUTS.items():
            data = build(xs, vs)
            step(data, 1.0)
            self.assertAlmostEqual(total(data), 3.0, msg=name)


if __name__ == "__main__":
    unittest.main()
