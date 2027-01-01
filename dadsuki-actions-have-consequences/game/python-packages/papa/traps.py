"""Harm that goes on by itself: the traps fixed in the room, and electric current in his body (fire: papa.fire).

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks). All harm goes
through arena.hit, so the violence level applies: in Minimal a spike or saw only bruises and
nothing is cut.

Events: "trap" (a trap went off or bit; source = trap id).
"""
import collections
import math

from papa import damage
from papa.flesh import Touch
from papa.items import Blast
from papa.physics import angle_correct, seg_dist

MAX_TRAPS = 12              # the oldest goes when another is placed
BITE_EVENT_GAP = 0.2        # s between two "trap" events of one trap

# trap id -> the size (w, h) its sprite is drawn at
SIZES = {"spikes": (139, 66), "landmine": (59, 38), "crusher": (129, 166), "saw": (96, 96),
         "fan": (92, 206)}

SPIKE_HALF = 69.0           # px: half the length of the strip
SPIKE_HEIGHT = 45.0         # px: the points stand this high
SPIKE_DAMAGE = 8.0          # plus the arrival speed x SPIKE_PER_SPEED
SPIKE_PER_SPEED = 1.0 / 60.0
SPIKE_GAP = 0.6             # s before the same bone is pricked again

MINE_HALF = 29.0            # px
MINE_HEIGHT = 24.0
MINE_ARM = 0.7              # s after placing before it can go off
MINE_BLAST = Blast(0.0, 230.0, 935.0, 90.0)

CRUSHER_HALF = 64.0         # px: half the block's width
CRUSHER_HEIGHT = 122.0      # the block; the arm above it in the sprite is part of the rod
CRUSHER_UP = 412.0          # px over the floor: the block's bottom edge while it waits
CRUSHER_GAP = 26.0          # px between the block and the floor at the bottom of a slam
# s: waiting, falling, resting on the floor, rising
CRUSHER_CYCLE = (1.6, 0.22, 0.5, 1.0)
CRUSHER_DAMAGE = 45.0
CRUSHER_SPEED = 1500.0      # px/s: how fast it comes down on him ...
CRUSHER_FACE = 40.0         # ... and how many px of a part it meets
CRUSHER_SHOVE = 7.0         # px per step a prop is knocked out from under the block

SAW_R = 46.0                # px
SAW_DAMAGE = 14.0
SAW_GAP = 0.25              # s before the same bone is cut again
SAW_FLING = 520.0           # px/s along the blade's turn

# The fan stands on the floor on its pole (x); its head sits this far toward the blow and up
FAN_HEAD_X = 27.0
FAN_HEAD_UP = 161.0
FAN_REACH = 420.0           # px the wind carries
FAN_HALF = 100.0            # px: half the height of the stream (his trunk, not a bottle on the floor)
FAN_ACCEL = 3400.0          # px/s^2 right at the fan, falling to nothing at FAN_REACH
FAN_PROP_MASS = 6.0         # a prop this light or lighter takes the full wind

SHOCK_CHANCE = 0.25         # per physics step, that the muscles jerk
SHOCK_KICK = 0.07           # rad: largest jerk of a joint

TRAPS = collections.OrderedDict((
    ("spikes", "Spikes"), ("landmine", "Landmine"), ("crusher", "Crusher"), ("saw", "Saw"),
    ("fan", "Fan"),
))
ON_FLOOR = ("spikes", "landmine", "fan")


class Trap(object):
    def __init__(self, kind, x, y, now, facing):
        self.kind = kind
        self.x, self.y = x, y
        self.born = now
        self.facing = facing        # fan: +1 blows right, -1 left
        self.hit_at = {}            # Bone -> clock of its last wound
        self.said_at = -1e9
        self.dead = False


def crusher_bottom(trap, now, floor):
    """(y of the block's bottom edge, coming down or resting) at clock now."""
    wait, fall, rest, rise = CRUSHER_CYCLE
    t = (now - trap.born) % (wait + fall + rest + rise)
    low = floor - CRUSHER_GAP
    if t < wait:
        return floor - CRUSHER_UP, False
    t -= wait
    if t < fall:
        return floor - CRUSHER_UP + (low - floor - CRUSHER_UP) * (t / fall) ** 2, True
    t -= fall
    if t < rest:
        return low, True
    return low + (floor - CRUSHER_UP - low) * ((t - rest) / rise), False


