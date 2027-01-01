"""Verlet physics core: points, sticks, joints and a walled room.

Units are pixels and seconds; +y points down (screen space). The world knows nothing about
bodies or props: it steps whatever points, sticks and joints it holds.

Three rules keep it stable (each has a regression test in tests/test_physics.py):
1. Joint corrections move all three points along the angle's gradients, weighted by inverse
   mass, so the centre of mass never moves (no momentum from nothing).
2. A joint past its range goes back to the NEAREST edge, by at most LIMIT_MAX_STEP per pass
   (LIMIT_MAX_STEP_BIG when it is more than LIMIT_BIG past it).
3. Wall/floor response uses the velocity a point arrived with, never how deep the solver
   pushed it in; slow contacts stop instead of bouncing.

Two dry frictions let a limp body come to a real rest (no sleep state needed; tests:
the multi-seed settle check in tests/helpers.py and the friction tests):
4. The floor's friction is Coulomb's: it takes from a contact's sideways move this step at most GRIP x how
   hard the contact is pressed down (Point.load: how far the solver had to lift it out, over all passes).
   Within that it stays exactly where it was; beyond it, it slides, and what it carries slides with it: a heavy
   hip holds, a limp foot that carries nothing does not. It is solved in every pass, with the bones. A
   point that muscles drive may go the way they send it, slowed by World.friction (their push on the ground is
   papa.motion's), and grips against all else that would move it. But friction only slows: what the bones hold back
   of that way the floor does not push on. What the solvers do after the passes (the push of a thing he lies on) counts as
   well: the floor looks at the whole step again then. Else it held him against one half of a jolt and let the other
   half by, and he crept along.
5. Every joint has a little dry friction (JOINT_FRICTION): small swings stop for good, big
   ones barely notice. A limp body's joints have more (Joint.drag), up to end_drag times that as
   they turn toward the end of their range, and some that grows with their speed (damping, 1/s):
   friction only slows, so nothing springs back.

   A tense joint also has a brake: a torque up to so much against any turning, solved in every pass with
   the bones, so it can carry what stands on it. It only ever slows, so it holds nothing up for good and lifts nothing.

6. A thick stick (half_width > 0: a bone's drawn width) keeps that width out of the walls:
   each step, each of its end points reaches half_width x the stick's slant toward a wall
   (lying flat, its full half-width toward the floor; standing, nothing extra). A point
   reaches at least its radius r. Without it, a shoe much wider than its point sank 10-15 px
   into the floor when he lay on his side.

7. A planted point (a foot he stands on) is pinned by its own static friction: it does not
   move until something gives it a velocity (a blow, a blast) or moves it (a mirrored body),
   which lets it go that step.

8. A firm stick (a limp body's bones) keeps its length however hard he lands: the step takes up to
   FIRM_PASSES more solver passes while one is off by more than STRETCH_MAX. Only a limp body's:
   the passes also stiffen what holds him up, which his own muscles and a rope then fight.

A Drag is the player's grip: a force-limited spring on one spot of a bone, so the body keeps
its weight and swings from the spot it was taken by.
"""
import collections
import math

GRAVITY = 2000.0          # px/s^2: a World's default; World.gravity is the live value
STEP = 1.0 / 120.0        # fixed physics step, s
MAX_STEPS = 8             # per advance(); leftover time is dropped beyond this
ITERATIONS = 10           # constraint solver passes per step ...
FIRM_PASSES = 30          # ... and at most so many more while a firm stick is off its length ...
STRETCH_MAX = 0.04        # ... by more than this share (rule 8)
LIMIT_MAX_STEP = 0.15     # rad: largest joint-limit correction per pass (no violent snapping)
# A joint more than LIMIT_BIG past its range corrects by up to LIMIT_MAX_STEP_BIG per pass:
# with the small cap, the head's soft sticks held a head folded past a shoulder at ~±150°.
LIMIT_BIG = math.radians(45)
LIMIT_MAX_STEP_BIG = 0.5
BOUNCE_MIN = 250.0        # px/s: slower contacts just stop, faster ones bounce
GRIP = 0.6                # floor friction of a contact, over its load (rule 4)
JOINT_FRICTION = 2.0      # rad/s^2: dry friction slowing every joint's turning (rule 5)
END_ZONE = math.radians(20)     # the last stretch of a joint's range, where end_drag comes in
CONTACT_SLOP = 1.0        # px: a point this close to a wall counts as touching it (friction applies)


