"""A flock as single sheep, second by second: they graze, set off and stop by watching each other, run together when far apart, and flee a dog (docs/predictions.md 141).
A bench of its own: metres and seconds, no hunger, no months; nothing else in the package calls it. Space is flat unless `hill` gives the rise along y."""

from typing import NamedTuple

import numpy as np

GRAZE, WALK, RUN = 0, 1, 2


class Sheep(NamedTuple):
    """One sheep. What is measured, on Merino ewes in groups of 2 to 8 (arXiv 1712.05774, table 1 and text), and what others chose for their own models."""

    see: int = 10  # nearest sheep it minds; Jadhav 2024's choice
    go: tuple = (0.3, 0.6, 0.7)  # a second: a x (moving ahead)^b / (the others)^c, measured
    halt: tuple = (0.4, 0.5, 0.5)  # the same for stopping, by those stopped behind, measured
    alone_go: float = 0.0055  # a second, sets off unasked: their estimate, hardly measurable
    alone_halt: float = 0.08  # a second, over the number of sheep: measured
    walk: float = 1.0  # m a second: Strombom 2014's and Jadhav 2024's choice for a sheep on the move
    shift: float = 0.05  # chance a second that a grazing sheep takes a step of 1 m: Strombom's choice
    # Turning, weights on one another: Jadhav's choice
    ahead: float = 0.5
    draw: float = 1.5  # towards five of those it minds
    align: float = 1.3  # with one of them
    push: float = 2.0  # from any nearer than `near`
    noise: float = 0.5
    near: float = 2.0  # m
    calm_draw: bool = False  # a walker with no dog near is drawn to its neighbours too; Jadhav has the draw only under the dog
    to_all: bool = True  # shunning the dog, it makes for the middle of the whole flock (King 2012), not for five of its nearest
    fear: float = 1.0  # from the dog
    sees_dog: float = 12.0  # m; Jadhav 12, Strombom 65
    # Running together, in the form of Ginelli 2015 but FROM MEMORY, the paper unread: chance grows with the distance to neighbours, and by copying
    runs: bool = False
    run: float = 1.5  # m a second
    apart: float = 31.6  # m to neighbours at which one is likely to run
    close: float = 6.3  # m at which it is likely to stop
    copy: float = 15.0
    power: float = 4.0


class Dog(NamedTuple):
    """Strombom 2014: gathers the furthest while any is out, else drives the middle; stands still when a sheep is close."""

    speed: float = 1.5
    noise: float = 0.3
    still: float = 6.0  # m


def unit(v):
    return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)


