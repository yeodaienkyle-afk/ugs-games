"""Blades in flesh: what stops one, what drives it, and the one that is in him.

Pure simulation (no Ren'Py). There is one rule. A blade that meets him with its point or its edge goes on for as long as
the force behind it is more than what is before it takes: skin first and most, flesh little, bone very much. Back the way it
came only rubbing holds it. Whose force that is does not matter: a hand, a swing, his own weight as he falls on it, the floor
against its handle. So a Stuck, the blade in him, is a joint of the World solver that slides along two lines:

    in and out      the way it went in: its point along the blade, or its edge the way that looks
    along the edge  a blade in him by its point cuts on that way; one in him by its edge is drawn through its cut there

and is stiff against everything else (its back, turning it), so that way it is a lever that moves him.

papa.props asks way() what of a blade is in front and goes_in() whether what is behind it breaks his skin, makes the Stuck, and
does to him what Stuck.slide() says it has newly cut: damage goes by what it cuts, never by time. What lies on its way are
the cells of papa.flesh, on one line through his sheet (papa.wounds.line).

Forces are mass x px/s^2: one newton is NEWTON of them (he is damage.BODY_MASS for 80 kg, 189 px for a metre). Items weigh
several times what real ones do, and the player's hand is ten times a real one. Where the numbers come from: docs/superpowers/
specs/2026-12-22-flesh-map-design.md, 2c.
"""
import collections
import math

from papa import damage, wounds
from papa.body import HEAD_BONE, TORSO_BONES
from papa.flesh import BONY, CELL, CODES
from papa.physics import GRAVITY, STEP, seg_dist, wrap

NEWTON = damage.NEWTON
STRIKES = 380.0             # px/s against him: from there it is its own weight that counts, below that what pushes it

# --- a point: what stops it, whatever its speed
SKIN, SKIN_PX = 110.0 * NEWTON, 3.0         # skin and shirt, over the px they give before it is through
FLESH = 45.0 * NEWTON                       # what is under that, and all that has no line below
POINT = {CODES[c]: n * NEWTON for c, n in {         # it finds its way between and beside what is not a closed shell
    "r": 200.0, "m": 350.0, "v": 120.0, "b": 500.0, "j": 900.0, "p": 1200.0, "k": 1600.0}.items()}
# --- an edge: what a px of flesh as wide as an arm takes; bone and what is thicker cost more (wounds.costs)
EDGE = 600.0 * NEWTON
BLUNTER = 3.0               # a less keen one needs more: by 1 / keen to this power
SLICE = 18.0 * NEWTON       # a blade in him by its point: for each px of his flesh around it that it cuts on along its edge
# --- what holds it
RUBS, RUBS_PER = 15.0 * NEWTON, 1.2 * NEWTON        # flesh around it, and more for each px it is in ...
GRIPS = 2.5                 # ... and this many times its own weight, as heavy as our items are: it does not fall out of him
SINKS = 0.5                 # ... of that against going in, so that its weight alone does not sink it
BONE_GRIPS = 300.0 * NEWTON # wedged in bone
TURNS = 3.0e4               # torque for each px that an edge is in, that turns the blade in its cut, over what its weight does

TIP_FIRST = 0.6             # this much of its way along the blade (cosine): it goes in with the point ...
EDGE_FIRST = 0.35           # ... or this much toward the cutting side: with the edge; else it only knocks
TIP_NEAR = 14.0             # px from its point at which he still meets the point
ENDS = 8.0                  # px: an edge meets him no nearer to its ends than this
SHALLOW = 4.0               # px: a cut no deeper than this does not hold the blade
MISSES = 24.0               # px it goes without meeting flesh: it only brushes past
OWN = 6.0                   # px from the skin of a bone at which a line goes into that bone and not into its neighbour
LANES = 6.0                 # px between those spots of an edge
STAYS = 3                   # steps in which it comes no nearer: a light arm flies ahead of it, and what is behind that is next
EDGE_LEAST = 1.5            # px of flesh that a swing must be good for to cut at all
LEANS = 0.8                 # share of a push against him that is left a step later: skin takes a jolt, not a push
STILL = 0.02                # px: less is no way
FULL = 1.0 - 1e-9           # so much of a force is all of it
PRIED = 0.6                 # rad from how it cut in: so far turned, an edge is pried out of him
SKIDS = 6.0                 # px beside where it met him: what is hardly in him has slipped off by then
WEDGED = 2.0                # px of bone that hold it as hard as any
HOLDS = frozenset(CODES[c] for c in "bkjpm")        # bone that holds a blade: not ribs, which give way
TISSUE_PX = {CODES[c]: 3.0 for c in "bkjrpm"}       # px of flesh that a px of these is worth as damage by a point