Impact = collections.namedtuple("Impact", "point speed nx ny surface")
Impact.__doc__ = """One arrival that was fast enough to bounce. speed: px/s into the surface; (nx, ny): the
surface's normal, away from it; surface: "floor", "wall", "ceiling" or the prop that was hit."""


class Point(object):
    __slots__ = ("name", "x", "y", "px", "py", "ax", "ay", "vx_in", "vy_in",
                 "inv_mass", "r", "rx", "ry", "pinned", "planted", "driven", "muscled",
                 "load", "grip", "_at")

    def __init__(self, name, x, y, mass=1.0, r=8.0):
        self.name = name
        self.x = self.px = float(x)
        self.y = self.py = float(y)
        self.ax = self.ay = 0.0          # extra acceleration for this step (muscles, etc.)
        self.vx_in = self.vy_in = 0.0    # displacement per step on arrival (for wall response)
        self.inv_mass = 0.0 if mass <= 0 else 1.0 / mass
        self.r = float(r)
        self.rx = self.ry = self.r   # reach toward the side walls / floor and ceiling (rule 6)
        self.pinned = False
        self.planted = False  # pinned by standing on it (rule 7)
        self._at = None       # (x, y) where it was planted
        self.driven = False   # pushed by muscles this step: static friction does not hold it
        self.muscled = False  # he moves it himself this step (papa.motion): a wall does not hold on to it
        self.load = self.grip = 0.0     # px the floor has lifted it this step, and held it back sideways (rule 4)

    def plant(self):
        """Stand on it: still, where it is, until unplant() or a blow (rule 7)."""
        self.px, self.py = self.x, self.y
        self._at = (self.x, self.y)
        self.pinned = self.planted = True

    def unplant(self):
        if self.planted:
            self.pinned = self.planted = False

    def velocity(self):
        return (self.x - self.px) / STEP, (self.y - self.py) / STEP

    def set_velocity(self, vx, vy):
        self.px = self.x - vx * STEP
        self.py = self.y - vy * STEP

    def add_velocity(self, vx, vy):
        self.px -= vx * STEP
        self.py -= vy * STEP


class Stick(object):
    """Distance constraint. stiffness 1 = rigid, lower = soft. half_width > 0 makes it a
    thick stick that keeps its width out of the walls (rule 6). firm: see rule 8. pull: what it held together since
    somebody last set it to 0, mass x px (force x STEP^2, summed over the steps); below 0 where it was pressed."""
    __slots__ = ("a", "b", "length", "stiffness", "half_width", "firm", "pull")

    def __init__(self, a, b, stiffness=1.0, length=None, half_width=0.0):
        self.a, self.b = a, b
        self.length = length if length is not None else math.hypot(b.x - a.x, b.y - a.y)
        self.stiffness = stiffness
        self.half_width = half_width
        self.firm = False
        self.pull = 0.0

    def tug(self, t, dx, dy):
        """(dx, dy), mass x px, acts on it at fraction t: that goes to its two ends, so what it holds between the spot and the
        end that it is pulled away from is more than the solver sees."""
        ux, uy = self.b.x - self.a.x, self.b.y - self.a.y
        along = (dx * ux + dy * uy) / (math.hypot(ux, uy) or 1.0)
        self.pull += (1.0 - t) * along if along > 0.0 else -t * along


