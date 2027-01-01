"""His heart: how fast and how strongly it beats, and the ECG trace of it.

Pure simulation (no Ren'Py). Injury.heart is one Heart, new with every body; Injury updates it every frame, before the
blood. It only reports: who dies and when is papa.injury's and papa.organs'. The card, the heartbeat sound and the
spurting arteries all read it. Sources and numbers: the flesh map design, section 5b.

    rate        beats a minute; 0 when it does not beat
    rhythm      "beats", "fibrillates" (it was destroyed and he is not dead yet) or "flat"
    strength    0..1: how strong a beat is
    beat        0..1: how far this beat is
    beats       how many have begun
    trace       the last SPAN s of his ECG, HZ values a second, newest last; 1 is a full R wave
"""
import collections
import math
import random

from papa.blood import REAL, along

REST, ASLEEP, MOST = 70.0, 62.0, 185.0      # beats a minute: at rest, out cold, and the most there is
# of his real blood lost -> beats a minute that make up for it (ATLS classes) ...
BLED = ((0.0, REST), (0.15, 95.0), (0.30, 118.0), (0.40, 140.0), (0.50, 150.0))
# ... and what is left of any rate in the last stage, when the heart gives up (relative bradycardia)
BLED_OUT = ((0.42, 1.0), (0.47, 0.6), (0.50, 0.3))
# beats a minute that each of these adds, at its most
PAIN, FEAR, EFFORT, RUSH, BURNING, CURRENT, SHOCK, NO_AIR = 35.0, 50.0, 60.0, 45.0, 15.0, 10.0, 30.0, 45.0
AIR_WANTS = 0.45            # air left at which the lack of it has raised his heart as far as it does
AIR_FAILS, AIR_LAST = 0.40, 0.3     # air left below which it slows instead, and what is left of the rate with none
DIVES = 0.85                # of the rate while he holds his breath under water (the diving reflex)
SKULL_SLOWS = 0.45          # of the rate that a skull full of blood takes (Cushing's reflex)
WALKS, RUNS = 30.0, 215.0   # px/s on his feet: more than a sway, and all the effort there is
EFFORTS = {"rise": 0.5, "crawl": 0.5}       # motion mode -> effort it takes (swimming: papa.swimming)
STRUGGLES = 0.7             # effort of one who is held and does not want to be
UP, DOWN = 3.0, 15.0        # s in which it is 2/3 of the way faster, and slower again
RETURNS = 30.0              # beats a minute a heart that starts again begins with

SWAY, JITTER = 0.08, 0.02   # share of a beat's length: between breathing in and out at rest, and by chance
IN = 0.4                    # of a breath is breathing in (papa.breathing)

HZ, SPAN = 72, 192.0 / 72.0
# (s into the beat, width in s, height) of the P, Q, R, S and T waves of a beat that lasts FULL s or more
WAVES = ((0.10, 0.025, 0.15), (0.19, 0.012, -0.12), (0.215, 0.015, 1.0), (0.245, 0.012, -0.28), (0.42, 0.045, 0.30))
FULL = 0.75
FIB = ((5.1, 1.0, 0.0), (7.7, 0.6, 1.0), (3.3, 0.4, 2.0))    # (Hz, share, phase) of the waves of a fibrillating heart
FIB_HIGH, FIB_LOW, FIB_FADES = 0.45, 0.06, 8.0      # its height at first and at last, and s by which 2/3 of that is gone


