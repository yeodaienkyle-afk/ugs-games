"""Rigid props, their collisions, and the ropes and pins that tie things up.

Pure simulation (no Ren'Py). A Rigid is a set of Verlet points in the shared World that always
keeps its shape: World.step moves the points (gravity, blasts, fans), the solver here reads
the pose back from them, solves it as one rigid body and writes the points again. While the
World runs its passes the points are pinned, so the room walls are handled here, with the
prop's own friction and bounce.

Solver is a World solver (see World.solvers):
- prepare: fits every awake prop's pose to its points.
- solve (each World pass): ropes and pins (Link), blades stuck in him (papa.blades.Stuck) and the
  player's hand (Grip), position based,
  so a body hanging from a rope converges with its own sticks.
- finish: contacts (prop-room, prop-prop, prop-bone, body-body) as
  sequential impulses with warm starting. A contact is found before the objects touch
  ("speculative": they may close the gap this step, not cross it), so nothing tunnels. Last, who lies limp and still
  among them is kept where he lies (papa.repose).

Velocities inside finish are px per step. Quiet islands of props fall asleep (their points
stay pinned and cost nothing) until something fast touches them, one of them is removed or
gravity changes.
"""
import math

from papa.body import Bone
from papa.damage import NEWTON
from papa.physics import CONTACT_SLOP, GRAVITY, STEP, seg_dist, wrap
from papa.repose import Repose

ITERATIONS = 8              # impulse passes per step
SLOP = 0.5                  # px of overlap left alone (stops contacts flickering)
CORRECT = 0.25              # fraction of a deeper overlap pushed out per step
CORRECT_MAX = 3.0           # px per step, so things spawned inside each other ease apart
BOUNCE_MIN = 250.0 * STEP   # slower arrivals do not bounce
SPIN_DRAG = 0.998           # spin kept per step (air, rolling)
SLEEP_SPEED = 8.0 * STEP    # slower than this ...
SLEEP_TIME = 0.5            # ... for this long: the island sleeps
WAKE_SPEED = 30.0 * STEP    # a prop this fast wakes what it touches
BODY_WAKE_SPEED = 100.0 * STEP
IMPACT_MIN = 250.0 * STEP   # a prop and he closing this fast is a blow
# A contact gives a body point at least this mass: a light hand under a heavy crate would
# need far more passes than we run, and the crate would sink through it.
# What such a point is given beyond its own mass goes to all of his body (_pay_back), or he and the crate would push
# themselves along.
MIN_POINT_MASS = 1.2
BODY_FRICTION = 0.5
BEARS = 0.3                 # x its weight: a point that something pushes up this hard is held up by it
BESIDE = 8.0                # px between two bodies from which they are looked at
FLAT = 0.94                 # cosine: spots of a thing that push him the same way
SMALL = ("hand", "foot")    # a blade cuts these after what else it reaches in the same step
# Parts of one body that another body's points collide with (rough, but cheap)
BULK = ("head", "torso_upper", "torso_lower", "thigh_L", "thigh_R", "upper_arm_L", "upper_arm_R")


def _mass_properties(parts, weights):
    """(area, centre x, centre y, second moment about the centre) of convex polygons, each
    part's area counted `weights` times."""
    area = sx = sy = moment = 0.0
    for part, weight in zip(parts, weights):
        x0, y0 = part[-1]
        for x1, y1 in part:
            cross = (x0 * y1 - x1 * y0) * weight
            area += cross * 0.5
            sx += (x0 + x1) * cross / 6.0
            sy += (y0 + y1) * cross / 6.0
            moment += cross * (x0 * x0 + x0 * x1 + x1 * x1 + y0 * y0 + y0 * y1 + y1 * y1) / 12.0
            x0, y0 = x1, y1
    cx, cy = sx / area, sy / area
    return area, cx, cy, moment - area * (cx * cx + cy * cy)