class Joint(object):
    """Angle of bone b->c relative to bone a->b, kept in [lo, hi]; muscles drive it to rest.
    range: the (lo, hi) of a whole joint, as built (Body narrows and widens the live one)."""
    __slots__ = ("a", "b", "c", "lo", "hi", "rest", "range", "slack", "drag", "end_drag", "damping",
                 "brake", "_was", "_braked")

    def __init__(self, a, b, c, lo_deg, hi_deg):
        self.a, self.b, self.c = a, b, c
        self.lo, self.hi = math.radians(lo_deg), math.radians(hi_deg)
        self.rest = rel_angle(a, b, c)
        self.range = (self.lo, self.hi)
        self.slack = 0.0                # rad a broken or wrenched joint turns past any range
        self.drag, self.end_drag, self.damping = JOINT_FRICTION, 1.0, 0.0       # rule 5
        self.brake = 0.0                # mass x px^2/s^2: the most torque it turns against
        self._was = self._braked = 0.0  # its angle as the step began, and the torque x STEP^2 it took so far

    def loosen(self, by):
        self.slack += by
        self.lo, self.hi = max(-math.pi, self.lo - by), min(math.pi, self.hi + by)

    def mirror(self):
        """The body turned round: it bends the other way."""
        self.lo, self.hi, self.rest = -self.hi, -self.lo, -self.rest
        self.range = (-self.range[1], -self.range[0])

    def set_range(self, lo, hi):
        """Keep it in [lo, hi] and its slack from now on. A joint outside that is not snapped
        back: the range closes behind it as it returns, to the nearer end of it: an arm flung round past his back
        comes over his head. So a range may reach past half a turn."""
        lo, hi = max(-math.pi, lo - self.slack), min(math.pi, hi + self.slack)
        if lo > self.lo or hi < self.hi:
            rel = rel_angle(self.a, self.b, self.c)
            if not self.lo <= self.near(rel) <= self.hi:        # forced out of the old one as well
                lo, hi = min(lo, max(self.lo, rel)), max(hi, min(self.hi, rel))
            elif not lo <= rel <= hi:
                under, over = (lo - rel) % (2.0 * math.pi), (rel - hi) % (2.0 * math.pi)
                lo, hi = (lo - under, hi) if under < over else (lo, hi + over)
        self.lo, self.hi = lo, hi

    def near(self, rel):
        """The angle rel, counted so that it lies in the range if it can."""
        if self.lo >= -math.pi and self.hi <= math.pi:
            return rel
        middle = (self.lo + self.hi) / 2.0
        return middle + wrap(rel - middle)


def wrap(a):
    while a > math.pi:
        a -= 2 * math.pi
    while a < -math.pi:
        a += 2 * math.pi
    return a


def rel_angle(a, b, c):
    return wrap(math.atan2(c.y - b.y, c.x - b.x) - math.atan2(b.y - a.y, b.x - a.x))


def prev_rel_angle(a, b, c):
    """rel_angle at the points' previous positions."""
    return wrap(math.atan2(c.py - b.py, c.px - b.px) - math.atan2(b.py - a.py, b.px - a.px))


def angle_correct(a, b, c, dphi, carry_prev, spent=0.0, most=None):
    """Change the joint angle at b by about dphi (position-based dynamics). The gradients
    sum to zero, so the centre of mass stays put. carry_prev moves the previous positions
    too, so the change adds no velocity. most: the largest torque x STEP^2 for it, of which `spent` has gone.
    Returns what has gone now."""
    ux, uy = b.x - a.x, b.y - a.y
    vx, vy = c.x - b.x, c.y - b.y
    lu = ux * ux + uy * uy
    lv = vx * vx + vy * vy
    if lu < 1e-9 or lv < 1e-9:
        return spent
    gax, gay = -uy / lu, ux / lu
    gcx, gcy = -vy / lv, vx / lv
    gbx, gby = -gax - gcx, -gay - gcy
    wa = 0.0 if a.pinned else a.inv_mass
    wb = 0.0 if b.pinned else b.inv_mass
    wc = 0.0 if c.pinned else c.inv_mass
    denom = (wa * (gax * gax + gay * gay) + wb * (gbx * gbx + gby * gby)
             + wc * (gcx * gcx + gcy * gcy))
    if denom < 1e-12:
        return spent
    lam = dphi / denom
    if most is not None:
        lam = max(-most, min(most, spent + lam)) - spent
    for p, w, gx, gy in ((a, wa, gax, gay), (b, wb, gbx, gby), (c, wc, gcx, gcy)):
        if w:
            dx, dy = lam * w * gx, lam * w * gy
            p.x += dx
            p.y += dy
            if carry_prev:
                p.px += dx
                p.py += dy
    return spent + lam


