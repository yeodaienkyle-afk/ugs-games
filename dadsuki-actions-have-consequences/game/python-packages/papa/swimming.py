"""How he keeps his mouth over the water when he is out of his depth.

Pure simulation (no Ren'Py). Swimmer.step() is the mode "swim" of a papa.motion.Motion, which asks out_of_depth() first. He treads
water: his legs go round, his hands push it down in front of him, and both hold him up a little more than the water does by
itself. A whole man keeps that up; one with less to do it with has to work harder, tires, and goes under.

With his mouth under water he panics (`panic`, 0..1): he fights his way up with all he has, claws at the surface and at what holds him, and
twists. That wears him out fast, and it ends with his air: papa.breathing does the rest.
"""
import math

from papa import poses
from papa.physics import STEP

TREAD = poses.pose(0.92, 4, 0, -34, (("sh", 46, -34), ("sh", 38, -26)), ((-6, 30), (10, 30)))
LEGS, ARMS = 5.2, 4.3       # rad/s that they go round
KICK, SCULL = (24.0, 20.0), (18.0, 13.0)            # px, across and up
WADES = 40.0                # px his hips are under water from which it carries him ...
LEAVES = 0.0                # ... and until which he goes on
OUT = 30.0                  # px over the water where he wants his mouth
LIFT, SETTLES = 26.0, 7.0   # 1/s^2 per px that it is too low, and 1/s against his own speed
LIFT_MOST = 0.28            # of his weight, by all four limbs of a rested man
RIGHTS, RIGHTS_MOST = 9000.0, 5000.0      # px/s^2 per rad that his trunk is off, and the most
CALMS = 5.0                 # 1/s: how fast his trunk stops swaying
TREADS = 0.35               # how tired treading water keeps a whole man; one with half his strength twice as much
TIRES, RESTS = 60.0, 40.0   # s in which he gets 2/3 of the way there, and until he is rested again on land
LEGS_SHARE = 0.65           # of it that his legs do

PANICS, CALMS_DOWN = 1.6, 8.0       # s until he is beside himself with his mouth under water, and calm again over it
WEARS_OUT = 35.0            # s in which that takes 2/3 of what he has
FAILS, FAILING = 0.32, 0.28 # air left with which he can fight no more, and how much above that he begins to weaken
WILD = 1.7                  # times faster his limbs go than when he only treads water
WILD_LIFTS = 0.8            # and more that they hold him up
CLAWS = ((24.0, 26.0), (30.0, 74.0))        # px from his shoulder that his hands go: across, up; each the middle and how far around it
WILD_KICKS = 0.5            # wider
TWISTS, TWIST = 26.0, 5200.0        # deg that he throws himself about, and px/s^2 with which ...
UPRIGHT = (20.0, 110.0)     # ... if his mouth is so many px under water; near the surface he only wants up
SHAKES = 16.0               # deg, his head
AT_HAND = 0.35              # panic from which he goes for what holds him, two times out of three


