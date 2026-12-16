import itertools
import random
import unittest

from ramp_correlator import passing_lags


def slow(a, b, base, step):
    return [i for i in range(len(a) - len(b) + 1)
            if sum(x * y for x, y in zip(a[i:], b)) >= base + i // step]


class TestLag(unittest.TestCase):
    def compare(self, a, b, base, step):
        self.assertEqual(passing_lags(iter(a), iter(b), base=base, step=step),
                         slow(a, b, base, step))

    def test_exhaustive(self):
        for n in range(6):
            for a in itertools.product(range(2), repeat=n):
                for m in range(1, 4):
                    for b in itertools.product(range(2), repeat=m):
                        for step in (1, 2, 3, 20):
                            for base in (0, 1, 2):
                                self.compare(a, b, base, step)

    def test_fuzz(self):
        r = random.Random(1154)
        for _ in range(500):
            bits = r.choice((1, 7, 8, 16, 31, 63, 100, 223))
            a = [r.getrandbits(bits) for _ in range(r.randint(1, 100))]
            b = [r.getrandbits(bits) for _ in range(r.randint(1, 20))]
            self.compare(a, b, r.getrandbits(2 * bits + 2), r.randint(1, 16))

    def test_guards_and_steps(self):
        for x in (127, 128, 255, 32767, 32768, 65535, 1 << 250):
            for base in (x - 1, x, x + 1):
                self.compare([x] * 32, [1], base, 5)
        for a, b in (([0] * 6, [1 << 400]), ([1 << 400] * 6, [0])):
            self.compare(a, b, 0, 3)
            self.compare(a, b, 1, 10 ** 50)
        self.compare([9] * 7, [2, 3], 45, 10 ** 100)

    def test_orientation(self):
        a = [1, 0, 4, 0, 0, 1, 0, 5]
        self.assertEqual(passing_lags(a, [1, 0, 4], base=17, step=5), [0, 5])

    def test_bad_inputs(self):
        for x, exc in ((True, TypeError), (-1, ValueError),
                       (None, TypeError), (1.0, TypeError)):
            with self.assertRaises(exc):
                passing_lags([x], [1])
            with self.assertRaises(exc):
                passing_lags([], [x])
            with self.assertRaises(exc):
                passing_lags([1], [1], base=x)
            with self.assertRaises(exc):
                passing_lags([1], [1], step=x)
        with self.assertRaises(ValueError):
            passing_lags([1], [1], step=0)
        with self.assertRaises(ValueError):
            passing_lags([], [])


if __name__ == "__main__":
    unittest.main()
