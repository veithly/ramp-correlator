"""Exact thresholded correlations for nonnegative integer streams."""

__all__ = ["passing_lags"]


def _nat(x):
    if type(x) is not int:
        raise TypeError("expected a plain integer")
    if x < 0:
        raise ValueError("expected a nonnegative integer")
    return x


def _pack(stream, width):
    return int.from_bytes(b"".join(x.to_bytes(width, "little") for x in stream),
                          "little")


def passing_lags(events, pattern, *, base=1, step=1):
    """Return all full-overlap offsets i with dot ≥ base + floor(i / step).

    The first offset is zero. Both streams are consumed once. Empty patterns
    are rejected. There is no wraparound and the last full overlap is tested.
    """
    base, step = _nat(base), _nat(step)
    if not step:
        raise ValueError("step must be positive")
    a = tuple(map(_nat, events))
    b = tuple(map(_nat, pattern))
    if not b:
        raise ValueError("empty pattern")
    n = len(a) - len(b) + 1
    if n <= 0:
        return []

    # Apart from zeros, all coordinates are bounded by the score bound.
    # Handle exclusively zero scores separately to allow huge single entries.
    ticks = (n - 1) // step
    ceiling = max(a) * sum(b)
    if not ceiling:
        return list(range(min(step, n))) if not base else []

    # Each slot has one spare top bit; all scores and thresholds fit below it.
    width = (max(ceiling, base + ticks).bit_length() + 8) // 8
    bits = 8 * width
    radix = 1 << bits
    flag = radix >> 1
    mask = (1 << (bits * n)) - 1
    ones = mask // (radix - 1)
    conv = _pack(a, width) * _pack(reversed(b), width)
    scores = (conv >> (bits * (len(b) - 1))) & mask

    # Full-overlap offsets use floor(i / step), not floor((i+1) / step).
    # A very large step must not cause construction of an oversized radix.
    ramp = 0
    if ticks:
        period = 1 << (bits * step)
        pulse = period * ((period ** ticks - 1) // (period - 1))
        ramp = (pulse * ones) & mask
    biased = scores + (flag - base) * ones - ramp
    top = biased.to_bytes(width * n, "little")[width - 1::width]
    return [i for i, value in enumerate(top) if value & 128]
