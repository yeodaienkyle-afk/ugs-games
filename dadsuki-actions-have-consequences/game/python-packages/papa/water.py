"""The water of the room: a glass tank that fills one of its corners.

Pure simulation (no Ren'Py). arena.water is one Water (Arena(pool=(width, depth))), or None: a system of papa.arena (see its
doc for the hooks) and a solver of its World, for the pane of glass. It is deeper than he is tall.

What is in it is lifted by what it displaces and slowed by it, so a body falls slowly there, hangs in it and turns. Whether
he floats is decided by his chest: with full lungs he just does, with water in them he goes down (in life: at full lungs
all of 98 men floated in fresh water, breathed out only 7% did, pubmed.ncbi.nlm.nih.gov/617991). Things float or sink by
items.Item.density. It puts fire out, and blood spreads in it.

    under(x, y)     px that a spot is under water, below 0 over it; None beside the tank
    level(x)        y of the surface there, with its waves
    clouds          Cloud: blood in it
"""
import collections
import math

from papa.body import TORSO_BONES
from papa.flex import part
from papa.physics import CONTACT_SLOP, STEP, Impact, seg_dist

RIM = 62.0                  # px the glass stands over the surface
GLASS = 10.0                # px thick
DRAG, DRAG_FAST = 1.4, 0.011        # of its speed that a body loses per s, and more for each px/s
PROP_DRAG = 0.5             # of that, for an item
SPLASH = 180.0              # px/s at which something meets the surface that makes one ...
SPLASH_GAP = 0.12           # s between two of them ...
BOUNCES = 0.25              # speed kept off the glass
SCRAPES = 0.9               # speed kept along its rim, per step
IMPACT = 250.0              # px/s from which meeting the glass is a blow (as physics.BOUNCE_MIN)
# How much more than itself of water a part of him displaces: 1 floats. His chest: with nothing in his lungs but water, and
# with a whole breath more.
LIFTS = {"head": 0.97, "torso_lower": 0.99, "upper_arm": 0.95, "forearm": 0.94, "hand": 0.94, "thigh": 0.94, "shin": 0.93, "foot": 0.93}
CHEST, CHEST_AIR = 0.94, 0.36
CLEARS = 1.1 * CONTACT_SLOP # px off the floor that what floats is, so that it can leave it
SIZE = 12.0                 # px over which something goes from dry to under water

COLUMN = 14.0               # px between two spots of the surface
WAVE_PULL, WAVE_BACK, WAVE_DAMP = 90.0, 5.0, 1.1    # 1/s^2 to its neighbours and to rest, and 1/s that it loses
WAVE_MOST = 30.0            # px
WAVE_REST = 0.05            # px and px/s: calmer than that it is still

CLOUDS = 70                 # at once
CLOUD_LIFE = 14.0           # s
CLOUD_GROWS = 7.0           # px/s
CLOUD_NEAR = 16.0           # px within which blood goes into the cloud that is there


class Cloud(object):
    """Blood in the water around (x, y): `size` px across, `much` 0..1 of it."""
    __slots__ = ("x", "y", "vx", "vy", "size", "much", "born")

    def __init__(self, x, y, vx, vy, size, much, born):
        self.x, self.y, self.vx, self.vy, self.size, self.much, self.born = x, y, vx, vy, size, much, born


