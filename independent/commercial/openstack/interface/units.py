"""Numbers that remember their unit. Everything inside is SI: rad, rad/s, N.m, s. SPDX-License-Identifier: MIT

    bot.command('knee', position=deg(30))        # fine
    bot.command('knee', position=rpm(30))        # stops the run: that is a speed
    bot.command('knee', position=.5)             # fine: a bare number is taken as SI
"""
import math


class UnitError(Exception): "Two different kinds of number were mixed."
NAMES = {(1, 0, 0): "rad", (1, -1, 0): "rad_s", (0, 0, 1): "nm", (0, 1, 0): "s", (0, 0, 0): "plain"}      # powers of rad, s, N.m
DIM = {v: k for k, v in NAMES.items()}
WRONG = {"deg": "rad", "degrees": "rad", "turns": "rad", "rev": "rad", "rpm": "rad_s", "dps": "rad_s", "deg_s": "rad_s", "rps": "rad_s", "kgcm": "nm", "ozin": "nm", "mnm": "nm",
         "ms": "s", "us": "s", "ma": "a", "mm": "m", "hz_rad": "rad_s"}                                    # name endings refused in files


class Q:
    __slots__ = ("si", "dim")
    def __init__(self, si, dim): self.si, self.dim = float(si), dim
    def _same(self, o):
        if isinstance(o, Q) and o.dim != self.dim: raise UnitError(f"cannot combine {self} with {o}")
        return o.si if isinstance(o, Q) else float(o)
    def __add__(self, o): return Q(self.si + self._same(o), self.dim)
    __radd__ = __add__
    def __sub__(self, o): return Q(self.si - self._same(o), self.dim)
    def __rsub__(self, o): return Q(self._same(o) - self.si, self.dim)
    def __neg__(self): return Q(-self.si, self.dim)
    def __mul__(self, o): return Q(self.si * o.si, tuple(a + b for a, b in zip(self.dim, o.dim))) if isinstance(o, Q) else Q(self.si * o, self.dim)
    __rmul__ = __mul__
    def __truediv__(self, o): return Q(self.si / o.si, tuple(a - b for a, b in zip(self.dim, o.dim))) if isinstance(o, Q) else Q(self.si / o, self.dim)
    def __lt__(self, o): return self.si < self._same(o)
    def __gt__(self, o): return self.si > self._same(o)
    def __float__(self):
        if self.dim not in (DIM["rad"], DIM["plain"]): raise UnitError(f"{self} is not an angle or a plain number")
        return self.si
    def __repr__(self): return f"{self.si:.6g} {NAMES.get(self.dim, self.dim)}"


def rad(x): return Q(x, DIM["rad"])
def deg(x): return Q(math.radians(x), DIM["rad"])
def turns(x): return Q(2 * math.pi * x, DIM["rad"])
def rad_s(x): return Q(x, DIM["rad_s"])
def rpm(x): return Q(x * math.pi / 30, DIM["rad_s"])
def nm(x): return Q(x, DIM["nm"])
def seconds(x): return Q(x, DIM["s"])


def si(x, want, what="value"):
    """The SI number inside x. A bare number is trusted to be SI already."""
    if isinstance(x, Q):
        if x.dim != DIM[want]: raise UnitError(f"{what} needs {want}, got {x}")
        x = x.si
    if isinstance(x, bool) or not isinstance(x, (int, float)) and not hasattr(x, "__float__"): raise UnitError(f"{what} needs a number, got {x!r}")
    x = float(x)
    if not math.isfinite(x): raise ValueError(f"{what} is {x}")
    return x
