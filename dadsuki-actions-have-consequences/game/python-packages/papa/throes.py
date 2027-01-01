"""What pain does to his body by itself, whatever he wants to do: the jerk away from what hurts, the shaking, the twitching
while he is out for want of blood or air, and how restless he is with it.

Pure simulation (no Ren'Py). A Throes belongs to a papa.motion.Motion, new with every body. What he does about his wounds is
papa.distress; here is only what he cannot help. All of it goes by what he feels (Brain.sting, his ache) and where, never
by what did it. Nothing is a loop: what moves goes to a new place each time, stays a while and goes on (Drift), or beats
unevenly (Beat), and it tires him.

The jerk (a withdrawal reflex) turns joints by muscle, so it moves him nowhere as a whole. The hit limb bends away from the
hurt, the rest of him starts a little: his head and trunk bend first, then his arms and legs. A leg he stands on alone stays
where it is, and so does a limb he holds himself up with on the ground; with the other one to stand on he snatches it up. The next one soon after is weaker.

Sources (docs: the flesh map design, 6c): biceps 74 +- 13 ms after the pain, 91 +- 27 if he expects it (Liebermann 2009); elbow
and shoulder flex (Serrao 2006); hardly any movement of a leg that carries him (Spaich 2004, Serrao 2012); a startle goes from
the neck down (Brown 1991); deep wounds of the belly are held still with the hips and knees bent, other pain makes a man
change his position all the time (Clinical Methods, NBK412); nine in ten who faint twitch, unevenly (Lempert 1994).
"""
import collections
import math
import random

from papa.physics import STEP, angle_correct, prev_rel_angle, rel_angle, wrap

# the jerk
JERKS_FROM, WHOLE = 7.0, 60.0       # what he feels at once (0..100 of pain): from here he jerks, and by here as far as he can
SUMS = 0.12                 # s over which what he feels counts as at once
AGAIN = 0.3                 # s from one jerk to the next
WEARS, FRESH = 0.35, 5.0    # share by which one makes the next weaker, and s in which that is forgotten
LEAST = 0.3                 # of its size, the weakest there is
DELAY = {"trunk": 0.055, "arm": 0.08, "leg": 0.11}      # s from the pain to the muscle
PULL, LASTS = 0.12, (0.05, 0.14)        # s in which it is done; s it is held, for the weakest and the strongest
LETS_GO = 0.4               # s until his other muscles have that limb again
LOOSE = 0.9                 # share of their pull that is gone meanwhile ...
TENSED = 2.5                # ... and x the pull of those that bend his trunk
SERVO, MOST = 0.35, 0.07    # of the speed that is missing, per step; rad per step at most
END = math.radians(4)       # this near the end of a joint's range it goes no further
CARRIED = ("stand", "rise", "crawl")      # papa.motion's modes in which his limbs hold him up
OUT_COLD = 0.4              # share of it that is left when he is out, or nobody is in there
HOLDS_BREATH = (0.35, 0.4, 1.6)     # a jerk of this size takes his breath, for s: the least, the most
FLEXES = -1.0               # how much of its bend a joint makes the other way when he is hit from the other side

# degrees of a whole jerk by the last point of the joint ("el": his shoulder, "wr": his elbow, "kn": hip, "an": knee, "pelvis":
# his back, "head": his neck); + bends it
TRUNK, POSTURE = ("pelvis", "head"), ("pelvis", "chest", "neck", "head", "hipL", "hipR", "shL", "shR")
ARM, LEG = {"el": 35.0, "wr": 75.0}, {"kn": 45.0, "an": 70.0}
FROM_FRONT, FROM_BEHIND = {"pelvis": 17.0, "head": 14.0}, {"pelvis": -13.0, "head": -17.0}
STARTS = {"pelvis": 6.0, "head": 8.0, "el": 10.0, "wr": 32.0, "kn": 12.0, "an": 22.0}       # the rest of him
DIPS = 0.05                 # of his height that his knees give, on his feet
SNATCHES = (8.0, 26.0), (0.2, 0.34)     # px up and s, of a foot he snatches off the floor

# pangs: with a bad wound it stabs him now and then, whatever he does
PANG_FROM, PANG_EVERY, PANG = 0.45, (2.5, 9.0), (0.2, 0.5)      # ache; s between two at the worst ache; size

# restless
TIRES, RESTS = 25.0, 30.0   # s of the hardest writhing that tire him out, and in which he is rested
WEARY = 0.6                 # share of his movements that is gone then

# out for want of blood or air: from so many s on, for so many s, each so many s after the last; degrees
TWITCHES_AFTER, TWITCHES_FOR, TWITCH_EVERY, TWITCH = 2.6, (4.0, 14.0), (0.12, 1.1), (6.0, 26.0)
STARVED_BLOOD, STARVED_AIR = 0.6, 0.35
CURRENT_TONE = 1.0          # a current clenches all his muscles at once: he stands and falls like a board

