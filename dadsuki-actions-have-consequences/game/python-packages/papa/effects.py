"""Effects pools: blood and spark particles, bits of him, debris, smoke, flashes and tracers.

Pure simulation (no Ren'Py): a displayable reads the pools and draws them. Units are pixels
and seconds; +y points down. Pools are capped deques, so the oldest entry is dropped in O(1)
when a cap is hit. Times ("born", the `now` arguments) are the game clock, so effects stop
when the game does.

Only injuries (papa.injury) call blood(), and not at a level without blood, so such a level gets no stains
(papa.blood.Stains: what landed). Everything
else here is for the eyes and draws from its own random generator (self.frng): spawning it
never changes what the shared game generator does next. `muted` names the groups that are switched
off: "blood" (drops, and so stains) and "hits" (sparks, rings, stars, chips, dust).
"""
import collections
import math
import random
from collections import deque

from .blood import Stains
from .physics import GRAVITY

MAX_PARTICLES = 700
MAX_PUFFS = 90
MAX_FLASHES = 24
MAX_TRACERS = 40
MAX_SCORCHES = 10
MAX_DEBRIS = 80
MAX_MISTS = 12
MIST_SHARE = 0.35         # of what was destroyed far too much: the rest of it is thrown (fling, bit)
MIST_LIFE = 0.8           # s until the last speck of it is gone
MIST_LEAST = 1.5          # it is as large as if he was destroyed so many times more
MIST_REACH = 42.0         # px it streaks along the way of what did it, for each time over he was destroyed, at MIST_FAST px/s
MIST_FAST = 500.0
MIST_FARTHEST = 300.0     # px it streaks at most, however fast that came
MIST_SPREAD = 11.0        # px it spreads to the sides, likewise; both more, the more of him is in it
MAX_DROPS = 160           # splashes and bubbles
MAX_BITS = 320            # of him, on the floor and in the air
BIT_SIZES = (2, 2, 2, 3, 3, 3, 3, 4, 4, 5, 6)      # px; a few large ones, that the eye can follow
# The air stops what flies the sooner, the faster and the smaller it is: over so many px for each px of its size it takes
# 2/3 of its speed. So he sees it leave fast and slow down, and most of it falls before it gets to the side walls.
AIR = 50.0
# How what is torn off him flies: most of it along the way of what did it ...
CONE = 0.2                # rad either way, for two thirds
FALLS, FLIES_BACK = 0.15, 0.06      # ... these shares only fall off him, or come back at what hit him
SLOWEST, FASTEST = 0.06, 1.15       # of the speed it is thrown at; more of it is slow, so its trail gets thinner with distance
STICKS = 0.42             # share of the drops thrown out of him that fly at the back wall, and stick there near him and beyond
NEAR_FLOOR = 70.0         # px above the floor: what is driven down there splashes out sideways

WET_HIT = 200.0           # px/s from which a bit leaves blood on what it hits

RING_LIFE = 0.35          # s
BLOOD_LIFE = 3.0          # s: blood that never lands fades out
SPARK_LIFE = 0.45         # s
SPARK_DRAG = 0.9          # per-second velocity kept by sparks (they fly straight, no gravity)
DROP_SIZES = (2, 2, 3, 3, 4)       # px, squares

SIDE_WALL = 8.0           # px: where the side walls' faces are (the room's edge strips)
BACK_SHARE = 0.16         # share of drops that fly toward the back wall and stick to it
BACK_FLIGHT = (0.06, 0.4)  # s such a drop flies before it hits the back wall

TRACER_LIFE = 0.09        # s
MUZZLE_LIFE = 0.07        # s
STAR_LIFE = 0.11          # s: the comic star where a blow lands
SMOKE_LIFE = 0.9          # s
DUST_LIFE = 0.55          # s
FIRE_LIFE = 0.32          # s
FUME_LIFE = 1.1           # s: a wisp off what acid eats
PUFF_DRAG = 0.08          # per-second velocity kept by smoke and dust
SMOKE_RISE = 40.0         # px/s^2 smoke and fire drift upward
SOOT_LIFE = 2.2           # s: the black smoke of something that burns
DUST_SPEED = 260.0        # px/s dust spreads sideways along the floor