class Rigid(object):
    """A circle (radius), or one or more convex polygons (parts, each a list of corners
    clockwise on screen) welded together, made of World points. (x, y) is its centre of
    mass; origin is where that lies in the coordinates parts were given in. weights: the
    density of each part against the others."""

    particle = False

    def __init__(self, world, name, x, y, mass, friction, bounce, parts=None, radius=0.0, weights=None):
        self.world = world
        self.mu, self.e = friction, bounce
        self.im = 1.0 / mass
        self.parts = []             # (first, last + 1) of each polygon's corners in local
        if parts is None:
            self.radius = radius
            self.R = radius
            self.origin = (0.0, 0.0)
            local = ((-radius * 0.5, 0.0), (radius * 0.5, 0.0))
            self.ii = 1.0 / (mass * radius * radius * 0.5)
        else:
            area, cx, cy, moment = _mass_properties(parts, weights or (1.0,) * len(parts))
            self.radius = 0.0
            self.origin = (cx, cy)
            local = []
            for part in parts:
                self.parts.append((len(local), len(local) + len(part)))
                local.extend((px - cx, py - cy) for px, py in part)
            local = tuple(local)
            self.R = max(math.hypot(*c) for c in local)
            self.ii = area / (mass * moment)
        self.mass = mass
        self._set_local(local)
        self.flip = False           # mirrored (see mirror)
        self.x, self.y, self.a = float(x), float(y), 0.0
        self.px, self.py, self.pa = self.x, self.y, 0.0
        self.vx = self.vy = self.w = 0.0
        self.asleep = False
        self.quiet = 0.0
        self.island = None          # the props that fell asleep with this one
        self._geom_at = None
        self._geom = self._extent = None
        share = mass / float(len(local))
        self.points = [world.add_point(name, x + lx, y + ly, share, 2.0) for lx, ly in local]

    def _set_local(self, local):
        self.local = local
        self._mid = (sum(c[0] for c in local) / len(local), sum(c[1] for c in local) / len(local))
        self._rounds = []           # a circle round each part: (x, y, radius)
        for first, end in self.parts or ():
            xs, ys = zip(*local[first:end])
            x, y = (min(xs) + max(xs)) / 2.0, (min(ys) + max(ys)) / 2.0
            self._rounds.append((x, y, max(math.hypot(u - x, v - y) for u, v in zip(xs, ys))))

    def mirror(self, lx, ly):
        """Turn it over about its own long (x) axis, the spot (lx, ly) staying where it is.
        That spot is then (lx, -ly)."""
        self.fit()
        self.flip = not self.flip
        local = list(self.local)
        for first, end in self.parts:       # reversed: the corners must stay clockwise
            local[first:end] = [(x, -y) for x, y in reversed(local[first:end])]
        self._set_local(tuple(local))
        for x, y, a in (("x", "y", self.a), ("px", "py", self.pa)):
            c, s = math.cos(a), math.sin(a)
            setattr(self, x, getattr(self, x) - 2.0 * ly * s)
            setattr(self, y, getattr(self, y) + 2.0 * ly * c)
        self._geom_at = None
        self.write()

    # --- pose <-> points ------------------------------------------------------------------
    def fit(self):
        """Read the pose (now and a step ago) back from the points."""
        pts, local = self.points, self.local
        n = float(len(pts))
        x = y = px = py = 0.0
        for p in pts:
            x += p.x
            y += p.y
            px += p.px
            py += p.py
        x, y, px, py = x / n, y / n, px / n, py / n
        mx, my = self._mid          # the corners' mean is not the centre of mass
        sn = cs = psn = pcs = 0.0
        for p, (lx, ly) in zip(pts, local):
            lx -= mx
            ly -= my
            dx, dy = p.x - x, p.y - y
            sn += lx * dy - ly * dx
            cs += lx * dx + ly * dy
            dx, dy = p.px - px, p.py - py
            psn += lx * dy - ly * dx
            pcs += lx * dx + ly * dy
        a, pa = math.atan2(sn, cs), math.atan2(psn, pcs)
        c, s = math.cos(a), math.sin(a)
        self.x, self.y = x - mx * c + my * s, y - mx * s - my * c
        c, s = math.cos(pa), math.sin(pa)
        self.px, self.py = px - mx * c + my * s, py - mx * s - my * c
        self.pa = pa
        self.a = pa + wrap(a - pa)

    def write(self):
        c, s = math.cos(self.a), math.sin(self.a)
        pc, ps = math.cos(self.pa), math.sin(self.pa)
        for p, (lx, ly) in zip(self.points, self.local):
            p.x, p.y = self.x + lx * c - ly * s, self.y + lx * s + ly * c
            p.px, p.py = self.px + lx * pc - ly * ps, self.py + lx * ps + ly * pc

    def velocity(self):
        """(vx, vy) px/s and spin rad/s."""
        return (self.x - self.px) / STEP, (self.y - self.py) / STEP, (self.a - self.pa) / STEP

    def set_velocity(self, vx, vy, spin=None):
        self.wake()
        self.fit()
        self.px, self.py = self.x - vx * STEP, self.y - vy * STEP
        if spin is not None:
            self.pa = self.a - spin * STEP
        self.write()

    def push(self, x, y, vx, vy):
        """Change the velocity at world point (x, y) toward (vx, vy) px/s more: the centre
        gets (vx, vy), and the arm from the centre turns it."""
        self.wake()
        self.fit()
        ox, oy, spin = self.velocity()
        arm = (x - self.x) * vy - (y - self.y) * vx
        self.px, self.py = self.x - (ox + vx) * STEP, self.y - (oy + vy) * STEP
        self.pa = self.a - (spin + arm * self.ii / self.im * 0.5) * STEP
        self.write()

    # --- shape ----------------------------------------------------------------------------
    def geometry(self):
        """A (corners, normals) per polygon part, in the room at the pose a step ago. Face i
        runs from corner i to i+1; normals[i] = (nx, ny, offset) points out of it."""
        key = (self.px, self.py, self.pa)
        if key != self._geom_at:
            c, s = math.cos(self.pa), math.sin(self.pa)
            px, py = self.px, self.py
            v = [(px + lx * c - ly * s, py + lx * s + ly * c) for lx, ly in self.local]
            geom = []
            for first, end in self.parts:
                part = v[first:end]
                faces = []
                x0, y0 = part[-1]
                for x1, y1 in part:
                    ex, ey = x1 - x0, y1 - y0
                    length = math.hypot(ex, ey)
                    nx, ny = ey / length, -ex / length
                    faces.append((nx, ny, nx * x0 + ny * y0))
                    x0, y0 = x1, y1
                geom.append((part, faces[1:] + faces[:1]))
            xs, ys = [x for x, _ in v], [y for _, y in v]
            self._geom_at, self._geom, self._extent = key, geom, (min(xs), max(xs), min(ys), max(ys))
        return self._geom

    def rounds(self):
        """A circle (x, y, radius) round each part, as geometry()."""
        c, s = math.cos(self.pa), math.sin(self.pa)
        return [(self.px + x * c - y * s, self.py + x * s + y * c, r) for x, y, r in self._rounds]

    def extent(self):
        """(left, right, top, bottom) of the shape at the pose a step ago."""
        if not self.parts:
            r = self.radius
            return self.px - r, self.px + r, self.py - r, self.py + r
        self.geometry()
        return self._extent

    def contains(self, x, y, slop=0.0):
        """Is (x, y) inside the shape (or within slop of it), at the current pose?"""
        dx, dy = x - self.x, y - self.y
        if not self.parts:
            return dx * dx + dy * dy <= (self.radius + slop) ** 2
        c, s = math.cos(self.a), math.sin(self.a)
        lx, ly = dx * c + dy * s, dy * c - dx * s
        for first, end in self.parts:
            x0, y0 = self.local[end - 1]
            for x1, y1 in self.local[first:end]:
                ex, ey = x1 - x0, y1 - y0
                if ((lx - x0) * ey - (ly - y0) * ex) / math.hypot(ex, ey) > slop:
                    break
                x0, y0 = x1, y1
            else:
                return True
        return False

    def keep_inside(self):
        """Move it back so no part is more than SLOP outside the room."""
        left, top, right, bottom = self.world.bounds
        if (left + self.R < self.x < right - self.R) and (top + self.R < self.y < bottom - self.R):
            return
        if not self.parts:
            xs = ys = (-self.radius, self.radius)
        else:
            c, s = math.cos(self.a), math.sin(self.a)
            xs = [lx * c - ly * s for lx, ly in self.local]
            ys = [lx * s + ly * c for lx, ly in self.local]
        dx = max(0.0, left - SLOP - self.x - min(xs)) + min(0.0, right + SLOP - self.x - max(xs))
        dy = max(0.0, top - SLOP - self.y - min(ys)) + min(0.0, bottom + SLOP - self.y - max(ys))
        self.x += dx
        self.px += dx
        self.y += dy
        self.py += dy

    def to_local(self, x, y):
        c, s = math.cos(self.a), math.sin(self.a)
        dx, dy = x - self.x, y - self.y
        return dx * c + dy * s, dy * c - dx * s

    def to_room(self, lx, ly):
        c, s = math.cos(self.a), math.sin(self.a)
        return self.x + lx * c - ly * s, self.y + lx * s + ly * c

    # --- sleep ----------------------------------------------------------------------------
    def wake(self):
        self.quiet = 0.0
        if not self.asleep:
            return
        for r in self.island or (self,):
            if r.asleep:
                r.asleep = False
                r.quiet = 0.0
                r.island = None
                for p in r.points:
                    p.pinned = False
                    p.px, p.py = p.x, p.y

    def sleep(self, island):
        self.asleep = True
        self.island = island
        self.vx = self.vy = self.w = 0.0
        self.px, self.py, self.pa = self.x, self.y, self.a
        self.write()
        for p in self.points:
            p.pinned = True