class Water(object):
    def __init__(self, arena, width, depth):
        self.arena = arena
        _left, _top, right, floor = arena.world.bounds
        self.left, self.right = right - width, right        # of the water
        self.top, self.floor = floor - depth, floor
        self.rim = self.top - RIM                           # of the glass, from left - GLASS to left
        n = int(width / COLUMN) + 1
        self.waves, self._speeds = [0.0] * n, [0.0] * n
        self.still = True
        self.clouds = collections.deque(maxlen=CLOUDS)
        self._wet = {}              # Bone or Prop -> it was under water in the last frame
        self._splashed = -1e9
        self._bodies, self._items, self._rising = [], [], []       # what is in it in this frame
        arena.world.solvers.append(self)

    # --- where it is -----------------------------------------------------------------------------------
    def level(self, x):
        k = min(max((x - self.left) / COLUMN, 0.0), len(self.waves) - 1.001)
        i = int(k)
        return self.top - self.waves[i] - (self.waves[i + 1] - self.waves[i]) * (k - i)

    def under(self, x, y):
        return y - self.level(x) if self.left <= x <= self.right else None

    def covers(self, x, y):
        """Whether that spot is under water."""
        return self.left <= x <= self.right and y > self.level(x)

    def side(self, x):
        """(left, right) of the room on the side of the glass where x is."""
        left, _, right, _ = self.arena.world.bounds
        return (self.left, right) if x > self.left - GLASS / 2.0 else (left, self.left - GLASS)

    # --- the arena's hooks -----------------------------------------------------------------------------
    def on_new_body(self):
        bones = {b for a in self.arena.actors for b in a.body.bones}
        self._wet = {t: w for t, w in self._wet.items() if t in bones or t in self.arena.props.items}

    def clear(self):
        self.clouds.clear()

    def before_frame(self, dt):
        """Once per frame: what is in it, and how it is carried."""
        self._bodies, self._items, self._rising = [], [], []
        g = self.arena.world.gravity
        if g <= 0.0:                    # nothing is carried where nothing falls; it slows all the same
            g = 0.0
        self._g = g
        for actor in self.arena.actors:
            points, trunk = {}, {}
            for bone in actor.body.bones:
                if max(bone.a.x, bone.b.x) < self.left or max(bone.a.y, bone.b.y) < self.top - WAVE_MOST:
                    continue
                lift = self._lift(actor, bone)
                if bone.name in TORSO_BONES:
                    trunk[bone] = lift
                for p in (bone.a, bone.b):
                    points.setdefault(p, []).append(lift)
            for p in actor.body.torso_points if trunk else ():      # shoulders and hips are his trunk, not his limbs
                near = min(trunk, key=lambda b: seg_dist(p.x, p.y, b.a.x, b.a.y, b.b.x, b.b.y)[0])
                points[p] = [trunk[near]]
            lifted = [(p, sum(v) / len(v)) for p, v in points.items()]
            self._bodies += lifted
            if sum((lift - 1.0) / p.inv_mass for p, lift in lifted if p.inv_mass and self.covers(p.x, p.y)) > 0.0:
                self._rising += [p for p, _lift in lifted]
        for prop in self.arena.props.items:
            if prop.x + prop.R > self.left and prop.y + prop.R > self.top - WAVE_MOST:
                self._items.append(prop)

    def _lift(self, actor, bone):
        if bone.name == "torso_upper":
            return CHEST + CHEST_AIR * (actor.injury.breathing.chest if bone.body.connected(bone) else 0.0)
        return LIFTS[part(bone.name)]

    def before_step(self):
        """It carries and slows what is in it."""
        for p, lift in self._bodies:
            self._carry(p, lift, 1.0)
        for prop in self._items:
            lift = 1.0 / prop.spec.density
            if prop.asleep:
                if lift <= 1.0 or prop.y < self.top + prop.R * 0.5:
                    continue
                prop.wake()
            for p in prop.points:
                self._carry(p, lift, PROP_DRAG)

    def _carry(self, p, lift, drag):
        if not self.left <= p.x <= self.right:
            return
        sunk = min(1.0, max(0.0, (p.y - self.level(p.x)) / SIZE + 0.5))
        if not sunk or p.pinned:
            return
        vx, vy = (p.x - p.px) / STEP, (p.y - p.py) / STEP
        slows = min(0.5 / STEP, sunk * drag * (DRAG + DRAG_FAST * math.hypot(vx, vy)))
        p.ax -= vx * slows
        p.ay -= vy * slows + self._g * lift * sunk

    def after_frame(self, dt):
        """Once per frame, after the physics steps: splashes, waves and what is in it."""
        arena, now = self.arena, self.arena.now
        seen = {}
        for actor in arena.actors:
            for bone in actor.body.bones:
                x, y = (bone.a.x + bone.b.x) / 2.0, (bone.a.y + bone.b.y) / 2.0
                vy = (bone.a.velocity()[1] + bone.b.velocity()[1]) / 2.0
                seen[bone] = self._met(bone, x, y, vy, bone.width)
        for prop in self._items:
            seen[prop] = self._met(prop, prop.x, prop.y, prop.velocity()[1], prop.R)
        self._wet = seen
        self._roll(dt)
        for cloud in self.clouds:
            cloud.size += CLOUD_GROWS * dt * (0.6 + 0.4 * cloud.much)
            slow = math.exp(-1.2 * dt)
            cloud.vx, cloud.vy = cloud.vx * slow, cloud.vy * slow
            cloud.x = min(max(cloud.x + cloud.vx * dt, self.left), self.right)
            cloud.y = min(max(cloud.y + cloud.vy * dt, self.top), self.floor)
        while self.clouds and now - self.clouds[0].born > CLOUD_LIFE:
            self.clouds.popleft()

    def _met(self, thing, x, y, vy, size):
        """Whether it is under water now; it splashes if it was not before."""
        wet = self.covers(x, y)
        if wet != self._wet.get(thing, wet):
            self.push(x, -vy * 0.02 * min(3.0, size / 20.0))
            if abs(vy) >= SPLASH:
                self.arena.effects.splash(x, self.level(x), size, vy)
                if self.arena.now - self._splashed >= SPLASH_GAP:
                    self._splashed = self.arena.now
                    self.arena.emit("splash", x, self.top, abs(vy) * min(1.5, size / 40.0))
        return wet

    # --- its surface -----------------------------------------------------------------------------------
    def push(self, x, much):
        """The surface at x gets so many px higher in a moment."""
        i = int((x - self.left) / COLUMN)
        for k, share in ((i - 1, 0.5), (i, 1.0), (i + 1, 0.5)):
            if 0 <= k < len(self.waves):
                self._speeds[k] += much * share * 8.0
        self.still = False

    def _roll(self, dt):
        if self.still:
            return
        h, v, n = self.waves, self._speeds, len(self.waves)
        dt = min(dt, 0.05)
        for _ in range(2):
            s = dt / 2.0
            for i in range(n):
                beside = h[i - 1 if i else 0] + h[i + 1 if i < n - 1 else i] - 2.0 * h[i]
                v[i] += (WAVE_PULL * beside - WAVE_BACK * h[i]) * s
                v[i] *= 1.0 - WAVE_DAMP * s
            for i in range(n):
                h[i] = min(WAVE_MOST, max(-WAVE_MOST, h[i] + v[i] * s))
        mean = sum(h) / n                   # none of it is lost
        self.waves[:] = [k - mean for k in h]
        if max(map(abs, h)) < WAVE_REST and max(map(abs, v)) < WAVE_REST:
            self.waves, self._speeds, self.still = [0.0] * n, [0.0] * n, True

    def bleed(self, x, y, vx, vy, much):
        """So much blood (0..1) gets into the water at (x, y)."""
        for cloud in reversed(self.clouds):
            if abs(cloud.x - x) < CLOUD_NEAR and abs(cloud.y - y) < CLOUD_NEAR and cloud.much < 1.0:
                cloud.much = min(1.0, cloud.much + much)
                return
        self.clouds.append(Cloud(x, y, vx * 0.1, vy * 0.1, 9.0, much, self.arena.now))

    # --- the pane of glass: a solver of papa.physics.World ------------------------------------------------
    def prepare(self, world):
        pass

    def solve(self, world):
        pass

    def finish(self, world):
        """Nothing goes through the glass; over its rim it goes, and hangs there."""
        for p in self._rising:              # the floor holds what it touches (physics.CONTACT_SLOP), but not what floats
            if p.y + p.ry >= self.floor - 1e-6 and p.vy_in <= IMPACT * STEP and not p.pinned:
                p.y -= CLEARS
                p.py -= CLEARS
        x0, x1 = self.left - GLASS, self.left
        middle = (x0 + x1) / 2.0
        for actor in self.arena.actors:
            for p in actor.body.P.values():
                if not p.pinned:
                    self._keep_out(world, p, x0, x1, middle)
            for bone in actor.body.bones:
                self._hang(bone, x0, x1, middle)
        for prop in self.arena.props.items:
            if not prop.asleep and prop.x - prop.R < x1 and prop.x + prop.R > x0 and prop.y + prop.R > self.rim:
                self._keep_prop_out(prop, x0, x1, middle)

    def _keep_out(self, world, p, x0, x1, middle):
        if p.y + p.ry <= self.rim:
            return
        side = -1.0 if p.px < middle else 1.0
        if p.py + p.ry <= self.rim + 1.0 and x0 < p.x < x1:         # it came down on the rim
            p.y = self.rim - p.ry
            p.py = max(p.py, p.y)
            return
        wall = x0 - p.rx if side < 0.0 else x1 + p.rx
        if (p.x - wall) * side >= 0.0:
            return
        speed = (wall - p.x) * side / STEP
        vx = p.x - p.px
        if vx * side < 0.0:
            if abs(vx) / STEP >= IMPACT:
                world.impacts.append(Impact(p, abs(vx) / STEP, side, 0.0, "wall"))
            vx = -vx * BOUNCES
        else:
            vx = min(abs(vx), speed) * side
        p.x = wall
        p.px = p.x - vx

    def _hang(self, bone, x0, x1, middle):
        """A part that lies across the rim is held up by it."""
        a, b = bone.a, bone.b
        if (a.x < middle) == (b.x < middle) or max(a.y, b.y) <= self.rim - bone.width:
            return
        t = (middle - a.x) / (b.x - a.x)
        under = a.y + (b.y - a.y) * t + bone.width * 0.4 - self.rim
        if under <= 0.0:
            return
        wa, wb = 0.0 if a.pinned else a.inv_mass, 0.0 if b.pinned else b.inv_mass
        share = wa * (1.0 - t) ** 2 + wb * t * t
        if not share:
            return
        for p, k in ((a, wa * (1.0 - t)), (b, wb * t)):
            up = under * k / share
            vx, vy = p.x - p.px, p.y - p.py
            p.y -= up
            p.py = p.y - min(vy, 0.0)
            p.px = p.x - vx * SCRAPES

    def _keep_prop_out(self, prop, x0, x1, middle):
        if prop.parts:
            spots = [prop.to_room(lx, ly) for lx, ly in prop.local]
        else:
            r = prop.radius
            spots = [(prop.x + r * math.cos(k * math.pi / 4.0), prop.y + r * math.sin(k * math.pi / 4.0)) for k in range(8)]
        low = [(x, y) for x, y in spots if y > self.rim]
        left, right = [s for s in spots if s[0] < middle], [s for s in spots if s[0] >= middle]
        if not low:
            return
        dx = dy = 0.0
        if left and right:
            # how deep it reaches at the glass: along the lower one of the lines from one side of it to the other
            under = max(a[1] + (b[1] - a[1]) * (middle - a[0]) / ((b[0] - a[0]) or 1.0) for a in left for b in right) - self.rim
            if under <= 0.0:
                return
            into = max(x for x, _y in low) - x0 if prop.px < middle else x1 - min(x for x, _y in low)
            if under < into and prop.py < self.rim:
                dy = -under
            else:
                dx = -into if prop.px < middle else into
        elif prop.px < middle:
            dx = min(0.0, x0 - max(x for x, _y in low))
        else:
            dx = max(0.0, x1 - min(x for x, _y in low))
        if not dx and not dy:
            return
        vx, vy = prop.x - prop.px, prop.y - prop.py
        if dx:
            vx = -vx * BOUNCES if vx * dx < 0.0 else vx
        if dy:
            vx, vy = vx * SCRAPES, min(vy, 0.0)
        prop.x, prop.y = prop.x + dx, prop.y + dy
        prop.px, prop.py = prop.x - vx, prop.y - vy
        prop.write()