# How still he keeps each part of him, by where he is hurt (papa.distress.sort_of): 1 moves freely. bends: how far his knees
# are drawn up to it. "own": the leg that is hurt.
Spares = collections.namedtuple("Spares", "own legs trunk bends")
SPARES = {
    None: Spares(1.0, 1.0, 1.0, 0.0),
    "core": Spares(0.4, 0.4, 0.25, 0.6),
    "gut": Spares(0.9, 0.9, 0.8, 0.5),
    "leg": Spares(0.12, 1.0, 0.8, 0.0),
    "arm": Spares(0.8, 0.8, 0.7, 0.1),
    "head": Spares(0.8, 0.8, 0.5, 0.3),
    "burn": Spares(1.0, 1.0, 1.0, 0.0),
}


def _ease(k):
    return k * k * k * (10.0 + k * (6.0 * k - 15.0))        # as a hand or a foot moves: slow, fast, slow


class Drift(object):
    """A value within -1..1 that goes to a new place in one of `moves` seconds, stays one of `rests`, and goes on. swings:
    always to the other side."""

    __slots__ = ("rng", "moves", "rests", "swings", "value", "_from", "_to", "_t", "_move", "_rest")

    def __init__(self, rng, moves, rests, swings=False):
        self.rng, self.moves, self.rests, self.swings = rng, moves, rests, swings
        self.value = self._to = 0.0
        self._next()

    def _next(self):
        rng = self.rng
        self._from, self._t = self._to, 0.0
        self._to = rng.uniform(-1.0, 1.0) if not self.swings else math.copysign(rng.uniform(0.45, 1.0), -self._from or rng.uniform(-1.0, 1.0))
        self._move, self._rest = rng.uniform(*self.moves), rng.uniform(*self.rests)

    def step(self, dt=STEP):
        self._t += dt
        if self._t < self._move:
            self.value = self._from + (self._to - self._from) * _ease(self._t / self._move)
        else:
            self.value = self._to
            if self._t >= self._move + self._rest:
                self._next()
        return self.value


class Beat(object):
    """A rhythm within -1..1 as a body has it: `hz` more or less, now strong, now weak, and now and then in a burst."""

    __slots__ = ("hz", "phase", "_pace", "_size")

    def __init__(self, rng, hz, swells=((0.3, 1.5), (0.0, 1.5))):
        self.hz, self.phase = hz, rng.uniform(0.0, 2.0 * math.pi)
        self._pace, self._size = Drift(rng, (0.1 / hz, 2.0 / hz), (0.0, 1.0 / hz)), Drift(rng, *swells)

    def step(self):
        self.phase += 2.0 * math.pi * self.hz * (1.0 + 0.3 * self._pace.step()) * STEP
        return math.sin(self.phase) * (0.55 + 0.45 * self._size.step())


_Pull = collections.namedtuple("_Pull", "key turn at size")        # a joint to turn by `turn` rad from clock `at` on