class Heart(object):
    def __init__(self, injury):
        self.injury, self.arena, self.actor = injury, injury.arena, injury.actor
        self.rate, self.strength = REST, 1.0
        self.rhythm = "beats"
        self.beat = 0.0
        self.beats = 0
        self._drive = REST          # the rate his nerves ask of it
        self._length = 60.0 / REST  # s, of this beat
        self._time = 0.0            # s, of the fibrillation's waves
        self._owed = 0.0            # part of a sample
        self._rng = random.Random(1)
        self.trace = collections.deque(maxlen=int(HZ * SPAN))
        for _ in range(self.trace.maxlen):
            self._sample(1.0 / HZ, False)

    @property
    def beating(self):
        """Whether it pumps: he lives and it was not destroyed."""
        return self.actor.brain.state != "broken" and self.injury.organs.stopped is None

    # --- what drives it -----------------------------------------------------------------------------------
    def effort(self):
        """0..1: how hard his body is working."""
        actor, brain = self.actor, self.actor.brain
        mode = actor.motion.mode
        work = actor.motion.swimmer.work if mode == "swim" else EFFORTS.get(mode, 0.0)
        if brain.will:
            if brain.grabbed:
                work = max(work, STRUGGLES)
            if mode == "stand":
                speed = abs(actor.body.P["pelvis"].velocity()[0])
                work = max(work, min(1.0, max(0.0, speed - WALKS) / (RUNS - WALKS)))
        return work

    def asked(self):
        """Beats a minute that everything which speeds it up or calms it asks for."""
        injury, actor, brain = self.injury, self.actor, self.actor.brain
        lost = (1.0 - injury.blood) * REAL
        rate = along(BLED, lost)[0]
        air = 1.0 - injury.organs.air
        rate += (NO_AIR * min(1.0, air / (1.0 - AIR_WANTS)) + RUSH * brain.adrenaline + SHOCK * injury.shock.level
                 + CURRENT * (actor in self.arena.traps.shocked))
        if brain.state == "ko":
            return rate - (REST - ASLEEP)
        fear = actor.mind.fear if brain.will else 0.0
        return (rate + PAIN * brain.pain / 100.0 + FEAR * min(1.0, fear) + EFFORT * self.effort()
                + BURNING * bool(self.arena.fire.alight(actor.body)))

    def failing(self):
        """0..1: what is left of that rate when the heart itself cannot keep it up."""
        injury = self.injury
        air = injury.organs.air
        left = along(BLED_OUT, (1.0 - injury.blood) * REAL)[0]
        if air < AIR_FAILS:
            left *= AIR_LAST + (1.0 - AIR_LAST) * air / AIR_FAILS
        if injury.breathing.doing == "holds":
            left *= DIVES
        return left * (1.0 - SKULL_SLOWS * injury.organs.pressure)

    # --- per frame ----------------------------------------------------------------------------------------
    def update(self, dt):
        injury = self.injury
        if self.beating:
            goal = min(MOST, self.asked())
            self._drive += (goal - self._drive) * (1.0 - math.exp(-dt / (UP if goal > self._drive else DOWN)))
            left = self.failing()
            if self.rhythm != "beats":
                self.beat, self.rhythm = 0.0, "beats"
                self._length = 60.0 / (self._drive * left)
                self.beats += 1
            self.rate = self._drive * left
            self.strength = injury.circulation.pressure * (0.5 + 0.5 * injury.blood) * math.sqrt(left)
        else:
            dead = self.actor.brain.state == "broken"
            self.rhythm = "flat" if dead else "fibrillates"
            self.rate, self._drive = 0.0, RETURNS
            self.strength = 0.0
        self._owed = min(self._owed + dt * HZ, float(self.trace.maxlen))
        while self._owed >= 1.0:
            self._owed -= 1.0
            self._sample(1.0 / HZ, self.rhythm == "beats" and injury.breathing.inhaling)

    def _sample(self, dt, inhaling):
        """The next value of the trace, dt s after the last."""
        value = 0.0
        if self.rhythm == "beats":
            self.beat += dt / self._length
            if self.beat >= 1.0:
                calm = min(1.0, REST / self.rate) ** 2
                sway = SWAY * calm * (IN - 1.0 if inhaling else IN)     # none of it on average
                length = (60.0 / self.rate) * (1.0 + sway + self._rng.gauss(0.0, JITTER))
                self.beat = (self.beat - 1.0) * self._length / length % 1.0
                self._length = length
                self.beats += 1
            value = self.strength * wave(self.beat * self._length, self._length)
        elif self.rhythm == "fibrillates":
            self._time += dt
            since = self.arena.now - self.injury.organs.stopped
            high = FIB_LOW + (FIB_HIGH - FIB_LOW) * math.exp(-since / FIB_FADES)
            value = high * sum(share * math.sin(math.tau * hz * self._time + phase) for hz, share, phase in FIB) / 1.6
        self.trace.append(value)


def wave(at, length):
    """The height of the ECG at s into a beat that lasts length s; a short beat has its waves closer together."""
    squeeze = math.sqrt(min(1.0, length / FULL))
    at /= squeeze
    return sum(high * math.exp(-0.5 * ((at - when) / wide) ** 2) for when, wide, high in WAVES)