Way = collections.namedtuple("Way", "ux uy point")
Way.__doc__ = """The way a blade goes in: along the unit vector (ux, uy), with its point or with its edge."""
Cuts = collections.namedtuple("Cuts", "bone cells px x0 y0 x1 y1 wide lanes", defaults=((),))
Cuts.__doc__ = """What it has newly cut: [cell] of the sheet of that Bone, worth `px` of flesh, from (x0, y0) to (x1, y1) of the room; wide: with its edge,
so nothing is left of them (see papa.wounds.part). lanes: of an edge, the whole way that spots all along it have come: [((x, y) where that
began, (x, y) before this cut, (x, y) now)]. Its line is only the middle of it, and an axe is as broad as his head."""


# --- the blade itself -------------------------------------------------------------------------------------
def may_stick(prop, level):
    """Whether this item is a blade that goes into flesh and stays there, at this level."""
    return (prop.spec.edge is not None and prop.spec.use is None and prop.stuck is None
            and damage.VIOLENCE[level].cuts)


def _side(prop):
    """The side of it that cuts, in its own coordinates: +1 or -1 of y."""
    return -1.0 if prop.flip else 1.0


def _blade(prop):
    """[(x, y)] of the corners of what is sharp."""
    return [c for first, end in prop.parts[prop.spec.edge[0]:] for c in prop.local[first:end]]


def _tip(prop):
    return max(_blade(prop))


def _guard(prop):
    """x at which the blade begins: no further in than this."""
    return min(_blade(prop))[0]


def _edge(prop, lx):
    """The spot of its edge at lx, or as near to that as there is one."""
    side, found = _side(prop), []
    for first, end in prop.parts[prop.spec.edge[0]:]:
        x0, y0 = prop.local[end - 1]
        for x1, y1 in prop.local[first:end]:
            if x0 != x1 and min(x0, x1) <= lx <= max(x0, x1):
                found.append((side * (y0 + (y1 - y0) * (lx - x0) / (x1 - x0)), lx))
            x0, y0 = x1, y1
    if not found:
        found = [(-abs(x - lx), x) for x, _y in _blade(prop)]
        return _edge(prop, max(found)[1])
    return lx, side * max(found)[0]


def way(prop, dx, dy, lx=None):
    """The Way a blade goes in by that is moved or pushed along (dx, dy) against him, meeting him at lx of its own
    coordinates (None: anywhere): with its point or its edge, or None if neither is in front."""
    n = math.hypot(dx, dy)
    if n < 1e-9:
        return None
    c, s, side = math.cos(prop.a), math.sin(prop.a), _side(prop)
    if prop.spec.point and (dx * c + dy * s) / n >= TIP_FIRST and (lx is None or _tip(prop)[0] - lx <= TIP_NEAR):
        return Way(c, s, True)
    if (dy * c - dx * s) / n * side >= EDGE_FIRST:
        return Way(-s * side, c * side, False)
    return None


def spot(prop, x, y, way):
    """(lx, ly, x, y): the spot of a blade that goes first where it met him at (x, y), in its own coordinates and in the room,
    at the pose of a step ago."""
    c, s = math.cos(prop.pa), math.sin(prop.pa)
    if way.point:
        lx, ly = _tip(prop)
    else:
        lx = (x - prop.px) * c + (y - prop.py) * s
        lx, ly = _edge(prop, min(_tip(prop)[0] - ENDS, max(_guard(prop) + ENDS, lx)))
    return lx, ly, prop.px + lx * c - ly * s, prop.py + lx * s + ly * c


def _blunt(prop):
    """How much more than the sharpest edge it needs."""
    return prop.spec.edge[1] ** -BLUNTER


def _line(bone, x, y, way, now=True):
    """The wounds.Line of a blade at (x, y) of the room through the flesh of this bone, or None. What of him lies side by side in
    the picture may hang apart now: where it came in is where his skin is in the room (papa.skin)."""
    line = wounds.line(bone.body.flesh, bone, x, y, way.ux, way.uy, not way.point)
    if line is not None and line.start < 0.0:
        line = line._replace(start=max(line.start, -bone.body.skin.back(bone, x, y, way.ux, way.uy, now) / CELL))
    return line