class Swimmer(object):
    def __init__(self, motion):
        self.motion = motion
        self.tired = 0.0        # 0..1
        self.panic = 0.0        # 0..1
        self.work = 0.0         # 0..1: how hard he is at it
        self._legs = self._arms = 0.0       # rad that they have gone round

    def rest(self, dt):
        self.tired = max(0.0, self.tired - dt / RESTS)
        self.panic = max(0.0, self.panic - dt / CALMS_DOWN)
        self.work = 0.0

    def out_of_depth(self):
        """The water carries him, and he can do something about it."""
        m = self.motion
        water, hips, neck = m.arena.water, m.points.get("pelvis"), m.points.get("neck")
        if water is None or hips is None or not m.will:
            return False
        deep = water.under(hips.x, hips.y)
        if m.mode != "swim":
            return deep is not None and deep > WADES
        lies = water.under(neck.x, neck.y) if neck else None        # on his back or face in it, his hips may be out
        return max(-1.0 if d is None else d for d in (deep, lies)) > LEAVES

    def power(self):
        """0..1: what is left of his limbs, his strength and his breath for it."""
        return self.motion.effort * self._limbs() * (1.0 - self.tired ** 2)

    def _limbs(self):
        m = self.motion
        return LEGS_SHARE * sum(m.legs.values()) / 2.0 + (1.0 - LEGS_SHARE) * sum(m.arms.values()) / 2.0

    def _fights(self):
        """0..1: what fear of drowning gets out of him, whatever hurts him, until his air is gone."""
        injury, brain = self.motion.actor.injury, self.motion.actor.brain
        air = min(1.0, max(0.0, (injury.organs.air - FAILS) / FAILING))
        return self.panic * air * brain.consciousness / 100.0 * (1.0 - injury.shock.level)

    def step(self):
        m = self.motion
        if m.actor.injury.breathing.under:
            self.panic = min(1.0, self.panic + STEP / PANICS)
        else:
            self.panic = max(0.0, self.panic - STEP / CALMS_DOWN)
        wild = self._fights()
        mouth = m.actor.injury.breathing.mouth()
        deep = m.arena.water.under(*mouth) if mouth else None
        twists = wild * min(1.0, max(0.0, ((deep or 0.0) - UPRIGHT[0]) / (UPRIGHT[1] - UPRIGHT[0])))
        calm = m.effort
        m.effort = max(calm, wild)
        power = self.power()
        treads = min(1.0, TREADS / max(0.01, self._limbs() * max(calm, wild)))
        goal, time = (1.0, WEARS_OUT) if wild > treads else (treads, TIRES)
        self.tired += (goal - self.tired) * STEP / time
        self.work = max(treads, wild)
        self._legs += STEP * LEGS * (1.0 + WILD * wild)
        self._arms += STEP * ARMS * (1.0 + WILD * wild)
        m._blend(self._pose(wild, twists), 14.0 + 10.0 * wild)
        m._motors(m.pose, 0.35 + 0.65 * power, 1.5, self._at_the_hand(wild))
        self._hold_up(power, wild, twists)

    def _pose(self, wild, twists):
        """Going round, or wild: all of it larger, and his hands clawing for the surface in turn."""
        a, b = self._legs, self._arms
        hands = []
        for i, (at, x, up) in enumerate(TREAD.hands):
            turn = b + i * (0.8 + (math.pi - 0.8) * wild)
            x, dx = _mix(x, CLAWS[0][0], wild), _mix(SCULL[0], CLAWS[0][1], wild)
            up, dy = _mix(up, CLAWS[1][0], wild), _mix(SCULL[1], CLAWS[1][1], wild)
            hands.append((at, x + dx * math.cos(turn), up + dy * math.sin(turn)))
        (x0, up0), (x1, up1) = TREAD.feet
        kx, ky = KICK[0] * (1.0 + WILD_KICKS * wild), KICK[1] * (1.0 + WILD_KICKS * wild)
        feet = ((x0 + kx * math.cos(a), up0 + ky * math.sin(a)), (x1 - kx * math.cos(a), up1 - ky * math.sin(a)))
        return TREAD._replace(lean=TREAD.lean + TWISTS * twists * math.sin(b * 0.7), head=TREAD.head + SHAKES * wild * math.sin(b * 1.3),
                              hands=tuple(hands), feet=feet)

    def _at_the_hand(self, wild):
        """{side: (x, y)}: a hand at what holds him under, the other and now and then both at the surface."""
        m = self.motion
        held = m.arena.held
        turn = int(self._arms / math.tau)
        if wild < AT_HAND or held not in m.all or not m.able or turn % 3 == 2:
            return None
        side = m.able[turn % len(m.able)]
        return {side: (held.x + 10.0 * math.cos(self._arms * 2.0), held.y + 10.0 * math.sin(self._arms * 2.0))}

    def _hold_up(self, power, wild, twists):
        """What his limbs push the water down with holds his trunk up, and upright."""
        m = self.motion
        mouth = m.actor.injury.breathing.mouth()
        trunk = [m.points[n] for n in ("neck", "chest", "pelvis") if n in m.points]
        if mouth is None or len(trunk) < 3 or power <= 0.0:
            return
        water = m.arena.water
        low = OUT + (water.under(*mouth) or 0.0)
        g = m.actor.body.world.gravity
        up = min(LIFT_MOST * (1.0 + WILD_LIFTS * wild) * g * power, max(0.0, LIFT * low + SETTLES * m.vy))
        neck, chest, hips = trunk
        held = [p for p in (neck, chest) if p.inv_mass]     # by the shoulders, so that he hangs upright from it
        mass = sum(1.0 / p.inv_mass for p in held)
        lean = math.atan2(neck.x - hips.x, hips.y - neck.y) - math.radians(TREAD.lean) * m.actor.body.facing
        lean = math.atan2(math.sin(lean), math.cos(lean))
        sway = ((neck.x - neck.px) - (hips.x - hips.px)) / STEP
        way = max(-RIGHTS_MOST, min(RIGHTS_MOST, RIGHTS * lean)) + CALMS * sway + TWIST * twists * math.sin(self._arms * 0.7)
        for p in held:
            p.ay -= up * m.mass / mass
        neck.ax -= way * power
        hips.ax += way * power * (neck.inv_mass and hips.inv_mass / neck.inv_mass)


def _mix(a, b, share):
    return a + (b - a) * share
