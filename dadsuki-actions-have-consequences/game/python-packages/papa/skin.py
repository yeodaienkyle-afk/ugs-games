"""The one shape of him: the outline of the flesh he has now, bent as his skin is, for whatever meets him.

Pure simulation (no Ren'Py). Body.skin is one Skin, made with his flesh map. The outline is read from the cells of papa.flesh
as they are now, so a dent goes in, a crater and a lost part are open, and a part cut off has its own. It is read again only
for a sheet whose shape changed (Sheet.shape). papa.flex bends it with his picture.

    meet(bone, ...)       where a thing touches this bone's skin, or will this step: the contacts of papa.collide
    overlap(bone, ...)    a spot where a thing is in its flesh, or None
    gap(bone, x, y)       how far a spot is from its skin, and which way that is
    has(bone, x, y)       whether this bone's flesh is there, to the cell
    surface(bone, x, y)   the same again, for who asks many times in a row
    within(bone, x, y, r) whether it is that near
    back(bone, x, y, ...) how far in it a spot is, the way it came
    nearest(x, y)         what of him is there, or nearest to it
    reach(bone)           px from its line that its skin reaches at most

All in room px. A thing is Rigid.geometry(): convex parts as (corners, faces), corners clockwise on screen, face i from corner
i to i + 1 with its normal out of the part. `now`: at his pose now, else at that of a step ago (where contacts are found).
"""
import math
import re

from papa import flex
from papa.physics import seg_dist

ROUGH = 0.8                 # cells the outline may lie beside the edge of the cells: the more, the fewer corners
BENT = 0.25                 # share of a joint's angle that one straight stretch of skin may span
SMOOTH = 14.0               # px of skin round a spot whose lie decides which way it pushes: cells have steps, skin has not
RUN = 4                     # edges of a straight stretch from one spot to the next that may become a corner, where he bends
STUMP = 2.0                 # px round the bare end of a bone that the floor stops all the same
STRETCHES = 16              # in so many steps his outline follows a bone that grows
CRUMB = 6                   # cells: a smaller group of them stops nothing
STILL = 0.04                # px: what has moved less than this against each other still touches as it did
QUIET = 0.5                 # px a step: slower than this they are at rest against each other
REST = 1.5                  # px from the skin that already counts as lying on it
DEEP = 5.0                  # px: deeper in him than this no single edge knows the way out; the whole part does
BESIDE = 5.0                # px: contacts nearer together than this are one
SAME_WAY = 0.9              # cosine between two normals that are taken for the same
SPARE = 5.0                 # px that bent skin may lie further from its bone than when he stands
_RUNS = {}                  # piece + 1 -> what finds its cells in a row