def meets(bones, x, y, way, flies=0.0):
    """(Bone, wounds.Line): whose flesh a blade at (x, y) of the room comes to first along its Way, of these bones of one
    body; None if it is about to miss them all, False if it is deep in him already. flies: px it goes in this step."""
    found, deep = [], False
    for bone in bones:
        if seg_dist(x, y, bone.a.px, bone.a.py, bone.b.px, bone.b.py)[0] > bone.width + MISSES + flies:
            continue
        line = _line(bone, x, y, way, False)
        if line is None or line.start * CELL > MISSES + flies:
            continue
        if line.start * CELL < -MISSES:
            deep = True
            continue
        far = line.start * CELL
        gap = bone.body.skin.surface(bone, x + way.ux * far, y + way.uy * far, False)
        if gap is not None and abs(gap[0]) <= OWN:      # not what is beside it in the picture, as it hangs elsewhere now
            found.append((line.start, len(found), bone, line))
    return min(found)[2:] if found else False if deep else None


def goes_in(prop, line, way, energy=0.0, force=0.0, tough=1.0):
    """Whether that much energy of a swing, or that steady a push, gets the blade through his skin at the start of a line.
    tough: how many times the usual force he takes."""
    if way.point:
        return energy >= SKIN * SKIN_PX * tough or force >= SKIN * tough
    takes = EDGE * _blunt(prop) * line.thick * tough
    return energy >= takes * EDGE_LEAST or force >= takes


def _gives(done, off, before, behind):
    """Whether it goes on where it is `off` px too far: all that holds it before (or behind) it is used up."""
    return off > 0.0 and done <= -before * FULL or off < 0.0 and done >= behind * FULL