# debris kind -> (life s, bounce kept, drag on the floor kept per bounce)
DEBRIS = {"chip": (1.1, 0.35, 0.55), "shell": (6.0, 0.45, 0.6), "shell_red": (6.0, 0.4, 0.55)}
DEBRIS_R = 3.0            # px above the floor where debris rests


BUBBLE_RISES = 95.0       # px/s
BLEEDS = 0.022            # of a whole cloud of blood in water, by a drop, for each px^2 of it
IN_WATER = 0.02           # per-second velocity kept by what sinks in water ...
SINKS = 60.0              # ... at about so many px/s


def _fly(p, dt):
    """A drop or a bit goes on for dt, through the air (AIR), and falls."""
    vx, vy = p.vx, p.vy
    slow = 1.0 / (1.0 + math.sqrt(vx * vx + vy * vy) * dt / (AIR * p.size))
    p.vx, p.vy = vx * slow, vy * slow + GRAVITY * dt
    p.x += (vx + p.vx) * 0.5 * dt
    p.y += (vy + p.vy) * 0.5 * dt


class Drop(object):
    """Water: a drop of a splash, that flies until it falls on something, or a bubble (bubble), that goes up to the surface."""
    __slots__ = ("x", "y", "vx", "vy", "size", "bubble")

    def __init__(self, x, y, vx, vy, size, bubble):
        self.x, self.y, self.vx, self.vy, self.size, self.bubble = x, y, vx, vy, size, bubble


class Particle(object):
    """kind is "blood" or "spark"; `shade` (0..1) picks a colour from the renderer's ramp.
    back: a drop that will stick to the back wall when its life ends."""
    __slots__ = ("x", "y", "vx", "vy", "life", "max_life", "kind", "size", "shade", "back")

    def __init__(self, x, y, vx, vy, life, kind, size, shade, back=False):
        self.x = x
        self.y = y
        self.vx = vx
        self.vy = vy
        self.life = life
        self.max_life = life
        self.kind = kind
        self.size = size
        self.shade = shade
        self.back = back


class Ring(object):
    """Expanding impact ring; the renderer derives progress from (now - born) / RING_LIFE."""
    __slots__ = ("x", "y", "size", "born")

    def __init__(self, x, y, size, born):
        self.x = x
        self.y = y
        self.size = size
        self.born = born


class Puff(object):
    """A soft cloud that grows from size to size + grow while it fades. kind: "smoke",
    "dust", "fire", "acid" or "soot"."""
    __slots__ = ("x", "y", "vx", "vy", "born", "life", "size", "grow", "kind")

    def __init__(self, x, y, vx, vy, born, life, size, grow, kind):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.born, self.life, self.size, self.grow, self.kind = born, life, size, grow, kind


class Flash(object):
    """A burst drawn for a moment: kind "muzzle" (pointing along angle, rad) or "star" (a
    blow landing)."""
    __slots__ = ("x", "y", "size", "born", "life", "kind", "angle")

    def __init__(self, x, y, size, born, life, kind, angle=0.0):
        self.x, self.y, self.size = x, y, size
        self.born, self.life, self.kind, self.angle = born, life, kind, angle


class Tracer(object):
    __slots__ = ("x0", "y0", "x1", "y1", "born")

    def __init__(self, x0, y0, x1, y1, born):
        self.x0, self.y0, self.x1, self.y1, self.born = x0, y0, x1, y1, born


class Scorch(object):
    """A burnt mark; on the floor (flat) or on the back wall."""
    __slots__ = ("x", "y", "size", "floor")

    def __init__(self, x, y, size, floor):
        self.x, self.y, self.size, self.floor = x, y, size, floor


class Bit(object):
    """A small square of him, torn off, of what Sheet.stuff says. It falls, bounces once and lies."""
    __slots__ = ("x", "y", "vx", "vy", "size", "stuff", "shade")

    def __init__(self, x, y, vx, vy, size, stuff, shade):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.size, self.stuff, self.shade = size, stuff, shade