# --- from cells to an outline -----------------------------------------------------------------------------
def _cells_now(sheet):
    """(per place of the sheet, with a rim of nothing: the piece whose flesh lies there now, + 1, or 0; {place in the sheet:
    the cell that lies there}, where he is dented)."""
    w, h, live = sheet.w, sheet.h, sheet.live
    there, moved = bytearray(live), {}
    dx, dy = sheet.dent_x, sheet.dent_y
    if any(dx) or any(dy):
        for i, x in enumerate(dx):
            y = dy[i]
            if x or y:
                k = sheet.spot(i % w + 0.5 - x / 2.0, i // w + 0.5 - y / 2.0)       # a cell is 2 px
                there[i] = live[k] if k >= 0 else 0
                moved[i] = k
    wide = w + 2
    rim = bytes(wide)
    return rim + b"".join(b"\0" + bytes(there[r * w:r * w + w]) + b"\0" for r in range(h)) + rim, moved


def _loops(there, wide, value):
    """[[(x, y, place)]]: the outer edges of each group of this value, clockwise: the middle of the edges that begin or end a
    straight run, and of some between, and the place inside it. Places and x, y count the rim."""
    find = _RUNS.setdefault(value, re.compile(b"[" + re.escape(bytes([value])) + b"]+", re.S)).finditer
    out, seen = [], set()
    ahead = ((1, 0), (0, 1), (-1, 0), (0, -1))                  # right, down, left, up
    right, left = (0, -1, -1 - wide, -wide), (-wide, 0, -1, -1 - wide)      # the places on each side of an edge that begins at a corner
    for run in find(there):
        start = run.start()
        if start in seen:
            continue
        at, way = start + wide, 3           # up along its left side
        area, loop = 0, []
        first = (at, way)
        turned, ran = True, 0
        while True:
            place = at + right[way]
            dx, dy = ahead[way]
            x, y = at % wide, at // wide
            if way == 3:
                seen.add(place)
            area += x * dy - y * dx
            to = at + dx + dy * wide
            nxt = (way + 1) % 4 if there[to + right[way]] != value else way if there[to + left[way]] != value else (way + 3) % 4
            ran = 0 if turned else ran + 1
            if nxt != way or ran % RUN == 0:
                loop.append((x + dx * 0.5, y + dy * 0.5, place))
            turned = nxt != way
            at, way = to, nxt
            if (at, way) == first:
                break
        if area >= 2 * CRUMB:               # the edge of a hole goes the other way round
            out.append(loop)
    return out


def _simpler(points, apart):
    """The numbers of the points that are needed: no other lies more than ROUGH beside the line, and no two that are `apart`
    (in how they bend) are next to each other."""
    n = len(points)
    far = max(range(n), key=lambda i: (points[i][0] - points[0][0]) ** 2 + (points[i][1] - points[0][1]) ** 2)
    keep, todo = [], [(0, far), (far, n)]
    while todo:
        i, j = todo.pop()
        (x0, y0), (x1, y1) = points[i][:2], points[j % n][:2]
        dx, dy = x1 - x0, y1 - y0
        length = math.hypot(dx, dy)
        worst, at = ROUGH, None
        for k in range(i + 1, j):
            x, y = points[k][0] - x0, points[k][1] - y0
            d = abs(x * dy - y * dx) / length if length > 1e-9 else math.hypot(x, y)
            if d > worst:
                worst, at = d, k
        if at is None and j - i > 1 and apart(i, j % n):
            at = (i + j) // 2
        if at is None:
            keep.append(i)
        else:
            todo += [(i, at), (at, j)]
    return sorted(keep)


def _about(span):
    """The stretch of a bone, roughly: one that grows (papa.regrow) is a little longer in every step."""
    return round(span[0] * STRETCHES), round(span[1] * STRETCHES), span[1] >= 1.0


def _same(was, now):
    for a, b in zip(was, now):
        if a - b > STILL or b - a > STILL:
            return False
    return True


class Loop(object):
    """One closed outline: corners in the resting frame of the bone that each of them is on, clockwise as he is drawn. Edge i goes
    from corner i to the next, and is of the bone of corner i."""
    __slots__ = ("spec", "bones", "corners", "of", "past", "need", "out", "spots", "seen", "boxes", "frames", "rest", "ends")

    def __init__(self, spec, bones, corners):
        self.spec = spec
        # [(Bone, (x, y) from its a to its b at rest, the neighbour that bends its a end or None, that of its b end, its a at rest)]
        self.bones = bones
        self.corners = corners      # [(index in bones, x, y, share of the angle at its a end, share at its b end)]
        n = len(corners)
        self.of = {}                # Bone -> its edges; one that has none here (_simpler may drop its last) is not in it
        for i, c in enumerate(corners):
            self.of.setdefault(bones[c[0]][0], []).append(i)
        # Bone -> the corners of others at which its edges end
        self.past = {b: [(i + 1) % n for i in mine if corners[(i + 1) % n][0] != corners[i][0]] for b, mine in self.of.items()}
        # Bone -> [index in bones of those that its edges touch]
        self.need = {b: sorted({corners[i][0] for i in mine} | {corners[(i + 1) % n][0] for i in mine}) for b, mine in self.of.items()}
        self.out = [None] * n       # per edge, once asked for: the way out of him there at rest, in the frame of its bone
        self.spots = [[None] * n, [None] * n]       # a step ago, now: where the corners are in the room
        self.seen = [[-1] * len(bones), [-1] * len(bones)]          # per bone the look at him (Skin.look) that its corners there are of
        self.boxes = {}             # Bone -> (the look it is of, (left, right, top, bottom) of its edges a step ago)
        self.frames = [[None] * len(bones), [None] * len(bones)]    # a step ago, now: per bone where it is (_frame), of the same look
        self.rest = {}              # (Bone, turned about) -> its angle at rest
        # Bone -> the points of him that say where its skin is
        self.ends = {b[0]: tuple({p for k in (b[0], b[2], b[3]) if k is not None for p in (k.a, k.b)}) for b in bones}

    def near(self, bone, now, look):
        """The corners in the room, [(x, y)]: those of the edges of this bone are right, the others may be old."""
        spots, seen = self.spots[now], self.seen[now]
        for k in self.need[bone]:
            if seen[k] != look:
                seen[k] = look
                self.frames[now][k] = frame = self._frame(k, now)
                self._place(self.of[self.bones[k][0]], frame, spots)
        return spots

    def box(self, bone, look):
        """(left, right, top, bottom) of the edges of this bone in the room, a step ago."""
        kept = self.boxes.get(bone)
        if kept is None or kept[0] != look:
            spots = self.near(bone, False, look)
            ends = [spots[i] for i in self.of[bone]]
            ends += [spots[i] for i in self.past[bone]]
            xs, ys = [c[0] for c in ends], [c[1] for c in ends]
            kept = self.boxes[bone] = look, (min(xs), max(xs), min(ys), max(ys))
        return kept[1]

    def room(self, now, look):
        """[(x, y)] of all its corners in the room."""
        for bone in self.of:
            self.near(bone, now, look)
        return self.spots[now]

    def _frame(self, k, now):
        """Where bone k is: (its a, cos and sin of how far it has turned from rest, that turn, how much further its neighbours at
        its a and its b end have, its side, its b at rest)."""
        bone, (fx, fy), one, two = self.bones[k][:4]
        turn, first, second = self._turn(bone, now), 0.0, 0.0
        if one is not None:
            first = flex.wrap(self._turn(one, now) - turn)
        if two is not None:
            second = flex.wrap(self._turn(two, now) - turn)
        a, side = bone.a, -1.0 if bone.flip else 1.0
        return (a.x if now else a.px, a.y if now else a.py, math.cos(turn), math.sin(turn), turn, first, second, side, fx * side, fy)

    def _turn(self, bone, now):
        """flex.turn_of, at either pose."""
        rest = self.rest.get((bone, bone.flip))
        if rest is None:
            rest = self.rest[bone, bone.flip] = flex.rest_angle(self.spec, bone.name, bone.flip)
        a, b = bone.a, bone.b
        return (math.atan2(b.y - a.y, b.x - a.x) if now else math.atan2(b.py - a.py, b.px - a.px)) - rest

    def _place(self, which, frame, spots):
        """papa.flex.bend for these corners, all on the bone of this frame."""
        cos, sin, corners = math.cos, math.sin, self.corners
        ax, ay, c, s, _turn, first, second, side, fx, fy = frame
        for i in which:
            _k, x, y, one, two = corners[i]
            x *= side
            if one and first:
                cc, ss = cos(first * one), sin(first * one)
                x, y = x * cc - y * ss, x * ss + y * cc
            if two and second:
                cc, ss = cos(second * two), sin(second * two)
                x, y = x - fx, y - fy
                x, y = fx + x * cc - y * ss, fy + x * ss + y * cc
            spots[i] = ax + x * c - y * s, ay + x * s + y * c

    def outward(self, i):
        """The unit vector out of him at edge i a step ago, evened over SMOOTH px of skin. (After near of its bone.)"""
        k, _x, _y, one, two = self.corners[i]
        if self.out[i] is None:
            self.out[i] = self._out(i, k)
        turn, first, second, side = self.frames[False][k][4:8]
        turn += one * first + two * second
        x, y = self.out[i]
        c, s = math.cos(turn), math.sin(turn)
        x *= side
        return x * c - y * s, x * s + y * c

    def _out(self, i, k):
        n = len(self.corners)
        at = [self.corners[(i + d) % n] for d in (-1, 0, 1, 2)]
        # each in the frame of bone k: the frames of a piece that stands lie side by side
        (ax, ay), (x0, y0), (x1, y1), (bx, by) = [(c[1] + self.bones[c[0]][4][0] - self.bones[k][4][0],
                                                   c[2] + self.bones[c[0]][4][1] - self.bones[k][4][1]) for c in at]
        dx, dy = x1 - x0, y1 - y0
        spare = (SMOOTH - math.hypot(dx, dy)) / 2.0
        if spare > 0.0:
            for ex, ey in ((x0 - ax, y0 - ay), (bx - x1, by - y1)):
                length = math.hypot(ex, ey)
                if length > 1e-6:
                    far = min(1.0, spare / length)
                    dx, dy = dx + ex * far, dy + ey * far
        length = math.hypot(dx, dy) or 1.0
        return dy / length, -dx / length

    @staticmethod
    def encloses(corners, x, y):
        inside = False
        x0, y0 = corners[-1]
        for x1, y1 in corners:
            if (y0 > y) != (y1 > y) and x < (x1 - x0) * (y - y0) / (y1 - y0) + x0:
                inside = not inside
            x0, y0 = x1, y1
        return inside


def _hull(points):
    """The convex outline of some points as a part: (corners clockwise on screen, faces)."""
    points = sorted(set(points))
    if len(points) < 3:
        return None
    halves = []
    for row in (points, points[::-1]):
        half = []
        for x, y in row:
            while len(half) > 1 and ((half[-1][0] - half[-2][0]) * (y - half[-2][1])
                                     - (half[-1][1] - half[-2][1]) * (x - half[-2][0])) <= 1e-9:
                half.pop()
            half.append((x, y))
        halves.append(half[:-1])
    corners = halves[0] + halves[1]
    if len(corners) < 3:
        return None
    faces = []
    for (x0, y0), (x1, y1) in zip(corners, corners[1:] + corners[:1]):
        n = math.hypot(x1 - x0, y1 - y0)
        nx, ny = (y1 - y0) / n, (x0 - x1) / n
        faces.append((nx, ny, nx * x0 + ny * y0))
    return corners, faces


def _fewer(found):
    """Of many contacts those that matter: of each way they push, the first and the one furthest beside it."""
    if len(found) < 2:
        return found
    found.sort(key=lambda c: (c[8], c[4]))
    out = []
    while found:
        first = found[0]
        nx, ny = first[0], first[1]
        same = [c for c in found if c[0] * nx + c[1] * ny >= SAME_WAY]
        found = [c for c in found if c[0] * nx + c[1] * ny < SAME_WAY]
        out.append(first)
        if len(same) > 1:
            here = first[3] * nx - first[2] * ny
            other = max(same, key=lambda c: abs(c[3] * nx - c[2] * ny - here))
            if abs(other[3] * nx - other[2] * ny - here) > BESIDE:
                out.append(other)
    return out


def bar(x0, y0, x1, y1, r):
    """The way from one spot to another, r px to every side, as a convex part."""
    n = math.hypot(x1 - x0, y1 - y0)
    ux, uy = ((x1 - x0) / n, (y1 - y0) / n) if n > 1e-6 else (1.0, 0.0)
    ux, uy = ux * r, uy * r
    corners = [(x0 - ux + uy, y0 - uy - ux), (x1 + ux + uy, y1 + uy - ux), (x1 + ux - uy, y1 + uy + ux), (x0 - ux - uy, y0 - uy + ux)]
    return _hull(corners)


class Skin(object):
    NOT_IN_SCENE = ("_joined", "_links", "_made", "_of", "_reach", "look", "_things", "_met", "_last")      # made from the rest

    def __init__(self, body, flesh):
        self.body, self.flesh = body, flesh
        self._joined = None         # how his bones hang together, as the outlines were made for it
        self._links = {}
        self._made = {}             # Sheet -> (its shape then, how its bones hung together, [Loop], what is known of its edges)
        self._of = {}               # Bone -> [Loop]
        self._reach = {}
        self._bare = set()          # the Points that lost what hung there
        self.look = 0               # rises with every refresh
        self._things = {}           # what met him since then -> _parts of it
        self._met, self._last = {}, {}              # (Bone, thing) -> (where both were, how they touch) since then, before then

    # --- making it --------------------------------------------------------------------------------------
    def refresh(self):
        """Look at him again: only what changed since is made anew. Whoever asks more than one question asks this first."""
        self.look += 1
        self._things.clear()
        self._met, self._last = {}, self._met
        joined = [(b, b.attached, _about(b.span), b.piece) for b in self.body.bones]
        sheets = self.flesh.sheets
        same = joined == self._joined
        if same and len(self._made) == len(sheets) and all([self._made[s][0] == s.shape for s in sheets]):
            return
        if not same:
            self._joined = joined
            self._made = {sheet: made for sheet, made in self._made.items() if sheet in sheets}
            self._links = flex.links_of(self.flesh.spec, self.body)
        self._last = {}
        for sheet in sheets:
            shape, hung, _loops_then, known = self._made.get(sheet, (None, None, None, None))
            hangs = hung if same and hung is not None else [(b, _about(b.span), b.piece) + tuple(end and end[1] for end in self._links[b])
                                                            for b in self.body.bones if b.name in sheet.map.bones]
            if hangs != hung:
                known = {}
            elif shape == sheet.shape:
                continue
            self._made[sheet] = sheet.shape, hangs, self._outline(sheet, known), known
        self._of, self._reach = {b: [] for b in self.body.bones}, dict.fromkeys(self.body.bones, 0.0)
        for _shape, _hangs, loops, _known in self._made.values():
            for loop in loops:
                for k, x, y, _one, _two in loop.corners:
                    bone, (fx, fy) = loop.bones[k][:2]
                    self._reach[bone] = max(self._reach[bone], seg_dist(x, y, 0.0, 0.0, fx, fy)[0])
                for bone in loop.of:
                    self._of[bone].append(loop)
        self._stumps()

    def _stumps(self):
        """An end that lost what hung there stands on what is left: his ankle is as high as his foot only while it is on."""
        ends = {}
        for bone in self.body.bones:
            for p in (bone.a, bone.b):
                ends.setdefault(p, []).append(bone)
        built = [name for b in self.flesh.spec.bones for name in (b.a, b.b)]
        for p, bones in ends.items():
            if len(bones) >= built.count(p.name):
                self._bare.discard(p)           # what grows on it again (papa.regrow) makes it as thick as it was
            elif p not in self._bare:
                self._bare.add(p)
                p.unplant()
                p.r = p.rx = p.ry = min(p.r, max([STUMP] + [self._past(bone, bone.b is p) for bone in bones]))

    def _past(self, bone, b):
        """px from the b (else a) end of a bone to the furthest of its skin beyond that end."""
        far = 0.0
        for loop in self._of[bone]:
            for k, x, y, _one, _two in loop.corners:
                if loop.bones[k][0] is bone:
                    fx, fy = loop.bones[k][1]
                    along = x * fx + y * fy
                    if b and along > fx * fx + fy * fy:
                        far = max(far, math.hypot(x - fx, y - fy))
                    elif not b and along < 0.0:
                        far = max(far, math.hypot(x, y))
        return far

    def _outline(self, sheet, known):
        """[Loop] of every piece of this sheet. known: {spot of an edge: its bone and corner}, kept while his bones hang together
        as they do: a dent moves few of them."""
        spec, fixed = self.flesh.spec, sheet.map
        there, moved = _cells_now(sheet)
        wide, w, owner = sheet.w + 2, sheet.w, sheet.owner
        loops = []
        for value in sorted(set(there) - {0}):
            for points in _loops(there, wide, value):
                bones, number, corners = [], {}, []
                for x, y, place in points:
                    i = (place // wide - 1) * w + place % wide - 1
                    i = moved.get(i, i)
                    spot = x, y, i, value, owner[i]
                    if spot not in known:
                        bone = self.flesh.bone_at(sheet, i)
                        if bone is not None:
                            (ax, ay), far, one, two = frame = self._frame(bone)
                            bone = bone, frame, self._corner(fixed.x0 + (x - 1.0) * 2.0 - ax, fixed.y0 + (y - 1.0) * 2.0 - ay, far, one, two)
                        known[spot] = bone
                    if known[spot] is None:
                        continue
                    bone, frame, corner = known[spot]
                    k = number.get(bone)
                    if k is None:
                        k = number[bone] = len(bones)
                        bones.append(frame)
                    corners.append((k,) + corner)
                if len(corners) < 3:
                    continue
                keep = _simpler([(c[1] / 2.0 + bones[c[0]][0][0] / 2.0, c[2] / 2.0 + bones[c[0]][0][1] / 2.0) for c in corners],
                                lambda i, j, c=corners: c[i][0] != c[j][0] and bool(c[i][3] or c[i][4] or c[j][3] or c[j][4])
                                or abs(c[i][3] - c[j][3]) > BENT or abs(c[i][4] - c[j][4]) > BENT)
                if len(keep) >= 3:
                    loops.append(Loop(spec, [(bone, bones[k][1], bones[k][2] and bones[k][2][1], bones[k][3] and bones[k][3][1], bones[k][0])
                                             for bone, k in number.items()], [corners[i] for i in keep]))
        return loops

    def _frame(self, bone):
        """(resting spot of its a, from there to its b, link at a, link at b), as papa.flesh.Flesh._frame."""
        spec = self.flesh.spec
        whole = spec.bone(bone.name)
        (ax, ay), (bx, by) = spec.points[whole.a][:2], spec.points[whole.b][:2]
        t0, t1 = bone.span
        one, two = self._links[bone]
        return (ax + (bx - ax) * t0, ay + (by - ay) * t0), ((bx - ax) * (t1 - t0), (by - ay) * (t1 - t0)), one, two

    @staticmethod
    def _corner(x, y, far, one, two):
        """A spot of the resting body as papa.flex bends it: (x, y, its share of the angle at the a end, at the b end)."""
        first = second = 0.0
        if one is not None:
            k = one[0]
            first = 1.0 - flex.share(k.parent, k.child, x * k.axis[0] + y * k.axis[1])
        if two is not None:
            k = two[0]
            second = flex.share(k.parent, k.child, (x - far[0]) * k.axis[0] + (y - far[1]) * k.axis[1])
        return x, y, first, second

    # --- asking -----------------------------------------------------------------------------------------
    def reach(self, bone):
        """px from the line a-b of a bone that its skin reaches at most; 0: it has none."""
        far = self._reach.get(bone, 0.0)
        return far + SPARE if far else 0.0

    def outlines(self, now=True):
        """[[(x, y)]]: all of him, for tests and for looking at it."""
        self.refresh()
        return [loop.room(now, self.look) for _shape, _hangs, loops, _known in self._made.values() for loop in loops]

    def has(self, bone, x, y, ends=None):
        """Whether flesh of this bone lies at (x, y) now, to the cell. ends: papa.flex.joints_of()[bone], if at hand."""
        sheet = self.flesh.look(bone)
        i = sheet.at(*self.flesh.locate(bone, x, y, ends))
        return i >= 0 and self.flesh.bone_at(sheet, i) is bone

    def nearest(self, x, y, among=None):
        """Body.nearest_bone, by the flesh he has now."""
        self.refresh()
        links = None
        top, near = None, None
        for bone in self.body.bones if among is None else among:
            d, t = seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)
            reach = self.reach(bone)
            if not reach or near is not None and d - reach > abs(near[1]):
                continue
            gap = self.surface(bone, x, y)
            if gap is None:
                continue
            if d <= reach:
                if links is None:
                    links = flex.joints_of(self.flesh.spec, self.body)
                if self.has(bone, x, y, links[bone]) and (top is None or (bone.layer, -gap[0]) > (top[0].layer, -top[1])):
                    top = bone, min(gap[0], 0.0), t
            if near is None or abs(gap[0]) < abs(near[1]):
                near = bone, gap[0], t
        return top or near or (None, float("inf"), 0.0)

    def gap(self, bone, x, y, now=True):
        """(px from (x, y) to the skin of this bone, below 0 in him; the unit vector out of him there), or None if it has none.
        In him means anywhere in the piece that the bone is of, so its neighbours count as flesh too."""
        self.refresh()
        return self.surface(bone, x, y, now)

    def within(self, bone, x, y, far):
        """Whether (x, y) is in the flesh of this bone or at most `far` px from its skin."""
        self.refresh()
        reach = self.reach(bone)
        if not reach or seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)[0] - reach > far:
            return False
        return self.surface(bone, x, y)[0] <= far

    def surface(self, bone, x, y, now=True):
        """gap, for who has asked for a refresh and moved nothing since."""
        best = None
        for loop in self._of.get(bone, ()):
            corners, n = loop.near(bone, now, self.look), len(loop.corners)
            side = -1.0 if bone.flip else 1.0
            for i in loop.of[bone]:
                (x0, y0), (x1, y1) = corners[i], corners[(i + 1) % n]
                d, t = seg_dist(x, y, x0, y0, x1, y1)
                if best is None or d < best[0]:
                    length = math.hypot(x1 - x0, y1 - y0) or 1.0
                    best = (d, x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, side * (y1 - y0) / length, side * (x0 - x1) / length, loop)
        if best is None:
            return None
        d, sx, sy, nx, ny, loop = best
        inside = loop.encloses(loop.room(now, self.look), x, y)
        if d > 1e-6:
            nx, ny = ((sx - x) / d, (sy - y) / d) if inside else ((x - sx) / d, (y - sy) / d)
        return -d if inside else d, nx, ny

    def back(self, bone, x, y, ux, uy, now=True):
        """px from (x, y), in the flesh of this bone, against the unit vector (ux, uy) to where that leaves it; 0 outside of it."""
        best = None
        for loop in self._of.get(bone, ()):
            corners = loop.room(now, self.look)
            if not loop.encloses(corners, x, y):
                continue
            x0, y0 = corners[-1]
            for x1, y1 in corners:
                p, q = (x0 - x) * uy - (y0 - y) * ux, (x1 - x) * uy - (y1 - y) * ux        # beside that line
                if (p > 0.0) != (q > 0.0):
                    k = p / (p - q)
                    s = -((x0 + (x1 - x0) * k - x) * ux + (y0 + (y1 - y0) * k - y) * uy)
                    if s >= 0.0 and (best is None or s < best):
                        best = s
                x0, y0 = x1, y1
        return best or 0.0

    def overlap(self, bone, shapes, now=False, dx=0.0, dy=0.0, first=0):
        """(x, y, t, part) of a spot where a part of a thing, from number `first` on, moved by (dx, dy), is in the flesh of
        this bone; None: it is clear of it."""
        self.refresh()
        a, b = bone.a, bone.b
        ax, ay, bx, by = (a.x, a.y, b.x, b.y) if now else (a.px, a.py, b.px, b.py)
        for loop in self._of.get(bone, ()):
            corners, n = loop.near(bone, now, self.look), len(loop.corners)
            for part in range(first, len(shapes)):
                spot = self._meets_part(loop, bone, corners, n, shapes[part], dx, dy)
                if spot is None:
                    x, y = shapes[part][0][0]       # all of it in him, or none
                    x, y = x + dx, y + dy
                    if loop.encloses(loop.room(now, self.look), x, y) and self._nearest(loop, x, y, now) is bone:
                        spot = x, y
                if spot is not None:
                    return spot + (seg_dist(spot[0], spot[1], ax, ay, bx, by)[1], part)
        return None

    @staticmethod
    def _meets_part(loop, bone, corners, n, part, dx, dy):
        """Where the skin of this bone goes through a convex part."""
        faces = part[1]
        for i in loop.of[bone]:
            x0, y0 = corners[i][0] - dx, corners[i][1] - dy
            x1, y1 = corners[(i + 1) % n]
            x1, y1 = x1 - dx, y1 - dy
            low, high = 0.0, 1.0            # the stretch of this edge that is in the part
            for nx, ny, off in faces:
                s0, s1 = nx * x0 + ny * y0 - off, nx * x1 + ny * y1 - off
                if s0 >= 0.0 and s1 >= 0.0:
                    break
                if s0 > 0.0:
                    low = max(low, s0 / (s0 - s1))
                elif s1 > 0.0:
                    high = min(high, s0 / (s0 - s1))
                if low >= high:
                    break
            else:
                k = (low + high) / 2.0
                return x0 + (x1 - x0) * k + dx, y0 + (y1 - y0) * k + dy
        return None

    @staticmethod
    def _nearest(loop, x, y, now):
        """The bone of a loop that a spot in it is of."""
        def off(bone):
            a, b = bone.a, bone.b
            line = (a.x, a.y, b.x, b.y) if now else (a.px, a.py, b.px, b.py)
            return seg_dist(x, y, *line)[0] - bone.width / 2.0
        return min(loop.of, key=off)

    # --- contacts ---------------------------------------------------------------------------------------
    def meet(self, bone, thing):
        """Where a papa.collide.Rigid meets the skin of this bone in this step, from the pose of a step ago on: [(nx, ny, x, y,
        gap, t, part, feature, soon)]. (nx, ny): out of the thing; gap: px along that until they touch, below 0 that they overlap;
        (x, y): the spot of his skin; t: where along the bone; feature: names it from step to step; soon: the share of the step
        until then. What will not be met in
        this step is not told, however near it is."""
        a, b = bone.a, bone.b
        line = (a.px, a.py, b.px - a.px, b.py - a.py)
        moves = (a.x - a.px, a.y - a.py, b.x - a.x - line[2], b.y - a.y - line[3])
        far = (math.hypot(thing.vx, thing.vy) + abs(thing.w) * thing.R + REST
               + math.hypot(moves[0], moves[1]) + math.hypot(moves[2], moves[3]))
        loops = self._of.get(bone, ())
        at = None
        if far < REST + QUIET:                  # what rests on him: as it did a step ago
            at = [thing.px, thing.py, thing.pa * thing.R, bone.flip]
            for loop in loops:
                for p in loop.ends[bone]:
                    at += p.px, p.py
            last = self._last.get((bone, thing))
            if last is not None and _same(last[0], at):
                self._met[bone, thing] = last
                return last[1]
        parts = self._parts(thing)
        left, right, top, bottom = thing.extent()
        found = []
        for loop in loops:
            corners = loop.near(bone, False, self.look)
            x0, x1, y0, y1 = loop.box(bone, self.look)
            x0, x1, y0, y1 = x0 - far, x1 + far, y0 - far, y1 + far
            if x1 < left or x0 > right or y1 < top or y0 > bottom:
                continue
            if not parts:
                found += self._ball(loop, bone, corners, line, moves, thing, far + thing.radius)
                continue
            for part, (shape, box) in enumerate(parts):
                if x1 >= box[0] and x0 <= box[1] and y1 >= box[2] and y0 <= box[3]:
                    found += self._part(loop, bone, corners, box, line, moves, thing, part, shape, far)
        found = _fewer(found)
        if at is not None:
            self._met[bone, thing] = at, found
        return found

    def _parts(self, thing):
        """[(convex part, its (left, right, top, bottom))] of a thing, looked at once a step."""
        kept = self._things.get(thing)
        if kept is None:
            kept = self._things[thing] = []
            for shape in thing.geometry() if thing.parts else ():
                xs, ys = [p[0] for p in shape[0]], [p[1] for p in shape[0]]
                kept.append((shape, (min(xs), max(xs), min(ys), max(ys))))
        return kept

    @staticmethod
    def _along(line, x, y):
        ax, ay, ux, uy = line
        t = ((x - ax) * ux + (y - ay) * uy) / (ux * ux + uy * uy or 1.0)
        return 0.0 if t < 0.0 else 1.0 if t > 1.0 else t

    def _part(self, loop, bone, corners, box, line, moves, thing, part, shape, far):
        """One convex part of a thing, that lies in `box`."""
        points, faces = shape
        cx, cy, vx, vy, w = thing.px, thing.py, thing.vx, thing.vy, thing.w
        mx, my, tx, ty = moves
        n = len(corners)
        mine = loop.of[bone]
        side = -1.0 if bone.flip else 1.0
        wide = max(far, DEEP)
        left, right, top, bottom = box[0] - wide, box[1] + wide, box[2] - wide, box[3] + wide
        found, deep, edges = [], False, []
        # corners of his skin against the faces of the part
        for i in mine:
            x, y = corners[i]
            x1, y1 = corners[i + 1 if i + 1 < n else 0]
            if x < left and x1 < left or x > right and x1 > right or y < top and y1 < top or y > bottom and y1 > bottom:
                continue
            ex, ey = x1 - x, y1 - y
            length = math.hypot(ex, ey)
            if length > 1e-6:
                ex, ey = ex / length, ey / length
                edges.append((x, y, ex, ey, ey * side, -ex * side, length, i))
            if not (left < x < right and top < y < bottom):
                continue
            depth, over = -1e18, 0
            sides = []
            for k, (nx, ny, off) in enumerate(faces):
                s = nx * x + ny * y - off
                if s > depth:
                    if s > far:
                        break
                    depth, over = s, k
                sides.append(s)
            else:
                t = self._along(line, x, y)
                rx, ry = vx - w * (y - cy) - mx - tx * t, vy + w * (x - cx) - my - ty * t       # how the part nears it
                if depth > 0.0:             # does it come into the part in this step, and through which face?
                    into, out, face = 0.0, 1.0, None
                    for k, (nx, ny, off) in enumerate(faces):
                        s, closing = sides[k], nx * rx + ny * ry
                        if s > 0.0:
                            if closing < s:
                                break
                            if s / closing >= into:
                                into, face = s / closing, k
                        elif closing < 0.0 and s / closing < out:
                            out = s / closing
                    else:
                        if into <= out:
                            nx, ny, off = faces[face]
                            found.append((nx, ny, x, y, sides[face], t, part, (part, 0, i), into))
                            continue
                if depth < -DEEP:
                    deep = True
                elif depth <= REST:
                    nx, ny, off = faces[over]
                    x0, y0 = points[over]
                    x1, y1 = points[over + 1 if over + 1 < len(points) else 0]
                    u = (x - x0) * (x1 - x0) + (y - y0) * (y1 - y0)
                    if 0.0 <= u <= (x1 - x0) ** 2 + (y1 - y0) ** 2:
                        found.append((nx, ny, x, y, depth, t, part, (part, 0, i), 0.0))
        # corners of the part against his skin
        left, right, top, bottom = loop.box(bone, self.look)
        left, right, top, bottom = left - far, right + far, top - far, bottom + far
        for j, (x, y) in enumerate(points):
            if x < left or x > right or y < top or y > bottom:
                continue
            t = self._along(line, x, y)
            rx, ry = vx - w * (y - cy) - mx - tx * t, vy + w * (x - cx) - my - ty * t
            soon, best, lies, before = 1.0, None, None, False
            for x0, y0, ex, ey, nx, ny, length, i in edges:
                s = nx * (x - x0) + ny * (y - y0)
                if s > far or s < -DEEP:
                    continue
                u = ex * (x - x0) + ey * (y - y0)
                on = 0.0 <= u <= length
                if on and s >= 0.0:
                    before = True                   # it is outside of him
                if s <= REST:
                    if on:
                        if s >= 0.0:
                            nx, ny = loop.outward(i)
                            found.append((-nx, -ny, x, y, s, t, part, (part, 1, j, i), 0.0))
                        elif lies is None or s > lies[0]:       # in him: the nearest way out
                            lies = s, i
                    continue
                closing = -nx * rx - ny * ry
                if closing >= s and s / closing <= soon and -0.5 <= u + (ex * rx + ey * ry) * s / closing <= length + 0.5:
                    soon, best = s / closing, i
            if best is not None:                    # it comes into him in this step
                nx, ny = loop.outward(best)
                closing = -nx * rx - ny * ry
                if closing > 0.0:
                    found.append((-nx, -ny, x + rx * soon, y + ry * soon, closing * soon, t, part, (part, 1, j, best), soon))
            elif lies is not None:
                s, i = lies
                nx, ny = loop.outward(i)
                found.append((-nx, -ny, x, y, s, t, part, (part, 1, j, i), 0.0))
            elif not deep and not before and loop.encloses(loop.room(False, self.look), x, y):
                deep = True
        if deep:
            hull = _hull([corners[i] for i in mine])
            if hull is not None:
                return [(nx, ny, x, y, s, self._along(line, x, y), part, (part, 2, k), 0.0)
                        for k, (nx, ny, x, y, s) in enumerate(_clip(shape, hull))]
        return found

    def _ball(self, loop, bone, corners, line, moves, thing, far):
        mine = loop.of[bone]
        cx, cy, r = thing.px, thing.py, thing.radius
        mx, my, tx, ty = moves
        n = len(corners)
        side = -1.0 if bone.flip else 1.0
        found = []
        if loop.encloses(loop.room(False, self.look), cx, cy):        # its middle is in him: away from the bone
            t = self._along(line, cx, cy)
            dx, dy = line[0] + line[2] * t - cx, line[1] + line[3] * t - cy
            d = math.hypot(dx, dy)
            nx, ny = (dx / d, dy / d) if d > 1e-6 else (0.0, 1.0)
            return [(nx, ny, cx + nx, cy + ny, -r, t, 0, (0, 2, 0), 0.0)]
        for i in mine:
            x0, y0 = corners[i]
            x1, y1 = corners[i + 1 if i + 1 < n else 0]
            ex, ey = x1 - x0, y1 - y0
            length = math.hypot(ex, ey)
            if length < 1e-6 or (x0 - cx) ** 2 + (y0 - cy) ** 2 > (far + length) ** 2:
                continue
            t = self._along(line, x0, y0)
            rx, ry = thing.vx - mx - tx * t, thing.vy - my - ty * t
            ex, ey = ex / length, ey / length
            nx, ny = ey * side, -ex * side
            s = nx * (cx - x0) + ny * (cy - y0) - r
            if s > -r:                              # the middle of it lies before this edge
                u, closing = ex * (cx - x0) + ey * (cy - y0), -nx * rx - ny * ry
                soon = s / closing if s > REST and closing >= s else 0.0
                if (s <= REST or soon) and 0.0 <= u + (ex * rx + ey * ry) * soon <= length:
                    u += (ex * rx + ey * ry) * soon
                    x, y = x0 + ex * u, y0 + ey * u
                    found.append((-nx, -ny, x, y, s, self._along(line, x, y), 0, (0, 1, i), soon))
            dx, dy = x0 - cx, y0 - cy
            d = math.hypot(dx, dy)
            if d - r <= REST:
                if d > 1e-6:
                    found.append((dx / d, dy / d, x0, y0, d - r, t, 0, (0, 0, i), 0.0))
                continue
            rr, along = rx * rx + ry * ry, dx * rx + dy * ry
            root = along * along - rr * (d * d - r * r)
            if along <= 0.0 or root <= 0.0:
                continue
            soon = (along - math.sqrt(root)) / rr
            if soon <= 1.0:
                nx, ny = (dx - rx * soon) / r, (dy - ry * soon) / r
                found.append((nx, ny, x0, y0, (nx * rx + ny * ry) * soon, t, 0, (0, 0, i), soon))
        return found


def _clip(part, hull):
    """Two convex shapes that overlap: [(nx, ny, x, y, gap)], the normal out of the first, the shortest way to part them."""
    best = None
    for one, other, turned in ((part, hull, 1.0), (hull, part, -1.0)):
        for k, (nx, ny, off) in enumerate(one[1]):
            s = min([nx * x + ny * y for x, y in other[0]]) - off
            if best is None or s > best[0] + 0.1:
                best = s, k, one, other, turned
    s, k, one, other, turned = best
    if s > 0.0:
        return []
    nx, ny, off = one[1][k]
    inside = sorted((nx * x + ny * y - off, x, y) for x, y in other[0])
    lowest = [c for c in inside if c[0] <= min(0.0, inside[0][0] + BESIDE)]
    beside = sorted(lowest, key=lambda c: c[2] * nx - c[1] * ny)
    ends = [beside[0]] if len(beside) < 2 else [beside[0], beside[-1]]
    return [(nx * turned, ny * turned, x, y, d) for d, x, y in ends]
