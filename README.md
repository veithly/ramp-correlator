# Ramp correlator

Given a sequence of event counts and a weighted pattern, find offsets
where the whole pattern fits and its dot product with the aligned segment
meets a staircase threshold. Useful for applying a stricter score to later
alignments of a short signal without floating-point rounding.

Python 3.10+, standard library only. Copy `ramp_correlator.py` or run in
the repository:

```pycon
>>> from ramp_correlator import passing_lags
>>> a = [1, 0, 4, 0, 0, 1, 0, 5]
>>> passing_lags(a, [1, 0, 4], base=17, step=5)
[0, 5]
>>> passing_lags(a, [1, 0, 4], base=17, step=1)
[0]

```

The threshold at offset i is `base + i // step`. Defaults: base 1, step 1.
Each input may be a finite iterable. Use plain nonnegative Python integers,
including for base and step, with step strictly positive. Empty patterns,
negative entries and invalid step values raise ValueError. Non-integers and
booleans raise TypeError. A pattern longer than the signal gives no matches.

## Method and limits

Reverse the pattern and pack each input into equal-width little-endian
slots. Their integer product contains the exact convolution. Full overlaps
start at slot `len(pattern) - 1`. Multiplying a train of unit pulses by a
run of ones gives all staircase increments. Each slot reserves a guard bit
larger than every score and threshold. Adding that bias and subtracting
the thresholds cannot carry or borrow between slots, so reading guard
bits yields all matches.

Runtime depends on the Python implementation's big-integer multiplication.
This is not a guarantee of speed over direct summation for short patterns.
Space scales with input lengths and the bit width needed for the largest
possible score and threshold. Both streams must fit in memory.

Run `python -B -m unittest -v` and `python -B -m doctest README.md`.
The tests compare against ordinary nested loops on small exhaustive binary
cases, 500 seeded weighted examples and boundary cases.

MIT license.