class Flock:
    """at: (n, 2) metres. pen: (width, height) or None for open ground. hill: rise per metre of y; going up slows a sheep, by Tobler's rule for people walking, assumed."""

    def __init__(self, at, seed=0, sheep=Sheep(), pen=None, hill=0.0):
        self.at, self.s, self.pen, self.hill = np.array(at, float), sheep, pen, hill
        self.rng = np.random.default_rng(seed)
        self.n = len(self.at)
        self.does = np.zeros(self.n, int)
        self.face = unit(self.rng.standard_normal((self.n, 2)))
        self.dog, self.ran, self.t = None, 0, 0

    def _speed(self, face):
        rise = self.hill * face[:, 1]
        return np.exp(-3.5 * np.abs(rise + 0.05)) / np.exp(-3.5 * 0.05) if self.hill else np.ones(len(face))

    def step(self, goal=None):
        """One second. goal: where the dog is to bring them; no goal, no dog's work."""
        s, n, rng, at = self.s, self.n, self.rng, self.at
        rows = np.arange(n)[:, None]
        apart = at[None] - at[:, None]  # to j from i
        far = np.linalg.norm(apart, axis=-1)
        np.fill_diagonal(far, np.inf)
        k = min(s.see, n - 1)
        mind = np.argpartition(far, k - 1, axis=1)[:, :k] if k < n - 1 else np.argsort(far, axis=1)[:, :k]
        moving = self.does > GRAZE
        theirs = moving[mind]
        way = np.where(moving[:, None], self.face, unit((self.face[mind] * theirs[..., None]).sum(1)))  # where the move goes, by its own face or by those that move
        front = (apart[rows, mind] * way[:, None]).sum(-1) > 0
        going, halted = (theirs & front).sum(1), (~theirs & ~front).sum(1)
        rate = lambda abc, m: np.where(m > 0, abc[0] * np.maximum(m, 1) ** abc[1] / np.maximum(k + 1 - m, 1) ** abc[2], 0.0)  # noqa: E731
        chance = lambda r: rng.random(n) < -np.expm1(-r)  # noqa: E731
        scared = np.zeros(n, bool) if self.dog is None else np.linalg.norm(at - self.dog, axis=1) < s.sees_dog

        sets_off = (self.does == GRAZE) & chance(s.alone_go + rate(s.go, going))
        stops = (self.does == WALK) & chance(s.alone_halt / (k + 1) + rate(s.halt, halted))
        does = np.where(sets_off, WALK, np.where(stops, GRAZE, self.does))
        first = sets_off & (going == 0)
        if s.runs:
            six = min(6, n - 1)
            gap = np.sort(far, axis=1)[:, :six].mean(1)
            running = self.does == RUN
            copied = running[mind].sum(1)
            stood = (~moving)[mind].sum(1)
            starts = ~running & chance(np.minimum((gap / s.apart * (1 + s.copy * copied / k)) ** s.power / n, 50))
            ends = running & chance(np.minimum((s.close / np.maximum(gap, 0.1) * (1 + s.copy * stood / k)) ** s.power / n, 50))
            does = np.where(starts, RUN, np.where(ends, GRAZE, does))
            self.ran += int((starts & (copied == 0)).sum())
        calm = self.does
        does = np.where(scared, RUN, np.where((calm == RUN) & ~scared & (not s.runs), GRAZE, does))
        self.face = np.where(first[:, None], unit(rng.standard_normal((n, 2))), self.face)

        # which way
        some = np.take_along_axis(mind, rng.random(mind.shape).argsort(1)[:, : min(5, k)], 1)
        on = np.where(scared | (does == RUN), 1, 0)[:, None] | moving[some]  # a walker is drawn only by those that move
        pull = unit((unit(apart[rows, some]) * on[..., None]).sum(1)) * (on.any(1))[:, None]
        if s.to_all:
            pull = np.where(scared[:, None], unit(at.mean(0) - at), pull)
        if not s.calm_draw:
            pull = pull * (scared | (does == RUN))[:, None]
        with_ = self.face[some[:, 0]] * moving[some[:, 0]][:, None]
        crowd = far < s.near
        push = -(unit(apart) * crowd[..., None]).sum(1) / np.maximum(crowd.sum(1), 1)[:, None]
        turn = s.ahead * self.face + s.draw * pull + s.align * with_ + s.push * push + s.noise * unit(rng.standard_normal((n, 2)))
        if scared.any():
            turn = turn + s.fear * unit(at - self.dog) * scared[:, None]
        moves = does > GRAZE
        self.face = np.where(moves[:, None], unit(turn), self.face)
        fast = np.where(does == RUN, np.where(scared, s.walk, s.run), s.walk) * moves
        go = self.face * (fast * self._speed(self.face))[:, None]
        little = (~moves) & (rng.random(n) < s.shift)
        go += little[:, None] * unit(rng.standard_normal((n, 2)) + s.push * push)
        self.at, self.does = at + go, does
        if self.pen:
            self.at = np.clip(self.at, 0, self.pen)
        if goal is not None:
            self._work(np.asarray(goal, float))
        self.t += 1

    def _work(self, goal, d=Dog()):
        mid = self.at.mean(0)
        out = np.linalg.norm(self.at - mid, axis=1)
        if out.max() > self.s.near * self.n ** (2 / 3):
            i = out.argmax()
            aim = self.at[i] + unit(self.at[i] - mid) * self.s.near
        else:
            aim = mid + unit(mid - goal) * self.s.near * np.sqrt(self.n)
        near = np.linalg.norm(self.at - self.dog, axis=1).min()
        if near >= d.still:
            step = unit(aim - self.dog) + d.noise * unit(self.rng.standard_normal(2))
            self.dog = self.dog + unit(step) * min(d.speed, max(np.linalg.norm(aim - self.dog), 0.1))

    def spread(self):
        """Mean m to the middle of the flock."""
        return float(np.linalg.norm(self.at - self.at.mean(0), axis=1).mean())