def rotate_about(p, cx, cy, ang, carry_prev=False):
    s, co = math.sin(ang), math.cos(ang)
    dx, dy = p.x - cx, p.y - cy
    p.x = cx + dx * co - dy * s
    p.y = cy + dx * s + dy * co
    if carry_prev:
        dx, dy = p.px - cx, p.py - cy
        p.px = cx + dx * co - dy * s
        p.py = cy + dx * s + dy * co


def seg_dist(px, py, ax, ay, bx, by):
    """Distance from (px, py) to segment ab, and t (0..1) of the nearest point on it."""
    dx, dy = bx - ax, by - ay
    ll = dx * dx + dy * dy
    t = 0.0 if ll == 0 else max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / ll))
    return math.hypot(px - (ax + dx * t), py - (ay + dy * t)), t


def seg_seg(ax, ay, bx, by, cx, cy, dx, dy):
    """Distance between segments ab and cd, and t (0..1) along ab of the closest point."""
    rx, ry, sx, sy = bx - ax, by - ay, dx - cx, dy - cy
    den = rx * sy - ry * sx
    if abs(den) > 1e-12:
        t = ((cx - ax) * sy - (cy - ay) * sx) / den
        u = ((cx - ax) * ry - (cy - ay) * rx) / den
        if 0.0 <= t <= 1.0 and 0.0 <= u <= 1.0:
            return 0.0, t
    best = min(seg_dist(cx, cy, ax, ay, bx, by), seg_dist(dx, dy, ax, ay, bx, by))
    d0 = seg_dist(ax, ay, cx, cy, dx, dy)[0]
    d1 = seg_dist(bx, by, cx, cy, dx, dy)[0]
    return min(best, (d0, 0.0), (d1, 1.0))


