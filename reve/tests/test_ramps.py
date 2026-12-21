"""Brute-force small ranges without the endpoint reduction in ramps.minimum."""
import itertools
import unittest

from reve.lab import ramps


def ramp(start, end):
    x = start
    frac = 10
    for _ in range(20):
        yield x
        whole, frac = divmod(frac + abs(end-start), 20)
        x += whole if end >= start else -whole


def exhaustive(a, b, boundary, cap):
    commands = [a]*10+[b]*10
    best = 2*cap
    ends = range(-cap, cap+1)
    options = itertools.product(ends, repeat=3 if boundary else 2)
    for row in options:
        values = list(ramp(*row[:2]))
        if boundary:
            values = values[-10:] + list(ramp(*row[1:]))[:10]
        best = min(best, max(abs(x-y) for x, y in zip(commands, values)))
    return best


class RampTests(unittest.TestCase):
    def test_all_small_codes(self):
        for boundary in (False, True):
            for a, b in itertools.product(range(-3, 4), repeat=2):
                fit = ramps.minimum(a, b, boundary, cap=3)
                self.assertEqual(fit.tolerance, exhaustive(a, b, boundary, 3))
                self.assertLessEqual(max(abs(fit.start), abs(fit.end)), 3)
        self.assertEqual(ramps.minimum(0, 0).tolerance, 0)
        with self.assertRaises(ValueError):
            ramps.minimum(9831, 0)

    def test_original_acceptance(self):
        for a in (-9830, -9829, -8000, 0, 10, 37, 9829, 9830):
            for d in range(-6, 7):
                if abs(a+d) <= 9830:
                    self.assertEqual(ramps.minimum(a, a+d).tolerance <= 1,
                                     ramps.unit_band(a, a+d))

    def test_contact(self):
        # Try both directions and every one of the 39,321 slopes.
        # Check each of the twenty reports individually by intersecting
        # admissible starting intervals. 1934 is impossible. Only one
        # pair of endpoints is possible at 1935.
        cap = 9830
        values = [611]*10 + [-3690]*10
        for e, answer in [(1934, []), (1935, [(2546, 2546, -8601)])]:
            allowed = []
            for d in range(-2*cap, 2*cap+1):
                low, high = max(-cap, -cap-d), min(cap, cap-d)
                for target, delta in zip(values, ramp(0, d)):
                    high = min(high, target+e-delta)
                    low = max(low, target-e-delta)
                    if low > high:
                        break
                if low <= high:
                    allowed.append((low, high, d))
            self.assertEqual(allowed, answer)
        fit = ramps.minimum(values[0], values[-1])
        self.assertEqual(fit, ramps.Fit(1935, 2546, -6055))
        self.assertAlmostEqual(ramps.amp(fit.tolerance, 'H'), 11.810302734375)