# --- ropes, pins, hand holds --------------------------------------------------------------
class FixedEnd(object):
    """A spot in the room."""
    prop = bone = None

    def __init__(self, x, y):
        self.x, self.y = float(x), float(y)

    def pos(self):
        return self.x, self.y

    def give(self, nx, ny):
        return 0.0

    def move(self, nx, ny, amount):
        pass


class BoneEnd(FixedEnd):
    """A spot on one of his bones, at fraction t along it. If the bone comes apart it stays on its piece."""

    def __init__(self, bone, t):
        self.bone, self.t = bone, t
        self._span = bone.span
        self._whole = bone.span[0] + (bone.span[1] - bone.span[0]) * t

    def pos(self):
        if self.bone.span != self._span:
            self.bone = self.bone.body.piece(self.bone, self._whole)
            low, high = self._span = self.bone.span
            self.t = min(1.0, max(0.0, (self._whole - low) / (high - low)))
        a, b, t = self.bone.a, self.bone.b, self.t
        return a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t

    def give(self, nx, ny):
        a, b, t = self.bone.a, self.bone.b, self.t
        return ((1.0 - t) ** 2 * (0.0 if a.pinned else a.inv_mass)
                + t * t * (0.0 if b.pinned else b.inv_mass))

    def move(self, nx, ny, amount):
        self.bone.stick.tug(self.t, nx * amount, ny * amount)
        for p, share in ((self.bone.a, 1.0 - self.t), (self.bone.b, self.t)):
            if share and not p.pinned:
                k = amount * share * p.inv_mass
                p.x += nx * k
                p.y += ny * k


class PropEnd(FixedEnd):
    """A spot on a prop, in its own coordinates."""

    def __init__(self, prop, lx, ly):
        self.prop, self.lx, self.ly = prop, lx, ly

    def pos(self):
        return self.prop.to_room(self.lx, self.ly)

    def _arm(self, nx, ny):
        x, y = self.pos()
        return (x - self.prop.x) * ny - (y - self.prop.y) * nx

    def give(self, nx, ny):
        r = self.prop
        return 0.0 if r.asleep else r.im + r.ii * self._arm(nx, ny) ** 2

    def move(self, nx, ny, amount):
        r = self.prop
        if not r.asleep:
            arm = self._arm(nx, ny)
            r.x += nx * amount * r.im
            r.y += ny * amount * r.im
            r.a += arm * amount * r.ii


class Link(object):
    """Keeps two ends at most (rope) or exactly (pin: slack=False) `length` apart."""

    def __init__(self, a, b, length, slack=True):
        self.a, self.b = a, b
        self.length = length
        self.slack = slack

    def ends(self):
        return self.a, self.b

    def solve(self):
        ax, ay = self.a.pos()
        bx, by = self.b.pos()
        dx, dy = bx - ax, by - ay
        dist = math.hypot(dx, dy)
        err = dist - self.length
        if dist < 1e-6 or (err <= 0.0 and self.slack):
            return
        nx, ny = dx / dist, dy / dist
        ga, gb = self.a.give(nx, ny), self.b.give(nx, ny)
        if ga + gb <= 0.0:
            return
        k = err / (ga + gb)
        self.a.move(nx, ny, k)
        self.b.move(nx, ny, -k)


class Grip(object):
    """The player's hand on the spot (lx, ly) of a prop: a pivot. It pulls that spot to (x, y)
    with limited strength and the prop hangs from it and turns about it freely, so what swings it
    is its own weight and momentum: it trails a hand that speeds up, and whips on when the hand
    slows. With `angle` set the wrist holds the prop turned to it instead."""

    FORCE = 3.2e5           # mass x px/s^2: the hardest it pulls, on top of holding on to a spin ...
    PUSH = 350.0 * NEWTON   # ... and the hardest it pushes him with it, on top of its weight: a man's arm
    PULL = 700.0 * NEWTON   # ... or pulls and pushes at a blade that is in him: with both
    DAMPING = 0.2           # share of the spot's speed against the hand's lost per step
    TORQUE = 6.0e7          # mass x px^2/s^2: the hardest the wrist turns
    TURN = 0.3              # share of the angle still to go, turned per step
    TURN_MAX = 45.0 * STEP  # rad per step

    def __init__(self, prop, lx, ly, x, y):
        self.prop, self.lx, self.ly = prop, lx, ly
        self.x, self.y = x, y
        self.angle = None
        far = max(prop.local, key=lambda c: math.hypot(c[0] - lx, c[1] - ly)) if prop.parts else (-lx, -ly)
        self.far = far              # the corner furthest from the hand
        self._was = (x, y)
        self._pull = (0.0, 0.0)
        self._most = 0.0            # the hardest it pulls this step
        self.meets = False          # the prop pushed against him in the last step

    def pos(self):
        return self.prop.to_room(self.lx, self.ly)

    def turn_over(self):
        """Prop.mirror it in the hand."""
        self.prop.mirror(self.lx, self.ly)
        self.ly, self.far = -self.ly, (self.far[0], -self.far[1])

    def _give(self, nx, ny):
        r = self.prop
        x, y = self.pos()
        arm = (x - r.x) * ny - (y - r.y) * nx
        return r.im + r.ii * arm * arm

    def _move(self, dx, dy):
        """An impulse (dx, dy) on the prop at the spot."""
        r = self.prop
        x, y = self.pos()
        r.a += ((x - r.x) * dy - (y - r.y) * dx) * r.ii
        r.x += dx * r.im
        r.y += dy * r.im

    def prepare(self):
        r = self.prop
        x, y = self.pos()
        spin = r.a - r.pa
        rx, ry = x - r.x, y - r.y
        arm2 = rx * rx + ry * ry
        force = self.FORCE
        if r.stuck is not None or self.meets:
            force = min(force, (self.PULL if r.stuck is not None else self.PUSH) + r.mass * GRAVITY)
        self._most = force * STEP * STEP + r.mass * spin * spin * math.sqrt(arm2)
        if self.angle is not None:
            most = self.TORQUE * STEP * STEP / (1.0 / r.ii + arm2 / r.im)
            want = max(-self.TURN_MAX, min(self.TURN_MAX, wrap(self.angle - r.pa) * self.TURN))
            r.a += max(-most, min(most, want - spin))       # about the hand
            c, s = math.cos(r.a), math.sin(r.a)
            r.x, r.y = x - (self.lx * c - self.ly * s), y - (self.lx * s + self.ly * c)

        c, s = math.cos(r.pa), math.sin(r.pa)
        ox, oy = r.px + self.lx * c - self.ly * s, r.py + self.lx * s + self.ly * c
        vx, vy = x - ox - (self.x - self._was[0]), y - oy - (self.y - self._was[1])
        self._was = (self.x, self.y)
        speed = math.hypot(vx, vy)
        if speed > 1e-9:
            k = -self.DAMPING / self._give(vx / speed, vy / speed)
            self._move(vx * k, vy * k)
        self._pull = (0.0, 0.0)

    def solve(self):
        x, y = self.pos()
        dx, dy = self.x - x, self.y - y
        dist = math.hypot(dx, dy)
        if dist < 1e-6:
            return
        give = self._give(dx / dist, dy / dist)
        ox, oy = self._pull
        nx, ny = ox + dx / give, oy + dy / give
        n, most = math.hypot(nx, ny), self._most
        if n > most:
            nx, ny = nx * most / n, ny * most / n
        self._pull = (nx, ny)
        self._move(nx - ox, ny - oy)

    def pushes(self, x, y, nx, ny):
        """px per step that its pull in this step gives the spot (x, y) of the prop along (nx, ny)."""
        r, (dx, dy) = self.prop, self._pull
        gx, gy = self.pos()
        spin = ((gx - r.x) * dy - (gy - r.y) * dx) * r.ii
        return (dx * r.im - spin * (y - r.y)) * nx + (dy * r.im + spin * (x - r.x)) * ny