class Throes(object):
    def __init__(self, motion):
        self.motion = motion
        # his own: what he does here changes no other chance in the room. Seeded by the room's, so a run repeats.
        self.rng = random.Random(repr(motion.arena.rng.getstate()))
        self.grips = {}             # key of a point -> x the pull his muscles have on it now
        self.start = 0.0            # 0..1: how much he starts just now ...
        self.stoop = (0.0, 0.0)     # ... and deg that bends his back and his neck (papa.motion adds it to his pose)
        self.ache = 0.0             # of his worst wound, 0..1 (papa.distress)
        self.sort = self.side = None    # ... what sort it is, and "L"/"R" if it is on a limb
        self.sore = {"L": 0.0, "R": 0.0}    # 0..1: how much it hurts to stand on that leg
        self.tired = 0.0            # 0..1, of throwing himself about
        self.jerks = 0
        self._drifts = {}
        self._pulls = []
        self._began = self._ends = self._last = -10.0
        self._felt, self._at = 0.0, None
        self._worn = 0.0
        self._pang_at = None
        self._twitch_at = self._twitch_until = None

    # --- per frame --------------------------------------------------------------------------
    def before_frame(self, dt):
        """Once per frame: what he feels, and where."""
        actor = self.motion.actor
        brain = actor.brain
        felt, at = brain.take_sting()
        self._felt = self._felt * math.exp(-dt / SUMS) + felt
        if felt and at:
            self._at = at
        self._worn = max(0.0, self._worn - dt / FRESH)
        awake = brain.will and brain.state not in ("ko", "broken") and not brain.empty
        distress = actor.mind.distress
        wound = distress.wound if awake else None
        self.ache = distress.ache if wound else 0.0
        self.sort, self.side = (distress.sort, wound.bone.name[-1] if wound.bone.name[-2:] in ("_L", "_R") else None) if wound else (None, None)
        self.sore = distress.sore_legs() if wound else {"L": 0.0, "R": 0.0}
        self.tired = max(0.0, self.tired - dt / RESTS)
        now = self.motion.clock
        if self._felt >= JERKS_FROM and now - self._last >= AGAIN and brain.state != "broken":
            size = min(1.0, self._felt / WHOLE) * (1.0 - self._worn)
            self.jerk(size, self._at, awake and self.motion.mode != "limp")
            self._felt = 0.0
        self._pangs(now, wound)

    def _pangs(self, now, wound):
        if wound is None or self.ache < PANG_FROM:
            self._pang_at = None
            return
        if self._pang_at is not None and now >= self._pang_at:
            if now - self._last >= AGAIN:
                self.jerk(self.rng.uniform(*PANG) * self.ache, (wound.bone.name, 0.0), self.motion.mode != "limp", False)
            self._pang_at = None
        if self._pang_at is None:
            self._pang_at = now + self.rng.uniform(*PANG_EVERY) / self.ache

    def jerk(self, size, at, awake=True, breath=True):
        """He jerks away from a pain. size: 0..1; at: (bone name, the way it came: its speed in room x) or None.
        Limp or out cold only the reflex of the hurt limb itself is left: a start takes a man who is awake."""
        m = self.motion
        now, rng = m.clock, self.rng
        size = max(LEAST * min(1.0, size * 3.0), size)
        name, vx = at or ("torso_lower", 0.0)
        side = name[-1] if name[-2:] in ("_L", "_R") else None
        if not awake:
            if not side:
                return
            size *= OUT_COLD
        behind = vx * m.actor.body.facing > 0.0
        numb = m.actor.injury.spine
        turns = {}
        for key, deg in STARTS.items() if awake else ():
            for s in ("",) if key in TRUNK else "LR":
                turns[key + s] = deg
        if name.startswith("torso"):
            turns.update(FROM_BEHIND if behind else FROM_FRONT)
        elif side and name.startswith(("thigh", "shin", "foot")):
            if numb:
                return
            if self._snatch(side, size):
                for k in LEG:
                    turns.pop(k + side, None)
            else:
                turns.update((k + side, deg) for k, deg in LEG.items())
        elif side:
            turns.update((k + side, deg) for k, deg in ARM.items())
            if vx and not behind:
                turns["el" + side] *= FLEXES        # back, away from it
        self._pulls = []
        for key, deg in turns.items():
            part = "trunk" if key in TRUNK else "arm" if key[:2] in ("el", "wr") else "leg"
            if part == "leg" and numb or part != "trunk" and self._carries(part, key[2:]):
                continue
            self._pulls.append(_Pull(key, math.radians(deg) * size, now + DELAY[part] * rng.uniform(0.85, 1.25), size))
        self._began, self._last = now, now
        self._ends = now + max(DELAY.values()) * 1.25 + PULL + LASTS[0] + (LASTS[1] - LASTS[0]) * size
        self._worn = min(1.0 - LEAST, self._worn + WEARS * size)
        self.jerks += 1
        least, short, long_ = HOLDS_BREATH
        if awake and breath and size >= least:
            m.actor.injury.breathing.catch(short + (long_ - short) * size * rng.uniform(0.7, 1.1))

    def _carries(self, part, side):
        """Whether he holds himself up with that limb: then it does not leave him. On the ground his legs are all he has
        to let himself down with, his arms only where they are on the floor."""
        m = self.motion
        if m.mode not in CARRIED:
            return False
        return part == "leg" or any(m.points.get(k + side) in m.touching for k in ("wr", "ha"))

    def _snatch(self, side, size):
        """On his feet: the foot comes off the floor, if he has another one to stand on. True: it is no matter of this leg's
        joints alone."""
        m = self.motion
        if m.mode != "stand":
            return False
        other = m.feet.get("R" if side == "L" else "L")
        if other is not None and side in m.feet and "an" + side in m.points and not m.swing:
            up, time = SNATCHES
            x = m.points["an" + side].x
            m._start_swing(side, x + 6.0 * m.actor.body.facing * size, time[0] + (time[1] - time[0]) * size,
                           up[0] + (up[1] - up[0]) * size)
        return True

    # --- per step ---------------------------------------------------------------------------
    def step(self):
        """Before every physics step, before what he does himself: the muscles of a jerk."""
        now = self.motion.clock
        if now >= self._ends + LETS_GO:
            self.grips, self.start, self.stoop = {}, 0.0, (0.0, 0.0)
            return
        back = max(0.0, now - self._ends) / LETS_GO     # 0: it has him; .. 1: he has himself again
        grips, stoop = {}, {}
        start = 0.0
        for pull in self._pulls:
            since = now - pull.at
            if since < 0.0:
                continue
            has = min(1.0, since / PULL) * (1.0 - back)
            start = max(start, pull.size * has)
            if pull.key in TRUNK and not self.motion.actor.body.limp:      # his posture's own muscles are quick enough
                stoop[pull.key] = math.degrees(pull.turn) * has
                grips.update((key, 1.0 + (TENSED - 1.0) * has) for key in POSTURE)
                continue
            for key in self._beyond(pull.key):
                grips[key] = 1.0 - LOOSE * (1.0 - back) * min(1.0, pull.size * 2.0)
            if now < self._ends:
                self._turn(pull, 1.0 / PULL if since < PULL else 0.0)
        self.grips, self.start = grips, start
        self.stoop = tuple(stoop.get(key, 0.0) for key in TRUNK)

    def _beyond(self, key):
        """The points that a joint carries (his trunk's own stay with the rest of him)."""
        order = ("el", "wr", "ha") if key[:2] in ("el", "wr") else ("kn", "an", "ft") if key[:2] in ("kn", "an") else None
        return (key,) if order is None else [k + key[2:] for k in order[order.index(key[:2]):]]

    def _turn(self, pull, rate):
        """One step of a joint's turn: as fast as `rate` of the whole of it in a second; 0: it is held."""
        m = self.motion
        joint = m.joint_to.get(pull.key)
        if joint is None:
            return
        j, strength = joint
        middle = (j.lo + j.hi) / 2.0
        if pull.key in TRUNK and not m.measure.side:
            return
        bends = m.actor.body.facing if pull.key == "head" else 1.0 if middle >= 0.0 else -1.0
        way = pull.turn * bends
        rel = wrap(rel_angle(j.a, j.b, j.c) - middle)
        if way > 0.0 and rel > j.hi - middle - END or way < 0.0 and rel < j.lo - middle + END:
            return
        turned = wrap(rel_angle(j.a, j.b, j.c) - prev_rel_angle(j.a, j.b, j.c))
        d = (way * rate * STEP - turned) * SERVO * max(0.25, strength)
        angle_correct(m._lever(j), j.b, j.c, max(-MOST, min(MOST, d)), carry_prev=False)

    def twitch(self):
        """Every step he is limp: out for want of blood or air, single muscles jerk, here and there."""
        m = self.motion
        injury, brain = m.actor.injury, m.actor.brain
        if brain.state != "ko" or injury.blood > STARVED_BLOOD and injury.organs.air > STARVED_AIR:
            self._twitch_at = None
            return
        now, rng = m.clock, self.rng
        if self._twitch_at is None:
            self._twitch_at = now + TWITCHES_AFTER * rng.uniform(0.8, 1.5)
            self._twitch_until = self._twitch_at + rng.uniform(*TWITCHES_FOR)
        if self._twitch_at <= now < self._twitch_until:
            key = rng.choice(list(m.joint_to))
            size = rng.uniform(*TWITCH) * (self._twitch_until - now) / TWITCHES_FOR[1]
            self._pulls = [_Pull(key, math.radians(size) * rng.choice((1.0, 1.0, -1.0)), now, 0.3)]
            self._ends = now + PULL
            self._twitch_at = now + rng.uniform(*TWITCH_EVERY)

    def clenched(self):
        """A current has all his muscles: he can do nothing."""
        until = self.motion.arena.traps.shocked.get(self.motion.actor)
        return until is not None and self.motion.arena.now < until

    # --- how he moves about with it ---------------------------------------------------------------
    def drift(self, name, moves, rests, swings=False, pace=1.0):
        """The value now of his Drift of that name, one step on. Ask for each once per step."""
        d = self._drifts.get(name)
        if d is None:
            d = self._drifts[name] = Drift(self.rng, moves, rests, swings)
        d.moves, d.rests, d.swings = moves, rests, swings
        return d.step(STEP * pace)

    def beat(self, name, hz):
        b = self._drifts.get(name)
        if b is None:
            b = self._drifts[name] = Beat(self.rng, hz)
        return b.step()

    def wave(self):
        """0..1: how bad it is just now. Pain comes and goes, unevenly."""
        return 0.5 + 0.5 * self.drift("wave", (0.6, 2.0), (0.3, 4.0))

    def spares(self):
        return SPARES[self.sort]

    def tire(self, work):
        """One step of throwing himself about, 0..1 hard. Returns how much of it he has left."""
        self.tired = min(1.0, self.tired + work * STEP / TIRES)
        return 1.0 - WEARY * self.tired