class Traps(object):
    def __init__(self, arena):
        self.arena = arena
        self.items = []
        self.shocked = {}           # Actor -> clock the current stops

    # --- placing --------------------------------------------------------------------------
    def place(self, kind, x, y):
        """A new trap at (x, y): spikes, mines and fans stand on the floor, a crusher hangs
        over x, a saw stays where put; a fan blows toward the farther side wall."""
        if kind not in TRAPS:
            raise ValueError("unknown trap %r" % (kind,))
        arena = self.arena
        left, top, right, bottom = arena.world.bounds
        w, h = SIZES[kind]
        x = min(max(x, left + w / 2.0), right - w / 2.0)
        y = bottom if kind in ON_FLOOR else min(max(y, top + h / 2.0), bottom - h / 2.0)
        trap = Trap(kind, x, y, arena.now, 1 if x < (left + right) / 2.0 else -1)
        self.items.append(trap)
        del self.items[:-MAX_TRAPS]
        return trap

    def clear(self):
        self.items = []
        self.shocked = {}

    # --- current -----------------------------------------------------------------
    def shock(self, actor, seconds):
        if actor.serums.on("shockproof"):
            return
        self.shocked[actor] = max(self.shocked.get(actor, 0.0), self.arena.now + seconds)

    # --- arena hooks ----------------------------------------------------------------------
    def on_new_body(self):
        """A body was added or replaced: its shocks are gone with the old one."""
        self.shocked.pop(self.arena.actor, None)
        for trap in self.items:
            trap.hit_at = {}

    def before_frame(self, dt):
        """Once per frame, before the physics steps."""

    def before_step(self):
        """Before every physics step: the crushers and fans push, the current jerks."""
        arena = self.arena
        for trap in self.items:
            if trap.kind == "crusher":
                self._crush(trap)
            elif trap.kind == "fan":
                self._blow(trap)
        for actor, until in self.shocked.items():
            if arena.now >= until or actor not in arena.actors or arena.rng.random() >= SHOCK_CHANCE:
                continue
            body = actor.body
            for bone in body.bones:
                if bone.joints and body.connected(bone):
                    for j in bone.joints:
                        angle_correct(j.a, j.b, j.c, arena.rng.uniform(-SHOCK_KICK, SHOCK_KICK), False)

    def after_frame(self, dt):
        """Once per frame, after the physics steps: traps wound."""
        arena = self.arena
        for trap in self.items:
            if trap.kind == "spikes":
                self._prick(trap)
            elif trap.kind == "saw":
                self._saw(trap)
            elif trap.kind == "landmine":
                self._mine(trap)
        self.items = [t for t in self.items if not t.dead]
        self.shocked = {a: t for a, t in self.shocked.items() if arena.now < t}

    # --- the traps ------------------------------------------------------------------------
    def _bite(self, trap, bone, t, vx, vy, amount, kind, gap, touch=None, push=True):
        """Wound bone, unless this trap did so less than gap s ago."""
        arena = self.arena
        if arena.now - trap.hit_at.get(bone, -1e9) < gap:
            return
        trap.hit_at[bone] = arena.now
        arena.hit(bone, t, vx, vy, amount, kind, source=trap.kind, touch=touch, push=push)
        self._say(trap, bone.a.x, bone.a.y, amount)

    def _say(self, trap, x, y, strength):
        if self.arena.now - trap.said_at >= BITE_EVENT_GAP:
            trap.said_at = self.arena.now
            self.arena.emit("trap", x, y, strength, trap.kind)

    def _prick(self, trap):
        floor = self.arena.world.bottom
        for bone in self.arena.all_bones():
            half = bone.width * 0.5
            for p, t in ((bone.a, 0.0), (bone.b, 1.0)):
                if abs(p.x - trap.x) <= SPIKE_HALF and p.y + max(p.ry, half) >= floor - SPIKE_HEIGHT \
                        and bone.body.skin.gap(bone, p.x, p.y) is not None:
                    fall = max(0.0, p.velocity()[1])
                    self._bite(trap, bone, t, 0.0, -60.0, SPIKE_DAMAGE + fall * SPIKE_PER_SPEED, "sharp",
                               SPIKE_GAP, Touch(p.x, p.y, 0.0, way=(0.0, -1.0)))
                    break

    def _saw(self, trap):
        for bone in self.arena.all_bones():
            _d, t = seg_dist(trap.x, trap.y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)
            if not bone.body.skin.within(bone, trap.x, trap.y, SAW_R):
                continue
            x = bone.a.x + (bone.b.x - bone.a.x) * t
            y = bone.a.y + (bone.b.y - bone.a.y) * t
            n = math.hypot(x - trap.x, y - trap.y) or 1.0
            self._bite(trap, bone, t, -(y - trap.y) / n * SAW_FLING, (x - trap.x) / n * SAW_FLING,
                       SAW_DAMAGE, "sharp", SAW_GAP,
                       Touch(x, y, way=((x - trap.x) / n, (y - trap.y) / n) if n > 1.0 else None, grinds=True))

    def _mine(self, trap):
        arena = self.arena
        if arena.now - trap.born < MINE_ARM:
            return
        top = arena.world.bottom - MINE_HEIGHT
        stepped = any(abs(p.x - trap.x) <= MINE_HALF + p.rx and p.y + p.ry >= top
                      for b in arena.all_bones() for p in (b.a, b.b))
        stepped = stepped or any(prop.contains(trap.x, top) for prop in arena.props.items)
        if not stepped:
            return
        arena.detonate("landmine", MINE_BLAST, trap.x, top)
        trap.dead = True
        self._say(trap, trap.x, top, MINE_BLAST.damage)

    def _crush(self, trap):
        arena = self.arena
        left, top, right, floor = arena.world.bounds
        bottom, down = crusher_bottom(trap, arena.now, floor)
        upper = bottom - CRUSHER_HEIGHT
        squeeze = CRUSHER_CYCLE[0] * 0.5
        for bone in arena.all_bones():
            half = bone.width * 0.5
            for p, t in ((bone.a, 0.0), (bone.b, 1.0)):
                r = max(p.r, half * 0.6)
                side = CRUSHER_HALF + r - abs(p.x - trap.x)
                under = bottom + r - p.y
                if p.pinned or side <= 0.0 or under <= 0.0 or p.y + r <= upper:
                    continue
                if down and p.y > upper + CRUSHER_HEIGHT * 0.5:
                    p.y = min(p.y + under, floor - p.ry)
                    self._bite(trap, bone, t, 0.0, CRUSHER_SPEED, CRUSHER_DAMAGE, "blunt", squeeze,
                               Touch(p.x, p.y - r, CRUSHER_FACE), push=False)          # the block has moved him already
                else:       # walked or swung into the block's side or top
                    p.x += side if p.x >= trap.x else -side
        for prop in arena.props.items:
            reach = prop.R * 0.8
            if abs(prop.x - trap.x) >= CRUSHER_HALF + reach or not upper - reach < prop.y < bottom + reach:
                continue
            prop.wake()
            if down and prop not in trap.hit_at:
                trap.hit_at[prop] = arena.now
                arena.props.damage(prop, CRUSHER_DAMAGE * 2.0)
            step = CRUSHER_SHOVE if prop.x >= trap.x else -CRUSHER_SHOVE
            for p in prop.points:
                p.x += step
                p.px += step
        if not down:
            for key in [k for k in trap.hit_at if k in arena.props.items]:
                del trap.hit_at[key]

    def _blow(self, trap):
        arena = self.arena

        head_x, head_y = trap.x + FAN_HEAD_X * trap.facing, trap.y - FAN_HEAD_UP

        def wind(p):
            along = (p.x - head_x) * trap.facing
            if not 0.0 < along < FAN_REACH or abs(p.y - head_y) > FAN_HALF:
                return 0.0
            return trap.facing * FAN_ACCEL * (1.0 - along / FAN_REACH)

        for actor in arena.actors:
            for p in actor.body.P.values():
                p.ax += wind(p)
        for prop in arena.props.items:
            push = [wind(p) for p in prop.points]
            if any(push):
                prop.wake()
                light = min(1.0, FAN_PROP_MASS / prop.mass)
                for p, a in zip(prop.points, push):
                    p.ax += a * light