# --- contacts -----------------------------------------------------------------------------
class _Particle(object):
    """A Verlet point taking part in this step's contacts."""
    particle = True
    ii = w = 0.0

    def __init__(self, p):
        self.p = p
        self.im = 0.0 if p.pinned or p.inv_mass == 0.0 else min(p.inv_mass, 1.0 / MIN_POINT_MASS)
        self.vx = self.ox = p.x - p.px
        self.vy = self.oy = p.y - p.py


def circle_polygon(cx, cy, r, poly, margin):
    """Circle against a polygon's (corners, normals): (nx, ny, x, y, sep) with the normal out
    of the polygon and (x, y) on its surface, or None if further than margin."""
    v, normals = poly
    best, face = -1e18, 0
    for i, (nx, ny, off) in enumerate(normals):
        s = nx * cx + ny * cy - off
        if s > best:
            best, face = s, i
    if best - r > margin:
        return None
    nx, ny, off = normals[face]
    if best > 0.0:
        x0, y0 = v[face]
        x1, y1 = v[(face + 1) % len(v)]
        ex, ey = x1 - x0, y1 - y0
        u = ((cx - x0) * ex + (cy - y0) * ey) / (ex * ex + ey * ey)
        if not 0.0 <= u <= 1.0:
            qx, qy = (x0, y0) if u < 0.0 else (x1, y1)
            d = math.hypot(cx - qx, cy - qy)
            if d < 1e-9 or d - r > margin:
                return None
            return (cx - qx) / d, (cy - qy) / d, qx, qy, d - r
    return nx, ny, cx - nx * best, cy - ny * best, best - r


def polygon_polygon(a, b, margin):
    """Polygons a and b as (corners, normals): list of (nx, ny, x, y, sep, feature) with the
    normal from a to b."""
    va, na = a
    vb, nb = b
    sa, fa = -1e18, 0
    for i, (nx, ny, off) in enumerate(na):
        s = min([nx * x + ny * y for x, y in vb]) - off
        if s > sa:
            sa, fa = s, i
            if s > margin:
                return ()
    sb, fb = -1e18, 0
    for i, (nx, ny, off) in enumerate(nb):
        s = min([nx * x + ny * y for x, y in va]) - off
        if s > sb:
            sb, fb = s, i
            if s > margin:
                return ()
    flip = sb > sa + 0.1        # the bias keeps the same reference face from step to step
    if flip:
        va, na, vb, nb, fa = vb, nb, va, na, fb
    nx, ny, off = na[fa]
    inc = min(range(len(nb)), key=lambda i: nx * nb[i][0] + ny * nb[i][1])
    p = [vb[inc], vb[(inc + 1) % len(vb)]]
    x0, y0 = va[fa]
    x1, y1 = va[(fa + 1) % len(va)]
    ex, ey = x1 - x0, y1 - y0
    el = math.hypot(ex, ey)
    ex, ey = ex / el, ey / el
    for tx, ty, limit in ((-ex, -ey, -(ex * x0 + ey * y0)), (ex, ey, ex * x1 + ey * y1)):
        d0 = tx * p[0][0] + ty * p[0][1] - limit
        d1 = tx * p[1][0] + ty * p[1][1] - limit
        if d0 > 0.0 and d1 > 0.0:
            return ()
        if d0 > 0.0 or d1 > 0.0:
            u = d0 / (d0 - d1)
            cut = (p[0][0] + (p[1][0] - p[0][0]) * u, p[0][1] + (p[1][1] - p[0][1]) * u)
            p[0 if d0 > 0.0 else 1] = cut
    out = []
    for i, (x, y) in enumerate(p):
        s = nx * x + ny * y - off
        if s <= margin:
            sx, sy = (-nx, -ny) if flip else (nx, ny)
            out.append((sx, sy, x, y, s, (flip, fa, inc, i)))
    return out


def _rate(j):
    """How fast the bodies of a contact move along it."""
    return sum([jx * b.vx + jy * b.vy + jw * b.w for b, jx, jy, jw, _, _, _ in j])


def _push(j, p):
    for b, _, _, _, mx, my, mw in j:
        b.vx += mx * p
        b.vy += my * p
        b.w += mw * p