# --- in him -----------------------------------------------------------------------------------------------
class Stuck(object):
    """A blade in one of his bones, or about to be. The World solver holds the two together as far as his flesh does.

    depth: px it is in him now, 0 until it is; bone: the one it moves with; (u, n): the way in, in the frame of that bone
    (along it, across it); way_out(): the way out, in the room."""

    def __init__(self, prop, bone, x, y, way, tough=1.0):
        """(x, y): where it met him, as in spot; tough: see goes_in, papa.props keeps it up to date."""
        self.tough = tough
        self.prop, self.bone = prop, bone
        self.body = bone.body
        self.point = way.point
        self.lx, self.ly, x, y = spot(prop, x, y, way)
        self.room = self.lx - _guard(prop) if way.point else None       # px it can go in: a point no further than its handle
        a, b = bone.a, bone.b
        ex, ey = b.px - a.px, b.py - a.py
        n = math.hypot(ex, ey) or 1.0
        ex, ey = ex / n, ey / n
        # all in the frame of the bone: along it from a in px, and across it
        self.along, self.side = (x - a.px) * ex + (y - a.py) * ey, (y - a.py) * ex - (x - a.px) * ey
        self.u, self.n = way.ux * ex + way.uy * ey, way.uy * ex - way.ux * ey
        self.angle = self.straight = wrap(prop.pa - math.atan2(ey, ex))
        self._span = bone.span
        self.facing = self.body.facing
        self.gone = 0.0             # px it has gone along the way in, from (x, y)
        self.across = 0.0           # px it has gone beside that, along (-n, u)
        self.slit = 0.0             # px it has cut on along its edge
        self.skin = None            # `gone` at which it met his flesh
        self.depth = 0.0
        self.within = 0.0           # px of that which his flesh is around: less than depth where it is out on the other side
        self.wedged = 0.0           # px of bone it went through
        self.through = False        # its edge is out of him on the other side
        self.line = None            # wounds.Line it goes along
        self._cell = -1
        self._new = True
        self._misses = MISSES       # px that it may go without meeting flesh
        self._idle = 0              # ... and how many steps it came no nearer to any
        self._limits = self._sides = (0.0, 0.0)
        self._early = []            # Cuts of before the solver's passes, and where his bone was then
        self._early_at = 0.0, 0.0, 1.0, 0.0
        self._ahead_now = 0.0       # the force that what is before it takes in this step
        self._turn_most = 0.0
        self._pull, self._push, self._twist = 0.0, 0.0, 0.0
        self._light = 1.0           # _lightness
        # for papa.props: what he has not felt yet, and when he last did
        self.sore = self.unheard = self.deepest = 0.0
        self.felt_at = self.said_at = -1e9
        self.told = False

    # --- where it is ----------------------------------------------------------------------
    def _frame(self):
        a, b = self.bone.a, self.bone.b
        dx, dy = b.x - a.x, b.y - a.y
        n = math.hypot(dx, dy) or 1e-6
        return a, b, dx / n, dy / n, n

    def way_out(self):
        """(x, y): the unit vector in the room along which it comes out."""
        _a, _b, ex, ey, _n = self._frame()
        return -(ex * self.u - ey * self.n), -(ey * self.u + ex * self.n)

    def _place(self):
        """Where the spot should be, in the frame of the bone."""
        return (self.along + self.u * self.gone - self.n * self.across,
                self.side + self.n * self.gone + self.u * self.across)

    def _target(self, a, ex, ey):
        """Where the spot of the blade should be now."""
        t, h = self._place()
        return a.x + ex * t - ey * h, a.y + ey * t + ex * h

    def _off(self, a, ex, ey):
        """(px further in, px further beside that) than it should be the spot is."""
        x, y = self.prop.to_room(self.lx, self.ly)
        tx, ty = self._target(a, ex, ey)
        ux, uy = ex * self.u - ey * self.n, ey * self.u + ex * self.n
        return (x - tx) * ux + (y - ty) * uy, (y - ty) * ux - (x - tx) * uy

    def follow(self):
        """The bone may be in pieces now: go with the one that the blade is in. Returns whether there is one."""
        bones = self.body.bones
        if self.bone.span == self._span and self.bone in bones:
            return True
        low, high = self._span
        whole = self.body.flesh.spec_length(self.bone.name)
        middle = self._place()[0] - self.u * self.depth / 2.0       # of what of it is in him
        spot = min(high, max(low, low + middle / whole))            # a joint's flesh reaches past the bone
        bone = next((b for b in bones if b.name == self.bone.name and b.span[0] <= spot <= b.span[1]
                     and (b.piece or not self.bone.piece)), None)        # never from a part that came off to what he grew instead
        if bone is None:
            return False
        self.along += (low - bone.span[0]) * whole
        self.bone, self._span = bone, bone.span
        return True

    def _back(self, px):
        """Move it by so much, the way it came, without giving it any speed."""
        prop, (x, y) = self.prop, self.way_out()
        prop.x, prop.y, prop.px, prop.py = prop.x + x * px, prop.y + y * px, prop.px + x * px, prop.py + y * px
        prop.write()

    def expel(self, px):
        """His flesh pushes it out by so much, the way it came."""
        self._back(px)
        self._go(-px)

    def _turn(self):
        """He has turned round (Body.turn mirrors him): so has what is in him."""
        self.facing = self.body.facing
        self.prop.mirror(self.lx, self.ly)
        self.ly, self.side, self.n, self.angle = -self.ly, -self.side, -self.n, -self.angle
        self.across, self.straight = -self.across, -self.straight
        prop, (a, _b, ex, ey, _n) = self.prop, self._frame()
        prop.a = prop.pa = math.atan2(ey, ex) + self.angle
        x, y = self._target(a, ex, ey)
        c, s = math.cos(prop.a), math.sin(prop.a)
        prop.x, prop.y = x - self.lx * c + self.ly * s, y - self.lx * s - self.ly * c
        prop.px, prop.py = prop.x - (a.x - a.px), prop.y - (a.y - a.py)
        prop.write()

    # --- what is before it ----------------------------------------------------------------
    def _begin(self):
        """Its line through his flesh, from where it is. It may have flown a little way into him already: from his skin."""
        _a, _b, ex, ey, _n = self._frame()
        x, y = self._target(self.bone.a, ex, ey)
        ux, uy = ex * self.u - ey * self.n, ey * self.u + ex * self.n
        self.body.skin.refresh()
        self.line = _line(self.bone, x, y, Way(ux, uy, self.point))
        if self.line is not None and self.line.start < 0.0:
            back = self.line.start * CELL
            self.along += self.u * back
            self.side += self.n * back
            self.line = self.line._replace(cx=self.line.cx + self.line.dx * self.line.start,
                                           cy=self.line.cy + self.line.dy * self.line.start, start=0.0)

    def _beside(self):
        """Cells beside its line that the blade is now. An edge stays in its cut, however it is drawn along it."""
        if not self.point:
            return 0.0
        return self.across / CELL * (-1.0 if self.bone.flip else 1.0)

    def _takes(self, sheet, i, at):
        """The force that a point or an edge needs to go through cell i, `at` px along its way."""
        if self.point:
            tissue = sheet.map.tissue[i]
            force = POINT.get(tissue, FLESH) if sheet.bone[i] else FLESH
            if not sheet.open[i] and (self.skin is None or at - self.skin < SKIN_PX):
                force = max(force, SKIN)
            return force * self.tough
        return self.tough * EDGE * _blunt(self.prop) * self.line.thick * wounds.costs(sheet, i, self.prop.spec.mass) / CELL

    def _work(self, far):
        """What it takes, force x px, to go on by `far` px."""
        if self.line is None:
            return 0.0
        sheet, work = self.body.flesh.look(self.bone), 0.0
        for at, i in wounds.along(sheet, self.line, self.gone, self.gone + far, self._beside()):
            if i >= 0:
                work += self._takes(sheet, i, at)
        return work

    def _good_for(self, work, far):
        """px of the next `far` that so much work, force x px, takes it."""
        if self.line is None:
            return far
        sheet, at, end = self.body.flesh.look(self.bone), self.gone, self.gone + far
        for n, i in wounds.along(sheet, self.line, at, math.floor(end) + 1.0, self._beside()):
            step = min(n, end) - at
            takes = self._takes(sheet, i, n) * step if i >= 0 else 0.0
            if takes > work:
                return at + step * work / takes - self.gone
            work, at = work - takes, at + step
        return far

    def _next(self):
        """The force that the very next bit of him takes."""
        if self.line is None:
            return 0.0
        sheet = self.body.flesh.look(self.bone)
        for at, i in wounds.along(sheet, self.line, self.gone, self.gone + 1.0, self._beside()):
            return self._takes(sheet, i, at) if i >= 0 else 0.0
        return 0.0

    def rubs(self, back=True):
        """The force that rubs on it as it goes: back out of him, or further in."""
        if self.depth <= 0.0:
            return 0.0
        weighs = (GRIPS if back else SINKS) * self.prop.spec.mass * GRAVITY
        held = (RUBS + RUBS_PER * self.within + weighs) * min(1.0, self.depth / SHALLOW)
        return held + BONE_GRIPS * min(1.0, self.wedged / WEDGED)

    # --- World solver ---------------------------------------------------------------------
    def prepare(self):
        """Once per step, after the prop's pose is read."""
        self.follow()
        if self.body.facing != self.facing:
            self._turn()
        self._pull = self._push = self._twist = 0.0
        a, _b, ex, ey, _n = self._frame()
        self._light = self._lightness(a)
        if self._new:
            self._go_beside(self._off(a, ex, ey)[1])
            self._begin()
        further = self._off(a, ex, ey)[0]
        rubs, stiff = self.rubs(), self.depth >= SHALLOW
        self._early, ahead = [], 0.0
        if self._new:
            ahead, further = self._arrive(further, a, ex, ey)
        ahead += self._ahead(further)
        self._ahead_now = ahead
        left = self.left
        if 0.0 < left < further and self._drives(further) >= ahead * left:
            self._early += self._go(left)       # up to the hilt, which then stops it
            left = 0.0
        self._early_at = a.x, a.y, ex, ey
        self._new = False
        self._limits = 1e18 if left <= 0.0 else (ahead + self.rubs(back=False)) * STEP * STEP, rubs * STEP * STEP
        self._sides = tuple(f * STEP * STEP for f in self._hold_beside(rubs, stiff))
        self._turn_most = 1e18 if stiff and self.point else self._hold_turn() * STEP * STEP

    @property
    def left(self):
        """px it can still go in."""
        return 1e9 if self.room is None or self.skin is None else self.room - self.depth

    def _arrive(self, further, a, ex, ey):
        """The step in which it met him: it may be some way into him already, further than it goes in a step. Returns (what that
        takes of the force of this step, px that it is about to go)."""
        goes = max(STILL, self._speed(a, ex, ey))
        self._misses += max(goes, further)
        if further <= goes:
            return 0.0, further
        far = self._good_for(self._drives(goes), further - goes)
        work = self._work(far)
        self._early = self._go(far)
        self._back(further - goes - far)    # it is no deeper in him than it cut
        return work / goes, goes

    def _ahead(self, further):
        """The force that what lies in its way takes, when it is about to go on by so many px."""
        far = min(further, max(1.0, self.left))
        if far < 2.0:
            return self._next()
        return self._work(far) / far

    def _drives(self, further):
        """The energy, force x px, of going so many px in this step."""
        return self.prop.spec.mass * (further / STEP) ** 2 / 2.0

    def _moves(self, a):
        """(x, y) px by which the spot of it moves in this step, against him."""
        r = self.prop
        c, s = math.cos(r.pa), math.sin(r.pa)
        x, y = r.to_room(self.lx, self.ly)
        x, y = x - r.px - self.lx * c + self.ly * s, y - r.py - self.lx * s - self.ly * c
        b, t = self.bone.b, self._place()[0] / (self.bone.stick.length or 1.0)
        x -= (a.x - a.px) * (1.0 - t) + (b.x - b.px) * t
        y -= (a.y - a.py) * (1.0 - t) + (b.y - b.py) * t
        return x, y

    def _lightness(self, a):
        """How many times lighter it is to him than it moves (Prop.light): while it drives into him, not while it lies in him or
        he carries it along."""
        r, (x, y) = self.prop, self.prop.to_room(self.lx, self.ly)
        c, s = math.cos(r.pa), math.sin(r.pa)
        own = math.hypot(x - r.px - self.lx * c + self.ly * s, y - r.py - self.lx * s - self.ly * c)
        drives = math.hypot(*self._moves(a)) > STRIKES * STEP and own > math.hypot(a.x - a.px, a.y - a.py)
        return r.light if drives else 1.0

    def _speed(self, a, ex, ey):
        """px it goes further into him in this step."""
        x, y = self._moves(a)
        return x * (ex * self.u - ey * self.n) + y * (ey * self.u + ex * self.n)

    def _hold_turn(self):
        """The torque that keeps it from turning in him."""
        r, (x, y) = self.prop, self.prop.to_room(self.lx, self.ly)
        return (TURNS * self.depth + GRIPS * r.spec.mass * GRAVITY * math.hypot(x - r.x, y - r.y) * min(1.0, self.depth / SHALLOW))

    def _hold_beside(self, rubs, stiff):
        """The forces that keep it from going beside its way: (toward -, toward +) of `across`."""
        if self.depth <= 0.0:
            return 0.0, 0.0
        if not stiff:
            return rubs, rubs
        if self.point:
            cut = self.across * _side(self.prop)
            on = rubs if cut < self.slit - STILL else SLICE * _blunt(self.prop) * self.within * self.tough + rubs
            back = rubs if cut > STILL else 1e12
            return (back, on) if _side(self.prop) > 0.0 else (on, back)
        if not self.prop.spec.point:
            return 1e12, 1e12
        at, toward = self._on_blade()       # drawn through its cut, no further than the guard
        stop = 1e12 if at <= _guard(self.prop) else rubs
        return (rubs, stop) if toward > 0.0 else (stop, rubs)

    def _on_blade(self):
        """(x along the blade at which it is in his cut, +1 or -1: which way of `across` brings the guard nearer)."""
        c, s = math.cos(self.angle), math.sin(self.angle)
        along = -self.n * c + self.u * s
        return self.lx - self.across * along, 1.0 if along > 0.0 else -1.0

    def solve(self):
        r = self.prop
        a, b, ex, ey, n = self._frame()
        ia = 0.0 if a.pinned else a.inv_mass / self._light
        ib = 0.0 if b.pinned else b.inv_mass / self._light
        turn = wrap(self.angle + math.atan2(ey, ex) - r.a)
        give = r.ii + (ia + ib) / (n * n)
        if turn and give and self._turn_most:
            most = self._turn_most
            k = max(-most, min(most, self._twist + turn / give)) - self._twist
            self._twist += k
            r.a += k * r.ii
            a.x -= ey * k * ia / n
            a.y += ex * k * ia / n
            b.x += ey * k * ib / n
            b.y -= ex * k * ib / n
            a, b, ex, ey, n = self._frame()
        ux, uy = ex * self.u - ey * self.n, ey * self.u + ex * self.n
        self._push = self._draw(a, b, ex, ey, n, ia, ib, -uy, ux, self._push, -self._sides[1], self._sides[0])
        self._pull = self._draw(a, b, ex, ey, n, ia, ib, ux, uy, self._pull, -self._limits[0], self._limits[1])

    def _draw(self, a, b, ex, ey, n, ia, ib, dx, dy, done, least, most):
        """Bring the spot and its place in the bone together along (dx, dy), with what is left of least .. most; returns the
        impulse of this step."""
        if least == most:
            return done
        r = self.prop
        x, y = r.to_room(self.lx, self.ly)
        tx, ty = self._target(a, ex, ey)
        gap = (tx - x) * dx + (ty - y) * dy
        t, h = self._place()
        t, h = t / n, h / n * (dx * ex + dy * ey)
        # how each end of the bone moves the place in it: (dx, dy) by its share, and the bone's turn
        ax, ay = (1.0 - t) * dx - h * ey, (1.0 - t) * dy + h * ex
        bx, by = t * dx + h * ey, t * dy - h * ex
        arm = (x - r.x) * dy - (y - r.y) * dx
        k = gap / (r.im + r.ii * arm * arm + ia * (ax * ax + ay * ay) + ib * (bx * bx + by * by))
        k = max(least, min(most, done + k)) - done
        r.x += dx * k * r.im
        r.y += dy * k * r.im
        r.a += arm * k * r.ii
        a.x -= ax * k * ia
        a.y -= ay * k * ia
        b.x -= bx * k * ib
        b.y -= by * k * ib
        return done + k

    # --- going on -------------------------------------------------------------------------
    def slide(self):
        """After the passes of a step: where the force was too much for him, it has moved. Returns [Cuts]: what it has
        newly cut."""
        a, _b, ex, ey, _n = self._frame()
        further, beside = self._off(a, ex, ey)
        cuts, self._early = [self._carried(c) for c in self._early], []
        was = self.gone
        moved = _gives(self._push, beside, *self._sides[::-1])
        met = self.skin is not None
        if moved and not met:
            self._go_beside(beside)
        if _gives(self._pull, further, *self._limits):
            cuts += self._go(self._good_for(self._ahead_now * further, further) if further > 0.0 else further)
        if self.skin is None and self.gone < was + 0.1:
            self._idle += 1
        if moved and met:
            cuts += self._go_beside(beside)
        if abs(self._twist) >= self._turn_most * FULL:
            if self.point:
                self._point_on(*self._spot(self.gone, self.across))
            else:
                self.angle = wrap(self.prop.a - math.atan2(ey, ex))
        if cuts and not self.point:
            self.straight = self.angle
        if self.point and self.gone > was:
            cuts += self._go_on(self.gone - was)
        return cuts

    def _carried(self, cuts):
        """The Cuts of before the passes, where his bone has taken them since."""
        x0, y0, ex, ey = self._early_at
        a, _b, fx, fy, _n = self._frame()
        c, s = ex * fx + ey * fy, ex * fy - ey * fx

        def now(x, y):
            x, y = x - x0, y - y0
            return a.x + x * c - y * s, a.y + x * s + y * c

        (ox, oy), (x, y) = now(cuts.x0, cuts.y0), now(cuts.x1, cuts.y1)
        return cuts._replace(x0=ox, y0=oy, x1=x, y1=y, lanes=[tuple(now(*spot) for spot in lane) for lane in cuts.lanes])

    def _spot(self, gone, across):
        a, _b, ex, ey, _n = self._frame()
        t, h = self.along + self.u * gone - self.n * across, self.side + self.n * gone + self.u * across
        return a.x + ex * t - ey * h, a.y + ey * t + ex * h

    def _go(self, far):
        was, self.gone = self.gone, self.gone + far
        if self.skin is not None and self.room is not None:
            self.gone = min(self.gone, self.skin + self.room)
        if self.line is None:
            return []
        cells, px, sheet, fresh = [], 0.0, self.body.flesh.look(self.bone), self.skin is None
        if far > 0.0:
            for at, i in wounds.along(sheet, self.line, was, self.gone, self._beside()):
                if i < 0:
                    continue
                if self.skin is None:
                    self.skin = at - 1.0
                bony = sheet.map.tissue[i] in BONY and sheet.bone[i] > 0.0
                hard = bony and sheet.map.tissue[i] in HOLDS
                if self.point:
                    px += TISSUE_PX.get(sheet.map.tissue[i], 1.0) if bony else 1.0
                    self.wedged += hard
                else:
                    px += self.line.thick * wounds.costs(sheet, i, self.prop.spec.mass) / CELL
                    self.wedged += hard
                if i != self._cell:
                    self._cell = i
                    cells.append(i)
        else:
            self.wedged = max(0.0, self.wedged + far)
        if self.skin is not None:
            self.depth = max(0.0, self.gone - self.skin)
            self.deepest = max(self.deepest, self.depth)
            self._around(sheet)
            if not self.point and far > 0.0:
                self.through = wounds.ends(sheet, self.line, self.gone)
        if not cells and not px:
            return []
        return [Cuts(self.bone, cells, px, *self._spot(was, self.across), *self._spot(self.gone, self.across), wide=not self.point,
                     lanes=() if self.point else self._lanes(None if fresh else was))]

    def _lanes(self, was):
        """Cuts.lanes. was: `gone` before this cut, None if it is the first."""
        begin = self.skin - MISSES
        ways = [self._spot(gone, self.across) for gone in (begin, begin if was is None else was, self.gone)]
        x0, y0 = self.prop.to_room(self.lx, self.ly)
        first, last = _guard(self.prop), _tip(self.prop)[0]
        count = max(1, int((last - first) / LANES))
        found = []
        for k in range(count + 1):
            x, y = self.prop.to_room(*_edge(self.prop, first + (last - first) * k / count))
            found.append(tuple((wx + x - x0, wy + y - y0) for wx, wy in ways))
        return found

    def _around(self, sheet):
        """How much of it his flesh is around now. An edge is in him with all of its depth."""
        self.within = self.depth
        if self.point and self.line is not None:
            self.within = float(sum(sheet.map.tissue[i] > 0 for _at, i in wounds.along(sheet, self.line, self.skin, self.gone, self._beside()) if i >= 0))

    def _go_beside(self, far):
        if self.skin is None:       # not in him yet: that is where it goes in, then
            self.along, self.side = self.along - self.n * far, self.side + self.u * far
            if self.line is not None:
                aside = far / CELL * (-1.0 if self.bone.flip else 1.0)
                self.line = self.line._replace(cx=self.line.cx - self.line.dy * aside, cy=self.line.cy + self.line.dx * aside)
            return []
        self.across += far
        if not self.point or self.line is None:
            return []
        cut = self.across * _side(self.prop)
        if cut < 0.0:
            self.across = 0.0
        if cut <= self.slit:
            return []
        done, self.slit = self.slit, cut
        sheet, cells = self.body.flesh.look(self.bone), []
        if int(cut / CELL) > int(done / CELL):
            cells = [i for _at, i in wounds.along(sheet, self.line, self.skin, self.gone, self._beside()) if i >= 0]
            self.through = not cells            # out of him at the side
            self._around(sheet)
        px = wounds.SLICED * self.depth * (cut - done)
        return [Cuts(self.bone, list(dict.fromkeys(cells)), px, *self._spot(self.skin, self.across), *self._spot(self.gone, self.across), wide=False)]

    @property
    def out(self):
        """Whether it is out of him again, the way it came or drawn through its cut, or never got into him."""
        if self.skin is None:
            return self.gone < -1.0 or self.gone > self._misses or self._idle >= STAYS
        if not self.point and (abs(wrap(self.angle - self.straight)) > PRIED
                               or self.prop.spec.point and self._on_blade()[0] > _tip(self.prop)[0]):
            return True
        return self.depth <= 0.0 or self.skids

    @property
    def skids(self):
        """Whether it only scratched him and is beside where it did."""
        return 0.0 < self.depth < SHALLOW and abs(self.across) > SKIDS

    @property
    def missed(self):
        """Whether it never was in him, so that it touches him as anything else does."""
        return self.skin is None or self.skids

    def _go_on(self, far):
        """Out of a limb its point goes on into his trunk or head: it is stuck in that from then on. far: px that it has
        just gone. Returns [Cuts]: what of that was in there."""
        trunk = TORSO_BONES + (HEAD_BONE,)
        if self.skin is None or self.bone.name in trunk or not self.body.connected(self.bone):
            return []
        x, y = self.prop.to_room(self.lx, self.ly)
        if self.body.skin.within(self.bone, x, y, 0.0):
            return []
        others = [b for b in map(self.body.bone, trunk) if self.body.connected(b)]
        ox, oy = self.way_out()
        for n in range(int(far / CELL), -1, -1):        # where on its way it came in
            back = n * CELL
            px, py = x + ox * back, y + oy * back
            other = next((b for b in others if self.body.skin.within(b, px, py, 0.0)), None)
            if other is not None and not self.body.skin.within(self.bone, px, py, 0.0):
                self.bone, self._span = other, other.span
                self.across = self.slit = self.wedged = 0.0
                self.through = False
                self._point_on(x, y)
                self.gone -= back
                return self._go(back)
        return []

    def _point_on(self, x, y):
        """Its point is at (x, y) and goes on the way that it looks now."""
        a, _b, ex, ey, _n = self._frame()
        ux, uy = math.cos(self.prop.a), math.sin(self.prop.a)
        self.u, self.n = ux * ex + uy * ey, uy * ex - ux * ey
        self.along = (x - a.x) * ex + (y - a.y) * ey - self.u * self.gone + self.n * self.across
        self.side = (y - a.y) * ex - (x - a.x) * ey - self.n * self.gone - self.u * self.across
        self.angle = self.straight = wrap(self.prop.a - math.atan2(ey, ex))
        cx, cy, dx, dy = self.body.flesh.way(self.bone, x, y, ux, uy)
        back, beside = self.gone / CELL, self._beside()
        self.line = wounds.Line(cx - dx * back + dy * beside, cy - dy * back - dx * beside, dx, dy, 0.0, 1.0)