class World(object):
    def __init__(self, width, height, floor_pad=40):
        self.bounds = (0.0, 0.0, float(width), float(height - floor_pad))
        self.points = []
        self.sticks = []
        self.joints = []
        self.damping = 0.995
        self.friction = 0.82      # tangential speed a contact driven by muscles keeps, per step
        self.restitution = 0.35
        self.gravity = GRAVITY
        self.impacts = []         # Impact records of the last advance(), oldest first
        # Extra constraints (props, ropes): objects with prepare(world) before the solver
        # passes, solve(world) in every pass and finish(world) after the walls.
        self.solvers = []
        self._acc = 0.0

    @property
    def bottom(self):
        return self.bounds[3]

    def add_point(self, *a, **k):
        p = Point(*a, **k)
        self.points.append(p)
        return p

    def remove_point(self, p):
        """Take p out of the world, with every stick and joint that uses it."""
        if p in self.points:
            self.points.remove(p)
        self.sticks = [s for s in self.sticks if s.a is not p and s.b is not p]
        self.joints = [j for j in self.joints if j.a is not p and j.b is not p and j.c is not p]

    def add_stick(self, *a, **k):
        s = Stick(*a, **k)
        self.sticks.append(s)
        return s

    def remove_stick(self, s):
        if s in self.sticks:
            self.sticks.remove(s)

    def add_joint(self, *a, **k):
        j = Joint(*a, **k)
        self.joints.append(j)
        return j

    def remove_joint(self, j):
        if j in self.joints:
            self.joints.remove(j)

    def nearest_point(self, x, y):
        best, bd = None, float("inf")
        for p in self.points:
            d = math.hypot(p.x - x, p.y - y)
            if d < bd:
                best, bd = p, d
        return best, bd

    def advance(self, dt, before_step=None):
        """Run as many fixed steps as dt covers (at most MAX_STEPS). Returns steps run.
        before_step(), if given, runs before each step (muscles, grabbing)."""
        self._acc += max(0.0, dt)
        self.impacts = []
        n = 0
        while self._acc >= STEP - 1e-9 and n < MAX_STEPS:  # tolerance for float sums
            if before_step is not None:
                before_step()
            self.step()
            self._acc -= STEP
            n += 1
        if n == MAX_STEPS:
            self._acc = 0.0
        return n

    def step(self):
        d = self.damping
        dt2 = STEP * STEP
        g = self.gravity
        for p in self.points:
            if p.planted and ((p.px, p.py) != p._at or (p.x, p.y) != p._at):
                p.unplant()
            if p.pinned or p.inv_mass == 0.0:
                p.ax = p.ay = 0.0
                continue
            vx = (p.x - p.px) * d
            vy = (p.y - p.py) * d
            p.px, p.py = p.x, p.y
            p.x += vx + p.ax * dt2
            p.y += vy + (g + p.ay) * dt2
            p.vx_in, p.vy_in = p.x - p.px, p.y - p.py
            p.driven = p.ax != 0.0 or p.ay != 0.0
            p.ax = p.ay = 0.0
            p.load = p.grip = 0.0

        for j in self.joints:
            self._joint_friction(j, dt2)
        braked = [j for j in self.joints if j.brake > 0.0]
        for j in braked:
            j._was, j._braked = prev_rel_angle(j.a, j.b, j.c), 0.0
        self._reach()
        for s in self.solvers:
            s.prepare(self)

        for i in range(ITERATIONS + FIRM_PASSES):
            if i >= ITERATIONS and not self._stretched():
                break       # only a hard landing takes more: bones keep their length
            for s in self.sticks:
                self._solve_stick(s)
            for j in braked:
                turned = wrap(rel_angle(j.a, j.b, j.c) - j._was)
                j._braked = angle_correct(j.a, j.b, j.c, -turned, False, j._braked, j.brake * dt2)
            for j in self.joints:
                self._solve_limit(j)
            for s in self.solvers:
                s.solve(self)
            self._bounds(final=False)
        self._bounds(final=True)
        if self.solvers:
            down = [(p, p.x) for p in self.points if p.load and not p.pinned]
            for s in self.solvers:
                s.finish(self)
            for p, x in down:
                if p.x != x and not p.pinned:
                    self._grip(p)

    @staticmethod
    def _grip(p):
        """The floor holds p back sideways, as hard as this step's load lets it (rule 4)."""
        most = GRIP * p.load
        slides = p.grip + p.x - p.px        # px this step, if the floor did nothing
        sent = min(max(p.vx_in, min(0.0, slides)), max(0.0, slides)) if p.driven else 0.0
        grip = max(-most, min(most, slides - sent))
        p.x -= grip - p.grip
        p.grip = grip

    def _stretched(self):
        """Whether a firm stick is further off its length than STRETCH_MAX."""
        near, far = (1.0 - STRETCH_MAX) ** 2, (1.0 + STRETCH_MAX) ** 2
        for s in self.sticks:
            if s.firm:
                a, b, square = s.a, s.b, s.length * s.length
                if not near * square <= (b.x - a.x) ** 2 + (b.y - a.y) ** 2 <= far * square:
                    return True
        return False

    @staticmethod
    def _solve_stick(s):
        a, b = s.a, s.b
        wa = 0.0 if a.pinned else a.inv_mass
        wb = 0.0 if b.pinned else b.inv_mass
        tot = wa + wb
        if tot == 0.0:
            return
        dx, dy = b.x - a.x, b.y - a.y
        dist = math.hypot(dx, dy) or 1e-6
        diff = (dist - s.length) / dist * s.stiffness
        s.pull += diff * dist / tot
        ox, oy = dx * diff, dy * diff
        a.x += ox * wa / tot
        a.y += oy * wa / tot
        b.x -= ox * wb / tot
        b.y -= oy * wb / tot

    @staticmethod
    def _joint_friction(j, dt2):
        """Slow the joint's turning this step by its friction, never past stopping.
        Moves this step's positions only, along the angle's gradients (momentum kept)."""
        rel = rel_angle(j.a, j.b, j.c)
        turn = wrap(rel - prev_rel_angle(j.a, j.b, j.c))
        if turn:
            turn_max = j.drag * dt2 + j.damping * STEP * abs(turn)
            if j.end_drag > 1.0:
                at = j.near(rel)
                room = j.hi - at if turn > 0.0 else at - j.lo
                turn_max *= 1.0 + (j.end_drag - 1.0) * min(1.0, max(0.0, 1.0 - room / END_ZONE))
            angle_correct(j.a, j.b, j.c, -max(-turn_max, min(turn_max, turn)), carry_prev=False)

    @staticmethod
    def _solve_limit(j):
        rel = j.near(rel_angle(j.a, j.b, j.c))
        if j.lo <= rel <= j.hi:
            return
        d_lo, d_hi = wrap(j.lo - rel), wrap(j.hi - rel)
        diff = d_lo if abs(d_lo) < abs(d_hi) else d_hi
        cap = LIMIT_MAX_STEP if abs(diff) < LIMIT_BIG else LIMIT_MAX_STEP_BIG
        diff = max(-cap, min(cap, diff * 0.5))
        angle_correct(j.a, j.b, j.c, diff, carry_prev=False)

    def _reach(self):
        """Rule 6: each point's reach toward the walls (rx) and the floor/ceiling (ry)."""
        for p in self.points:
            p.rx = p.ry = p.r
        for s in self.sticks:
            hw = s.half_width
            if not hw:
                continue
            a, b = s.a, s.b
            dx, dy = b.x - a.x, b.y - a.y
            n = math.hypot(dx, dy)
            if n < 1e-9:
                continue
            ex, ey = hw * abs(dy) / n, hw * abs(dx) / n
            for p in (a, b):
                if ex > p.rx:
                    p.rx = ex
                if ey > p.ry:
                    p.ry = ey

    def _bounds(self, final):
        L, T, R, B = self.bounds
        eps = CONTACT_SLOP if final else 0.0
        bounce_min = BOUNCE_MIN * STEP
        rest = self.restitution
        for p in self.points:
            if p.pinned:
                continue
            slop = 0.0 if p.muscled else eps
            if final:
                p.muscled = False
            r = p.ry
            if p.y >= B - r - eps:
                if p.y > B - r:
                    p.load += p.y - B + r
                p.y = B - r
                self._grip(p)
                if final:
                    if p.driven:
                        p.px += (p.x - p.px) * (1.0 - self.friction)
                    vin = p.vy_in
                    if vin > bounce_min:
                        p.py = p.y + vin * rest
                        self.impacts.append(Impact(p, vin / STEP, 0.0, -1.0, "floor"))
                    else:
                        p.py = p.y
            elif p.y <= T + r + slop:
                p.y = T + r
                if final:
                    vin = p.vy_in
                    p.py = p.y + (vin * rest if vin < -bounce_min else 0.0)
                    if vin < -bounce_min:
                        self.impacts.append(Impact(p, -vin / STEP, 0.0, 1.0, "ceiling"))
            r = p.rx
            if p.x >= R - r - slop:
                p.x = R - r
                if final:
                    vin = p.vx_in
                    p.px = p.x + (vin * rest if vin > bounce_min else 0.0)
                    if vin > bounce_min:
                        self.impacts.append(Impact(p, vin / STEP, -1.0, 0.0, "wall"))
            elif p.x <= L + r + slop:
                p.x = L + r
                if final:
                    vin = p.vx_in
                    p.px = p.x + (vin * rest if vin < -bounce_min else 0.0)
                    if vin < -bounce_min:
                        self.impacts.append(Impact(p, -vin / STEP, 1.0, 0.0, "wall"))