class Solver(object):
    """The World solver of one arena. host: papa.props.Props (its items, links, on_contact and
    on_body_hit); the bodies and the hand's grip come from the arena."""
    NOT_IN_SCENE = ("_contacts", "_particles", "repose")        # of one step, or soon found again

    def __init__(self, arena, host):
        self.arena = arena
        self.host = host
        self.cache = {}             # contact key -> (normal impulse, friction impulse)
        self.gravity = None
        self.loads = {}             # Actor -> {a prop lying on his head, trunk or thighs: the names of the bones it is on}
        self.bears = set()          # Points that an item or another body holds up (papa.motion)
        self.repose = Repose(arena)
        self._contacts = []
        self._particles = {}
        self._keen = []             # contacts of a blade with him, and what they met

    def wake_all(self):
        for r in self.host.items:
            r.wake()

    # --- World solver hooks ---------------------------------------------------------------
    def prepare(self, world):
        if world.gravity != self.gravity:
            self.gravity = world.gravity
            self.wake_all()
        for r in self.host.items:
            if not r.asleep:
                r.fit()
                for p in r.points:
                    p.pinned = True
        for stuck in self.host.stuck:
            stuck.prepare()
        grip = self.arena.hand.grip
        if grip is not None:
            grip.prepare()

    def solve(self, world):
        for link in self.host.links:
            link.solve()
        for stuck in self.host.stuck:
            stuck.solve()
        grip = self.arena.hand.grip
        if grip is not None:
            grip.solve()

    def finish(self, world):
        props = self.host.items
        actors = self.arena.actors
        self.host.after_passes()
        self.loads = {}
        self.bears = set()
        for actor in actors:
            actor.body.skin.refresh()
        if not props and len(actors) < 2:
            self.cache = {}
            return
        for r in props:
            if not r.asleep:
                r.vx, r.vy = r.x - r.px, r.y - r.py
                r.w = (r.a - r.pa) * SPIN_DRAG
        self._contacts = []
        self._particles = {}
        self._keen = []
        touching = []           # awake prop pairs: they sleep or stay awake together
        grip = self.arena.hand.grip
        busy = set() if grip is None else {grip.prop}   # props on something that moves by itself
        if props:
            self._prop_pairs(props, touching)
            self._prop_bodies(world, props, actors, busy)
            self._prop_room(world, props)
        if len(actors) > 1:
            self._body_pairs(actors)
        if self._particles:
            self._particle_room(world)
        self._impulses()
        if grip is not None:
            grip.meets = any(c[6] > 0.0 and c[9][0] is grip.prop and isinstance(c[9][1], Bone) for c in self._contacts)
        for c, meets in self._keen:
            if c in self._contacts and c[6] > 0.0:
                self.host.on_press(*meets, c[6] / (STEP * STEP))
        self._see_what_bears(world)
        self._correct()
        self._store(world)
        self._pay_back()
        self._rest(props, touching, busy)
        self.repose.keep(self._moved_by(grip))

    # --- finding contacts -----------------------------------------------------------------
    def _add(self, key, parts, nx, ny, x, y, sep, mu, e, light=1.0):
        """One contact with normal (nx, ny) at (x, y). parts: (body, coefficient): the second
        object's parts count positive, the first's negative, so their sum is the gap's
        rate. light: a prop's mass counts for that many times less.
        Returns the approach (px per step, > 0 closing)."""
        jn, jt = [], []
        kn = kt = 0.0
        vn = 0.0
        for body, c in parts:
            im = body.im if body.particle or not body.asleep else 0.0
            if body.particle:
                rn = rt = 0.0
                ii = 0.0
            else:
                rx, ry = x - body.px, y - body.py
                rn = rx * ny - ry * nx
                rt = rx * nx + ry * ny
                im *= light
                ii = body.ii * light if im else 0.0
            vn += c * (body.vx * nx + body.vy * ny + body.w * rn)
            if not im:
                continue
            jn.append((body, c * nx, c * ny, c * rn, im * c * nx, im * c * ny, ii * c * rn))
            jt.append((body, -c * ny, c * nx, c * rt, -im * c * ny, im * c * nx, ii * c * rt))
            kn += c * c * (im + ii * rn * rn)
            kt += c * c * (im + ii * rt * rt)
        if kn <= 0.0 or sep > abs(vn) + 1.0:      # cannot close this step
            return -vn
        target = -sep if sep > 0.0 else 0.0
        if e and vn < -BOUNCE_MIN and -vn > sep:
            target = -e * vn
        pn, pt = self.cache.get(key, (0.0, 0.0))
        self._contacts.append([jn, jt, 1.0 / kn, 1.0 / kt, target, mu, pn, pt, sep, key])
        return -vn

    def _particle(self, p):
        q = self._particles.get(p)
        if q is None:
            q = self._particles[p] = _Particle(p)
        return q

    def _prop_pairs(self, props, touching):
        boxes = []
        for i, r in enumerate(props):
            pad = 0.0 if r.asleep else math.hypot(r.vx, r.vy) + abs(r.w) * r.R
            x0, x1, y0, y1 = r.extent()
            boxes.append((x0 - pad, x1 + pad, y0 - pad, y1 + pad, i, r, pad))
        boxes.sort()
        for n, (_, right, top, bottom, i, a, pad) in enumerate(boxes):
            for left, _, btop, bbottom, j, b, bpad in boxes[n + 1:]:
                if left > right + 1.5:
                    break
                if btop > bottom + 1.5 or top > bbottom + 1.5 or (a.asleep and b.asleep):
                    continue
                if i < j:
                    self._pair(a, b, pad + bpad + 1.5, touching)
                else:
                    self._pair(b, a, pad + bpad + 1.5, touching)

    def _pair(self, a, b, margin, touching):
        if not a.parts and not b.parts:
            dx, dy = b.px - a.px, b.py - a.py
            d = math.hypot(dx, dy) or 1e-6
            sep = d - a.radius - b.radius
            if sep > margin:
                return
            nx, ny = dx / d, dy / d
            found = [(nx, ny, a.px + nx * a.radius, a.py + ny * a.radius, sep, 0)]
        elif not a.parts or not b.parts:
            circle, poly = (a, b) if not a.parts else (b, a)
            found = []
            for k, part in enumerate(poly.geometry()):
                c = circle_polygon(circle.px, circle.py, circle.radius, part, margin)
                if c is not None:
                    nx, ny, x, y, sep = c
                    if circle is a:
                        nx, ny = -nx, -ny
                    found.append((nx, ny, x, y, sep, k))
        else:
            found = []
            near = list(zip(b.geometry(), b.rounds()))
            for k, (pa, (ax, ay, ar)) in enumerate(zip(a.geometry(), a.rounds())):
                for m, (pb, (bx, by, br)) in enumerate(near):
                    if (ax - bx) ** 2 + (ay - by) ** 2 > (ar + br + margin) ** 2:
                        continue
                    for nx, ny, x, y, sep, feature in polygon_polygon(pa, pb, margin):
                        found.append((nx, ny, x, y, sep, (k, m, feature)))
        if not found:
            return
        for sleeper, other in ((a, b), (b, a)):
            if sleeper.asleep and math.hypot(other.vx, other.vy) + abs(other.w) * other.R > WAKE_SPEED:
                self._rouse(sleeper)
        mu = math.sqrt(a.mu * b.mu)
        e = max(a.e, b.e)
        hit = 0.0
        for nx, ny, x, y, sep, feature in found:
            approach = self._add((a, b, feature), ((a, -1.0), (b, 1.0)), nx, ny, x, y, sep, mu, e)
            if approach > sep:
                hit = max(hit, approach)
        if hit:
            self.host.on_contact(a, hit / STEP)
            self.host.on_contact(b, hit / STEP)
        if not a.asleep and not b.asleep:
            touching.append((a, b))

    def _moved_by(self, grip):
        """The bones that something which goes its own way is at: the thing in the player's hand, one on a rope, a body that
        is not limp."""
        ends = [end for link in self.host.links for end in link.ends()]
        led = {end.prop for end in ends if end.prop is not None} | ({grip.prop} if grip is not None else set())
        bones = {end.bone for end in ends if end.bone is not None}
        bones |= {stuck.bone for stuck in self.host.stuck if stuck.prop in led}
        stirs = {p for actor in self.arena.actors if actor.brain.effort > 0.0 for p in actor.body.P.values()}
        shoved = set()              # points of one that lie against another who is not limp
        for c in self._contacts:
            one, bone = c[9][:2]
            if isinstance(bone, Bone):
                if one in led or one in stirs:
                    bones.add(bone)
                if bone.a in stirs:
                    shoved.add(one)
        if shoved:
            bones |= {b for actor in self.arena.actors for b in actor.body.bones if b.a in shoved or b.b in shoved}
        return bones

    def _rouse(self, r):
        r.wake()
        r.vx = r.vy = r.w = 0.0

    def _prop_bodies(self, world, props, actors, busy):
        for actor in actors:
            skin = actor.body.skin
            bones = []
            x0 = y0 = 1e18
            x1 = y1 = -1e18
            for bone in actor.body.bones:
                h = skin.reach(bone)
                if not h:               # nothing is left of it to bump into
                    continue
                a, b = bone.a, bone.b
                pad = h + abs(b.x - b.px) + abs(b.y - b.py) + abs(a.x - a.px) + abs(a.y - a.py)
                l, r = (a.px, b.px) if a.px < b.px else (b.px, a.px)
                t, d = (a.py, b.py) if a.py < b.py else (b.py, a.py)
                l, r, t, d = l - pad, r + pad, t - pad, d + pad
                bones.append((l, r, t, d, bone))
                x0, x1 = min(x0, l), max(x1, r)
                y0, y1 = min(y0, t), max(y1, d)
            for prop in props:
                if prop.stuck is not None and prop.stuck.body is actor.body:
                    busy.add(prop)          # a part of him for now
                    continue
                speed = 0.0 if prop.asleep else math.hypot(prop.vx, prop.vy) + abs(prop.w) * prop.R
                left, right, top, bottom = prop.extent()
                reach = speed + 1.5
                left, right, top, bottom = left - reach, right + reach, top - reach, bottom + reach
                if right < x0 or left > x1 or bottom < y0 or top > y1:
                    prop.through.pop(actor.body, None)
                    continue
                near = [bone for l, r, t, d, bone in bones if not (right < l or left > r or bottom < t or top > d)]
                if actor.body in prop.through:
                    self._goes_on(prop, actor.body, near, busy)
                    continue
                # What a thing reaches first takes the blow, the rest what is left of it. But his toes and fingers are
                # not in the way of a blade that goes at the shin behind them.
                blade = prop.spec.edge is not None
                met = [(bone, skin.meet(bone, prop)) for bone in near]
                met = sorted((((blade and bone.name.startswith(SMALL),) + min((c[8], c[4]) for c in found), n, bone, found) for n, (bone, found) in enumerate(met) if found),
                             key=lambda m: m[:2])
                for _first, _n, bone, found in met:
                    if actor.body in prop.through:      # as of now
                        self._cut_on(prop, bone)
                        continue
                    lies = self._prop_bone(prop, bone, found, busy)
                    if prop.stuck is not None and prop.stuck.body is actor.body:    # as of now
                        self._contacts = [c for c in self._contacts
                                          if c[9][0] is not prop or getattr(c[9][1], "body", None) is not actor.body]
                        busy.add(prop)
                        break
                    if lies and bone.name in BULK:
                        self.loads.setdefault(actor, {}).setdefault(prop, set()).add(bone.name)

    def _goes_on(self, prop, body, near, busy):
        """A blade going through his body touches nothing of it until it is out."""
        inside = False
        for bone in near:
            if bone.body is body and self._cut_on(prop, bone):
                inside = True
                if prop.stuck is not None:
                    busy.add(prop)
                    return
        if not inside:
            prop.through.pop(body, None)        # it is out of him again

    def _cut_on(self, prop, bone):
        """Whether a blade going through him is in this bone. If it still cuts, it cuts that too."""
        shapes = prop.geometry()
        if not prop.through.get(bone.body):
            return bone.body.skin.overlap(bone, shapes) is not None
        spot = bone.body.skin.overlap(bone, shapes, first=prop.spec.edge[0])
        if spot is None:
            return bone.body.skin.overlap(bone, shapes) is not None
        x, y, t, k = spot
        a, b = self._particle(bone.a), self._particle(bone.b)
        vx = prop.vx - prop.w * (y - prop.py) - a.vx * (1.0 - t) - b.vx * t
        vy = prop.vy + prop.w * (x - prop.px) - a.vy * (1.0 - t) - b.vy * t
        speed = math.hypot(vx, vy)
        if speed > IMPACT_MIN:
            self.host.on_body_hit(prop, bone, t, k, speed / STEP, prop.spec.mass, vx / speed, vy / speed, x, y)
        return True

    def _prop_bone(self, prop, bone, found, busy):
        """Contacts of prop with one bone, `found` by Skin.meet. Returns whether the prop lies on it."""
        a, b = bone.a, bone.b
        if prop.parts and prop.spec.edge is not None:       # what its edge does goes before its back
            found.sort(key=lambda c: -prop.keen(c[6]))
        lies = False
        first = len(self._contacts)
        pa, pb = self._particle(a), self._particle(b)
        if prop.asleep:
            if max(math.hypot(pa.vx, pa.vy), math.hypot(pb.vx, pb.vy)) > BODY_WAKE_SPEED:
                self._rouse(prop)
        else:
            busy.add(prop)
        hits = []
        grip = self.arena.hand.grip
        grip = grip if grip is not None and grip.prop is prop else None
        for i, (nx, ny, x, y, sep, t, k, feature, soon) in enumerate(found):
            parts = [(prop, -1.0)]
            if t < 1.0:
                parts.append((pa, 1.0 - t))
            if t > 0.0:
                parts.append((pb, t))
            lies = lies or (ny > 0.5 and sep < CONTACT_SLOP)     # the prop presses down on it
            key = prop, bone, feature
            light = 1.0
            if prop.light > 1.0:
                vx = prop.vx - prop.w * (y - prop.py) - pa.vx * (1.0 - t) - pb.vx * t
                vy = prop.vy + prop.w * (x - prop.px) - pa.vy * (1.0 - t) - pb.vy * t
                light = prop.light if vx * nx + vy * ny > IMPACT_MIN else 1.0
            approach = self._add(key, parts, nx, ny, x, y, sep, math.sqrt(prop.mu * BODY_FRICTION), 0.0, light)
            if prop.keen(k) and self._contacts and self._contacts[-1][9] == key:
                self._keen.append((self._contacts[-1], (prop, bone, t, nx, ny, x, y)))
            if approach > IMPACT_MIN and approach > sep and grip is not None:
                approach -= max(0.0, grip.pushes(x, y, nx, ny))         # leaning on him is no blow, however light the thing
            if approach > IMPACT_MIN and approach > sep:
                arm = (x - prop.px) * ny - (y - prop.py) * nx
                mass = prop.heft / (prop.im + prop.ii * arm * arm)      # what stands behind this spot of it
                hits.append((-prop.keen(k), soon, -approach * mass, i, (t, k, approach, mass, nx, ny, x, y)))
        hits.sort()             # its edge first, else the spot that reaches him first
        while hits:
            keen, _soon, _force, _i, (t, k, approach, mass, nx, ny, x, y) = hits[0]
            one = hits[:1]
            if not keen:            # what lands flat hits him with the middle of what touches him: it is one blow
                one = [h for h in hits if h[4][1] == k and h[4][4] * nx + h[4][5] * ny > FLAT]
                whole = sum(h[2] for h in one)
                t, approach, mass, x, y = (sum(h[2] * h[4][n] for h in one) / whole for n in (0, 2, 3, 6, 7))
            hits = [h for h in hits if h not in one]
            if self.host.on_body_hit(prop, bone, t, k, approach / STEP, mass, nx, ny, x, y):
                del self._contacts[first:]
                return False
        return lies

    def _prop_room(self, world, props):
        left, top, right, bottom = world.bounds
        for r in props:
            if r.asleep:
                continue
            reach = math.hypot(r.vx, r.vy) + abs(r.w) * r.R + 1.5
            x0, x1, y0, y1 = r.extent()
            planes = []
            if y1 + reach > bottom:
                planes.append((0, 0.0, -1.0, -bottom))
            if y0 - reach < top:
                planes.append((1, 0.0, 1.0, top))
            if x0 - reach < left:
                planes.append((2, 1.0, 0.0, left))
            if x1 + reach > right:
                planes.append((3, -1.0, 0.0, -right))
            if not planes:
                continue
            corners = [v for part in r.geometry() for v in part[0]] if r.parts else None
            hit = 0.0
            for side, nx, ny, off in planes:
                if corners is None:
                    found = ((0, r.px - nx * r.radius, r.py - ny * r.radius),)
                else:
                    found = [(i, x, y) for i, (x, y) in enumerate(corners)]
                for i, x, y in found:
                    sep = nx * x + ny * y - off
                    if sep > reach:
                        continue
                    approach = self._add((r, side, i), ((r, 1.0),), nx, ny, x, y, sep, r.mu, r.e)
                    if approach > sep:
                        hit = max(hit, approach)
            if hit:
                self.host.on_contact(r, hit / STEP)

    def _body_pairs(self, actors):
        boxes = []
        for actor in actors:
            pts = set()
            for bone in actor.body.bones:
                pts.add(bone.a)
                pts.add(bone.b)
            xs, ys = [p.x for p in pts], [p.y for p in pts]
            boxes.append((min(xs) - 30.0, max(xs) + 30.0, min(ys) - 30.0, max(ys) + 30.0, pts, actor))
        for i, one in enumerate(boxes):
            for two in boxes[i + 1:]:
                if one[0] > two[1] or two[0] > one[1] or one[2] > two[3] or two[2] > one[3]:
                    continue
                self._points_against(one[4], two[5])
                self._points_against(two[4], one[5])

    def _points_against(self, points, actor):
        """The points of one body against what is left of the bulk of another."""
        skin = actor.body.skin
        skin.refresh()
        bones = []
        for bone in actor.body.bones:
            if bone.name in BULK and skin.reach(bone):
                h = skin.reach(bone) + BESIDE
                bones.append((min(bone.a.px, bone.b.px) - h, max(bone.a.px, bone.b.px) + h,
                              min(bone.a.py, bone.b.py) - h, max(bone.a.py, bone.b.py) + h, bone))
        for p in points:
            near = None
            for l, r, t, d, bone in bones:
                if l - p.r < p.px < r + p.r and t - p.r < p.py < d + p.r:
                    gap = skin.surface(bone, p.px, p.py, False)
                    if gap is not None and (near is None or abs(gap[0]) < abs(near[0])):
                        near = gap + (bone,)
            if near is None or near[0] - p.r > BESIDE:
                continue
            gap, nx, ny, bone = near
            a, b = bone.a, bone.b
            u = seg_dist(p.px, p.py, a.px, a.py, b.px, b.py)[1]
            parts = [(self._particle(p), 1.0), (self._particle(a), u - 1.0), (self._particle(b), -u)]
            self._add((p, bone), parts, nx, ny, p.px, p.py, gap - p.r, BODY_FRICTION, 0.0)

    def _particle_room(self, world):
        """Body points in a contact also feel the floor and walls here, or whatever rests on
        them would push them through."""
        left, top, right, bottom = world.bounds
        for p, q in list(self._particles.items()):
            for side, nx, ny, sep in ((0, 0.0, -1.0, bottom - p.ry - p.py), (1, 0.0, 1.0, p.py - top - p.ry),
                                      (2, 1.0, 0.0, p.px - left - p.rx), (3, -1.0, 0.0, right - p.rx - p.px)):
                if sep < CONTACT_SLOP + abs(q.vx) + abs(q.vy) + 2.0:
                    self._add((p, side), ((q, 1.0),), nx, ny, p.px, p.py, sep, BODY_FRICTION, 0.0)

    # --- solving --------------------------------------------------------------------------
    def _start_from_last(self):
        """Start from the pushes of the last step, which hold what rests. A push only ever takes energy out. What a
        landing left does not fit any more and would add some, and a thing caught between his own parts was pushed
        harder every step until it shot out. So each heap of things that touch starts from the share of its pushes
        that takes out the most."""
        held = [c for c in self._contacts if c[6] or c[7]]
        roots = {}

        def root(b):
            while roots[b] is not b:
                roots[b] = b = roots[roots[b]]
            return b

        for c in held:
            first = None
            for j in c[0]:
                b = root(roots.setdefault(j[0], j[0]))
                if first is None:
                    first = b
                else:
                    roots[b] = first
        was = {b: (b.vx, b.vy, b.w) for b in roots}
        rates = [(_rate(c[0]), _rate(c[1])) for c in held]
        for c in held:
            _push(c[0], c[6])
            _push(c[1], c[7])
        sums = {}
        for c, (vn, vt) in zip(held, rates):
            s = sums.setdefault(root(c[0][0][0]), [0.0, 0.0])
            s[0] -= c[6] * (vn - c[4]) + c[7] * vt
            s[1] += c[6] * (_rate(c[0]) - vn) + c[7] * (_rate(c[1]) - vt)
        shares = {b: min(1.0, max(0.0, takes / costs)) if costs > 0.0 else 0.0 for b, (takes, costs) in sums.items()}
        for b, (vx, vy, w) in was.items():
            k = shares[root(b)]
            if k < 1.0:
                b.vx, b.vy, b.w = vx + k * (b.vx - vx), vy + k * (b.vy - vy), w + k * (b.w - w)
        for c in held:
            k = shares[root(c[0][0][0])]
            c[6] *= k
            c[7] *= k

    def _impulses(self):
        contacts = self._contacts
        self._start_from_last()
        for _ in range(ITERATIONS):
            for c in contacts:
                jn, jt, mn, mt, target, mu, pn, pt, _, _ = c
                v = 0.0
                for body, jx, jy, jw, _, _, _ in jn:
                    v += jx * body.vx + jy * body.vy + jw * body.w
                new = pn + mn * (target - v)
                if new < 0.0:
                    new = 0.0
                d = new - pn
                if d:
                    c[6] = pn = new
                    for body, _, _, _, mx, my, mw in jn:
                        body.vx += mx * d
                        body.vy += my * d
                        body.w += mw * d
                v = 0.0
                for body, jx, jy, jw, _, _, _ in jt:
                    v += jx * body.vx + jy * body.vy + jw * body.w
                new = pt - mt * v
                limit = mu * pn
                if new > limit:
                    new = limit
                elif new < -limit:
                    new = -limit
                d = new - pt
                if d:
                    c[7] = new
                    for body, _, _, _, mx, my, mw in jt:
                        body.vx += mx * d
                        body.vy += my * d
                        body.w += mw * d

    def _see_what_bears(self, world):
        up = {}
        for jn, _, _, _, _, _, pn, _, _, key in self._contacts:
            if pn > 0.0 and isinstance(key[1], Bone):
                for body, _, jy, _, _, _, _ in jn:
                    if body.particle and jy < 0.0:
                        up[body] = up.get(body, 0.0) - jy * pn
        weight = BEARS * world.gravity * STEP * STEP
        self.bears = {q.p for q, lift in up.items() if lift * q.im > weight > 0.0}

    def _correct(self):
        """Push deep overlaps apart without adding speed. A thing he holds between his own parts does not push those
        apart: his joints would pull them back every step, and that whirls him and the thing around."""
        moved, pushes, deep = {}, {}, []
        for jn, _, mn, _, _, _, _, _, sep, key in self._contacts:
            if sep >= -SLOP:
                continue
            k = min(CORRECT_MAX, CORRECT * (-sep - SLOP)) * mn
            on_him = key[0] if isinstance(key[1], Bone) and jn[0][0] is key[0] else None
            deep.append((jn, k, on_him))
            if on_him is not None:
                s = pushes.setdefault(on_him, [0.0, 0.0, 0.0])
                s[0] += jn[0][1] * k
                s[1] += jn[0][2] * k
                s[2] += k
        for jn, k, on_him in deep:
            one_way = 1.0               # share of its pushes on him that go the same way
            if on_him is not None:
                x, y, whole = pushes[on_him]
                one_way = math.hypot(x, y) / whole
            for body, _, _, _, mx, my, mw in jn:
                if body.particle:
                    mx, my, mw = mx * one_way, my * one_way, mw * one_way
                d = moved.get(body)
                if d is None:
                    d = moved[body] = [0.0, 0.0, 0.0]
                d[0] += mx * k
                d[1] += my * k
                d[2] += mw * k
        for body, (dx, dy, da) in moved.items():
            if body.particle:
                p = body.p
                p.x += dx
                p.px += dx
                p.y += dy
                p.py += dy
            else:
                body.x += dx
                body.px += dx
                body.y += dy
                body.py += dy
                body.a += da
                body.pa += da

    def _pay_back(self):
        """Each push between a thing and him counts in full: what a point of his was too light to take, he takes."""
        owed = {}
        for jn, jt, _, _, _, _, pn, pt, _, key in self._contacts:
            if not (pn or pt) or not isinstance(key[1], Bone):
                continue
            for (q, nx, ny, _, _, _, _), (_, tx, ty, _, _, _, _) in zip(jn, jt):
                if q.particle and q.im < q.p.inv_mass:
                    share = 1.0 - q.im / q.p.inv_mass
                    was = owed.get(q.p, (0.0, 0.0))
                    owed[q.p] = was[0] + share * (nx * pn + tx * pt), was[1] + share * (ny * pn + ty * pt)
        if not owed:
            return
        for actor in self.arena.actors:
            mine = actor.body.mine()
            gets = [push for p, push in owed.items() if p in mine]
            free = [p for p in mine if p.inv_mass and not p.pinned]
            if gets and free:
                mass = sum(1.0 / p.inv_mass for p in free)
                dx, dy = (sum(push[i] for push in gets) / mass for i in (0, 1))
                for p in free:
                    p.x += dx
                    p.y += dy

    def _store(self, world):
        self.cache = {c[9]: (c[6], c[7]) for c in self._contacts}
        left, top, right, bottom = world.bounds
        for p, q in self._particles.items():
            if not q.im:
                continue
            p.x += q.vx - q.ox
            p.y += q.vy - q.oy
            for low, high, name, prev, reach in ((top, bottom, "y", "py", p.ry), (left, right, "x", "px", p.rx)):
                v = getattr(p, name)
                clamped = min(max(v, low + reach), high - reach)
                if clamped != v:
                    setattr(p, name, clamped)
                    setattr(p, prev, getattr(p, prev) + clamped - v)

    def _rest(self, props, touching, busy):
        """Write the solved poses to the points and put quiet islands to sleep."""
        for r in props:
            if r.asleep:
                continue
            r.x, r.y, r.a = r.px + r.vx, r.py + r.vy, r.pa + r.w
            # a corner still past a wall after the impulses (deep spawn, hard shove)
            r.keep_inside()
            r.write()
            for p in r.points:
                p.pinned = False
            if math.hypot(r.vx, r.vy) + abs(r.w) * r.R < SLEEP_SPEED and r not in busy:
                r.quiet += STEP
            else:
                r.quiet = 0.0
        if not any(r.quiet >= SLEEP_TIME and not r.asleep for r in props):
            return
        roots = {r: r for r in props if not r.asleep}

        def root(r):
            while roots[r] is not r:
                roots[r] = r = roots[roots[r]]
            return r

        for a, b in touching:
            if a in roots and b in roots:
                roots[root(a)] = root(b)
        for link in self.host.links:
            a, b = link.a.prop, link.b.prop
            if a in roots and b in roots:
                roots[root(a)] = root(b)
        awake = set()
        for r in roots:
            if r.quiet < SLEEP_TIME:
                awake.add(root(r))
        for link in self.host.links:     # tied to him: never sleeps
            for end, other in ((link.a, link.b), (link.b, link.a)):
                if end.prop in roots and other.bone is not None:
                    awake.add(root(end.prop))
        islands = {}
        for r in roots:
            if root(r) not in awake:
                islands.setdefault(root(r), []).append(r)
        for island in islands.values():
            for r in island:
                r.sleep(island)