class Mist(object):
    """The finest of a part of him that burst: a streak of specks from (x, y), wide `size` px at first, that shoots out
    `reach` px along the unit vector (ux, uy), widens by `spread` px, thins out, sinks and is gone. amount: cells of him in
    it; stuff: what of him, most of it first."""
    __slots__ = ("x", "y", "ux", "uy", "size", "reach", "spread", "amount", "stuff", "born", "seed")

    def __init__(self, x, y, ux, uy, size, reach, spread, amount, stuff, born, seed):
        self.x, self.y, self.ux, self.uy, self.size, self.reach, self.spread = x, y, ux, uy, size, reach, spread
        self.amount, self.stuff, self.born, self.seed = amount, stuff, born, seed


class Debris(object):
    """A small thing that flies, bounces and comes to rest: a chip, a shell.
    kind is a key of DEBRIS; angle and spin in degrees."""
    __slots__ = ("x", "y", "vx", "vy", "angle", "spin", "kind", "life")

    def __init__(self, x, y, vx, vy, spin, kind):
        self.x, self.y, self.vx, self.vy = x, y, vx, vy
        self.angle = 0.0
        self.spin = spin
        self.kind = kind
        self.life = DEBRIS[kind][0]


class Effects(object):
    def __init__(self, floor_y, width, seed=None, rng=None):
        """rng: a random.Random to share (the arena's); otherwise one seeded with seed."""
        self.floor_y = floor_y
        self.width = width
        self.rng = rng if rng is not None else random.Random(seed)
        self.frng = random.Random(0 if seed is None else seed)    # repeats with a seeded arena
        self.muted = frozenset()
        self.particles = deque(maxlen=MAX_PARTICLES)
        self.stains = Stains(width, floor_y, self.frng)
        self.rings = []
        self.puffs = deque(maxlen=MAX_PUFFS)
        self.flashes = deque(maxlen=MAX_FLASHES)
        self.tracers = deque(maxlen=MAX_TRACERS)
        self.scorches = deque(maxlen=MAX_SCORCHES)
        self.debris = deque(maxlen=MAX_DEBRIS)
        self.bits = deque(maxlen=MAX_BITS)
        self.mists = deque(maxlen=MAX_MISTS)
        self.drops = deque(maxlen=MAX_DROPS)
        self.water = None       # the papa.water.Water of the room, if there is one
        self.now = 0.0          # clock of the last update

    # --- spawning -------------------------------------------------------------------------
    def blood(self, x, y, vx, vy, sticks=BACK_SHARE):
        """One drop leaves (x, y) at this velocity. sticks: the odds that it flies at the back wall."""
        if "blood" in self.muted:
            return
        rnd = self.frng.random
        p = Particle(x, y, vx, vy, BLOOD_LIFE, "blood", DROP_SIZES[int(rnd() * len(DROP_SIZES))], rnd())
        if rnd() < sticks:
            p.back = True
            p.life = BACK_FLIGHT[0] + rnd() * (BACK_FLIGHT[1] - BACK_FLIGHT[0])
        self.particles.append(p)

    def sparks(self, x, y, n):
        """Spawn n short-lived sparks flying out in all directions."""
        if "hits" in self.muted:
            return
        rnd = self.rng.random
        for _ in range(n):
            ang = rnd() * math.tau
            speed = 150.0 + rnd() * 450.0
            self.particles.append(Particle(
                x, y, math.cos(ang) * speed, math.sin(ang) * speed,
                SPARK_LIFE * (0.5 + rnd()), "spark", 1.5 + rnd() * 1.5, rnd()))

    def ring(self, x, y, size, now):
        if "hits" in self.muted:
            return
        self.rings.append(Ring(x, y, size, now))

    def puff(self, x, y, vx, vy, size, grow, now, kind="smoke"):
        life = {"smoke": SMOKE_LIFE, "dust": DUST_LIFE, "fire": FIRE_LIFE, "acid": FUME_LIFE, "soot": SOOT_LIFE}[kind]
        r = self.frng
        self.puffs.append(Puff(x, y, vx, vy, now, life * r.uniform(0.75, 1.15), size, grow, kind))

    def smoke(self, x, y, n, size, now, spread=30.0):
        """n smoke puffs of about size px, scattered within spread px of (x, y)."""
        r = self.frng
        for _ in range(n):
            self.puff(x + r.uniform(-spread, spread), y + r.uniform(-spread, spread),
                      r.uniform(-60.0, 60.0), r.uniform(-60.0, 20.0),
                      size * r.uniform(0.6, 1.0), size * r.uniform(0.8, 1.6), now)

    def dust(self, x, strength, now):
        """A landing at strength px/s: dust rolling out both ways along the floor, and a
        few crumbs."""
        if "hits" in self.muted:
            return
        r = self.frng
        k = min(1.0, strength / 2000.0)
        for i in range(4 + int(6 * k)):
            side = -1.0 if i % 2 else 1.0
            self.puff(x + side * r.uniform(0.0, 18.0), self.floor_y - r.uniform(2.0, 8.0),
                      side * r.uniform(0.2, 1.0) * DUST_SPEED * (0.4 + k), r.uniform(-30.0, 0.0),
                      8.0 + 10.0 * k, 16.0 + 26.0 * k, now, "dust")
        self.chips(x, self.floor_y - 4.0, 0.0, -150.0 - 200.0 * k, int(5 * k))

    def star(self, x, y, size, now):
        """A blow landing at (x, y): a burst about size px wide, turned at random."""
        if "hits" in self.muted:
            return
        self.flashes.append(Flash(x, y, size, now, STAR_LIFE, "star", self.frng.uniform(0.0, math.tau)))

    def splash(self, x, y, size, speed):
        """Something `size` px across went through the surface of the water at (x, y), at `speed` px/s (+ down)."""
        r = self.frng
        k = min(1.0, abs(speed) / 900.0)
        for _ in range(int(3 + 14 * k * min(1.5, size / 30.0))):
            way = r.gauss(0.0, 0.45)
            up = r.uniform(0.25, 1.0) * (140.0 + 420.0 * k)
            self.drops.append(Drop(x + r.uniform(-0.6, 0.6) * size, y - 2.0, math.sin(way) * up, -math.cos(way) * up, r.choice((2, 2, 3, 4)), False))
        if speed > 0.0:
            for _ in range(int(7 * k)):
                self.bubble(x + r.uniform(-0.5, 0.5) * size, y + r.uniform(8.0, 50.0) * (0.4 + k))

    def bubble(self, x, y):
        r = self.frng
        self.drops.append(Drop(x + r.uniform(-4.0, 4.0), y + r.uniform(-4.0, 4.0), r.uniform(-12.0, 12.0), 0.0, r.choice((3, 3, 4, 5, 6)), True))

    def muzzle(self, x, y, angle, size, now):
        self.flashes.append(Flash(x, y, size, now, MUZZLE_LIFE, "muzzle", angle))
        self.puff(x, y, math.cos(angle) * 140.0, math.sin(angle) * 140.0, size * 0.18, size * 0.6, now)

    def tracer(self, x0, y0, x1, y1, now):
        self.tracers.append(Tracer(x0, y0, x1, y1, now))

    def blast(self, x, y, radius, now):
        """What an explosion of this radius leaves: smoke, fire, rubble and a scorch mark,
        on the floor if it went off low, else on the back wall. (Its flash is the
        playground's own: it must cover the blast's radius.)"""
        r = self.frng
        self.smoke(x, y, 14, radius * 0.2, now, radius * 0.18)
        for _ in range(8):
            a = r.uniform(0.0, math.tau)
            v = r.uniform(0.6, 1.4) * radius
            self.puff(x, y, math.cos(a) * v * 2.0, math.sin(a) * v * 2.0, radius * 0.08,
                      radius * 0.14, now, "fire")
        self.chips(x, y, 0.0, -300.0, 14)
        low = y > self.floor_y - radius * 0.45
        self.scorches.append(Scorch(x, self.floor_y if low else y, radius * 0.3, low))

    def chips(self, x, y, vx, vy, n):
        """n small bits thrown from (x, y) around velocity (vx, vy)."""
        if "hits" in self.muted:
            return
        r = self.frng
        for _ in range(n):
            self.drop("chip", x, y, vx + r.uniform(-220.0, 220.0), vy + r.uniform(-220.0, 120.0))

    def burst(self, spots, amount, force, vx, vy, stuff):
        """`amount` cells of him were destroyed `force` times over, and a share of them is mist now. spots, stuff: where and
        what some of them are; (vx, vy): the way it flies."""
        if "blood" in self.muted:
            return
        r, n = self.frng, float(len(spots))
        x, y = sum(s[0] for s in spots) / n, sum(s[1] for s in spots) / n
        size = max(6.0, 1.5 * math.sqrt(sum((s[0] - x) ** 2 + (s[1] - y) ** 2 for s in spots) / n))
        far = min(6.0, MIST_LEAST + force) * (0.6 + 0.4 * min(2.0, amount / 200.0))
        most = [s for s, _n in collections.Counter(stuff).most_common(3)]
        speed = math.hypot(vx, vy)
        self.mists.append(Mist(x, y, vx / (speed or 1.0), vy / (speed or 1.0), size, min(MIST_FARTHEST, MIST_REACH * far * speed / MIST_FAST),
                               MIST_SPREAD * far, amount * MIST_SHARE, most, self.now, r.random()))

    def _thrown(self, y, vx, vy):
        """The velocity of one piece of him that something which went along (vx, vy) throws from height y."""
        r = self.frng
        speed, way, luck = math.hypot(vx, vy), math.atan2(vy, vx), r.random()
        if luck < FLIES_BACK:
            way, k = way + math.pi + r.gauss(0.0, 0.5), r.uniform(0.1, 0.35)
        elif luck < FLIES_BACK + FALLS:
            way, k = way + r.gauss(0.0, 0.6), r.uniform(0.05, 0.4)
        else:
            way, k = way + r.gauss(0.0, CONE), SLOWEST + (FASTEST - SLOWEST) * r.random() ** 1.5
        ux, uy = math.cos(way), math.sin(way)
        if uy > 0.3 and y > self.floor_y - NEAR_FLOOR:
            up = min(1.2, abs(r.gauss(0.3, 0.25)))
            ux, uy = math.copysign(math.cos(up), ux if abs(ux) > 0.4 else r.random() - 0.5), -math.sin(up)
        return ux * speed * k + r.uniform(-60.0, 60.0), uy * speed * k + r.uniform(-150.0, 40.0)

    def fling(self, x, y, vx, vy):
        """One drop of what burst is thrown from (x, y) along (vx, vy)."""
        if "blood" in self.muted:
            return
        self.blood(x, y, *self._thrown(y, vx, vy), STICKS)

    def bit(self, x, y, vx, vy, stuff):
        """One bit of him flies off, thrown along (vx, vy)."""
        r = self.frng
        self.bits.append(Bit(x, y, *self._thrown(y, vx, vy), r.choice(BIT_SIZES), stuff, r.random()))

    def drop(self, kind, x, y, vx, vy):
        """Throw one piece of debris (a key of DEBRIS), tumbling."""
        self.debris.append(Debris(x, y, vx, vy, self.frng.uniform(-720.0, 720.0), kind))

    # --- per frame ------------------------------------------------------------------------
    def wet(self, x, y):
        """Whether (x, y) is under water."""
        return self.water is not None and self.water.covers(x, y)

    def _flow(self, dt):
        """The drops and the bubbles go on."""
        still = deque(maxlen=MAX_DROPS)
        for d in self.drops:
            under = self.wet(d.x, d.y)
            if d.bubble:
                if not under:
                    continue
                d.vy += (-BUBBLE_RISES * (0.6 + d.size / 8.0) - d.vy) * min(1.0, 6.0 * dt)
                d.vx += self.frng.uniform(-260.0, 260.0) * dt
            else:
                if d.y > self.floor_y or under and d.vy > 0.0:
                    continue
                d.vy += GRAVITY * dt
            d.x += d.vx * dt
            d.y += d.vy * dt
            if SIDE_WALL < d.x < self.width - SIDE_WALL:
                still.append(d)
        self.drops = still

    def _sink(self, p, dt):
        """A bit or a piece of debris goes down slowly in water."""
        slow = IN_WATER ** dt
        p.vx, p.vy = p.vx * slow, SINKS + (p.vy - SINKS) * slow
        p.x += p.vx * dt
        p.y += p.vy * dt

    def update(self, dt, now):
        floor, width, wet = self.floor_y, self.width, self.wet
        drag = SPARK_DRAG ** dt
        alive = deque(maxlen=MAX_PARTICLES)
        keep = alive.append
        for p in self.particles:
            p.life -= dt
            blood = p.kind == "blood"
            if blood and wet(p.x, p.y):
                self.water.bleed(p.x, p.y, p.vx, p.vy, p.size * p.size * BLEEDS)
                continue
            if p.life <= 0.0:
                if p.back and p.y < floor:
                    self.stains.splat(p.x, p.y, p.size)
                continue
            if blood:
                _fly(p, dt)
            else:
                p.vx *= drag
                p.vy *= drag
                p.x += p.vx * dt
                p.y += p.vy * dt
            if blood:
                if p.y >= floor:
                    self.stains.land(min(max(p.x, SIDE_WALL), width - SIDE_WALL), p.size)
                    continue
                if p.x < SIDE_WALL or p.x > width - SIDE_WALL:
                    self.stains.splat(SIDE_WALL if p.x < SIDE_WALL else width - SIDE_WALL, p.y, p.size)
                    continue
            keep(p)
        self.particles = alive

        self.now = now
        self.stains.update(dt)
        if self.puffs:
            slow = PUFF_DRAG ** dt
            for p in self.puffs:
                p.vx *= slow
                p.vy *= slow
                if p.kind != "dust":
                    p.vy -= SMOKE_RISE * dt
                p.x += p.vx * dt
                p.y += p.vy * dt
        if self.drops:
            self._flow(dt)
        for d in self.debris:
            self._tumble(d, dt)
        for b in self.bits:
            if b.vx or b.vy or b.y < floor - b.size:
                self._fall(b, dt)

        if self.rings:
            self.rings = [r for r in self.rings if now - r.born < RING_LIFE]
        _expire(self.mists, lambda m: now - m.born < MIST_LIFE)
        _expire(self.puffs, lambda p: now - p.born < p.life)
        _expire(self.flashes, lambda f: now - f.born < f.life)
        _expire(self.tracers, lambda t: now - t.born < TRACER_LIFE)
        _expire(self.debris, lambda d: d.life > 0.0)

    def _fall(self, b, dt):
        if self.wet(b.x, b.y):
            self._sink(b, dt)
            if b.y >= self.floor_y - b.size / 2.0:
                b.y, b.vx, b.vy = self.floor_y - b.size / 2.0, 0.0, 0.0
            return
        _fly(b, dt)
        if b.x < SIDE_WALL or b.x > self.width - SIDE_WALL:
            b.x = min(max(b.x, SIDE_WALL), self.width - SIDE_WALL)
            if abs(b.vx) > WET_HIT and b.y < self.floor_y and "blood" not in self.muted:
                self.stains.splat(b.x, b.y, b.size)
            b.vx = -b.vx * 0.2
        rest = self.floor_y - b.size / 2.0
        if b.y >= rest:
            b.y = rest
            if b.vy > WET_HIT and "blood" not in self.muted:
                self.stains.land(b.x, b.size)
            b.vx *= 0.4
            b.vy = -b.vy * 0.25
            if b.vy > -70.0:
                b.vx = b.vy = 0.0

    def _tumble(self, d, dt):
        d.life -= dt
        rest = self.floor_y - DEBRIS_R
        if d.y >= rest and not d.vy and not d.vx:
            return
        if self.wet(d.x, d.y):
            self._sink(d, dt)
        else:
            d.vy += GRAVITY * dt
            d.x += d.vx * dt
            d.y += d.vy * dt
        d.angle += d.spin * dt
        if d.x < SIDE_WALL or d.x > self.width - SIDE_WALL:
            d.x = min(max(d.x, SIDE_WALL), self.width - SIDE_WALL)
            d.vx = -d.vx * 0.5
        if d.y >= rest:
            _, bounce, grip = DEBRIS[d.kind]
            d.y = rest
            d.vx *= grip
            d.spin *= grip
            d.vy = -d.vy * bounce
            if d.vy > -60.0:        # too slow to leave the floor again: lie still and flat
                d.vy = d.vx = d.spin = 0.0
                d.angle = 0.0

    def clear(self):
        for pool in (self.particles, self.puffs, self.flashes, self.tracers,
                     self.scorches, self.debris, self.bits, self.mists, self.drops):
            pool.clear()
        if self.water is not None:
            self.water.clear()
        del self.rings[:]
        self.stains.clear()


def _expire(pool, alive):
    """Drop the dead entries of a deque in place, keeping its cap and order."""
    for _ in range(len(pool)):
        item = pool.popleft()
        if alive(item):
            pool.append(item)