class Drag(object):
    """The player's grip on the spot t (0..1) along the stick a -> b, pulling it toward
    (x, y). A solver for World.solvers: a compliant constraint with a largest force, so a
    body hangs below the cursor by its weight, lags and swings, and keeps that momentum when
    the drag is taken out of the world (the throw)."""

    STIFFNESS = 500.0       # 1/s^2 per unit of carried mass: he hangs GRAVITY / this below
    MAX_PULL = 16.0         # x the carried weight
    DAMPING = 0.04          # fraction of the spot's speed against the cursor's lost per step

    def __init__(self, a, b, t, x, y, mass):
        """mass: of everything that hangs on the grip (the whole body)."""
        self.a, self.b, self.t = a, b, min(1.0, max(0.0, t))
        self.x, self.y = float(x), float(y)
        self._tx, self._ty = self.x, self.y
        self.mass = float(mass)
        self._lx = self._ly = 0.0

    def pull(self):
        """(x, y): how hard it pulls in the last step, mass x px (force x STEP^2)."""
        return self._lx, self._ly

    def move(self, x, y):
        self.x, self.y = float(x), float(y)

    def spot(self):
        a, b, t = self.a, self.b, self.t
        return a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t

    def _weights(self):
        a, b, t = self.a, self.b, self.t
        wa = 0.0 if a.pinned else a.inv_mass
        wb = 0.0 if b.pinned else b.inv_mass
        return wa * (1.0 - t), wb * t, wa * (1.0 - t) ** 2 + wb * t * t

    def prepare(self, world):
        a, b, t = self.a, self.b, self.t
        L, T, R, B = world.bounds
        tx, ty = min(max(self.x, L), R), min(max(self.y, T), B)
        cx, cy = tx - self._tx, ty - self._ty        # the cursor's move this step
        self._tx, self._ty = tx, ty
        self._lx = self._ly = 0.0
        a.driven = b.driven = True
        ka, kb, w = self._weights()
        if not w:
            return
        rx = ((1.0 - t) * (a.x - a.px) + t * (b.x - b.px) - cx) * self.DAMPING / w
        ry = ((1.0 - t) * (a.y - a.py) + t * (b.y - b.py) - cy) * self.DAMPING / w
        a.x, a.y = a.x - ka * rx, a.y - ka * ry
        b.x, b.y = b.x - kb * rx, b.y - kb * ry

    def solve(self, world):
        ka, kb, w = self._weights()
        if not w:
            return
        sx, sy = self.spot()
        soft = 1.0 / (self.STIFFNESS * self.mass * STEP * STEP)
        dx = (self._tx - sx - soft * self._lx) / (w + soft)
        dy = (self._ty - sy - soft * self._ly) / (w + soft)
        lx, ly = self._lx + dx, self._ly + dy
        # the hand's strength does not change with the room's gravity, nor vanish without it
        most = self.MAX_PULL * self.mass * max(GRAVITY, abs(world.gravity)) * STEP * STEP
        n = math.hypot(lx, ly)
        if n > most:
            lx, ly = lx * most / n, ly * most / n
        dx, dy = lx - self._lx, ly - self._ly
        self._lx, self._ly = lx, ly
        self.a.x += ka * dx
        self.a.y += ka * dy
        self.b.x += kb * dx
        self.b.y += kb * dy

    def finish(self, world):
        pass
