"""What takes flesh away: blades, bullets, blasts and fire, on the cells of papa.flesh.

Pure simulation (no Ren'Py). Every hit here knows where it met him and which way it goes, and spends itself on the
cells it reaches: nothing is spent on what is gone, and nothing is left to luck. What a level lets a cell lose is
flesh.floors. Whether what is left still hangs together is papa.sever's.

    slit(...)     a blow with an edge: one cell wide, as deep as it is good for (reach: how deep that is, without doing it)
    part(...)     a blade in him went on: the cells that papa.blades says it has cut, on a line(...) through his sheet
    channel(...)  a bullet, pellet or splinter along its whole way through him
    swell(...)    what shot leaves in one place beyond what it can take bursts what is around it
    burst(...)    a blast: it eats the side of him that faces it, less with distance
    crush(...)    a blow of something heavy and fast, many times more than the bone under it takes: what is there goes
    dissolve(...) acid: it eats him from the outside in, everywhere at once
    scorch(...)   a flame: it chars him from the outside in (smoulder: all of a part is alight, down to the bone)

Room px and unit directions go in.
"""
import collections
import functools
import math
import random

from papa.flesh import BONY, CELL, CODES, LETTERS, Flesh, depths

# --- blades: px of flesh ----------------------------------------------------------------------------------
BONE_PX = 13.0              # what a cell of bone costs a blade; a cell of flesh costs its CELL px
THICK, THICK_MOST = 22.0, 2.5       # px: what is thicker is so toward us as well, so it costs a blade as many times more; at most
HEFT = 2.5                  # the mass that a blade needs for that: a lighter one has as much more to do in bone, not in flesh
THINNER = {CODES[c]: x for c, x in {"r": 0.3, "v": 0.6, "m": 0.7, "k": 0.5}.items()}
# ... ribs, spine, hands and feet, of that; and his skull, which is a shell drawn far thicker than it is
SPLITS = 0.6                # ... and the heaviest needs no less than so much of that
STAB = 0.45                 # of its thickness a cell loses to a point going through it ...
STAB_OPEN = 2               # ... but so many cells at the skin are opened
FINDS = 3                   # cells beside it: a blade falls into a cut that is there already
IN_CUT = 2.0                # cells deeper than the skin around it at which flesh is the end of a cut
SKIN = CODES["s"]
GAP = 6                     # cells of nothing: beyond that the blade is out of him
SLICED = 0.06               # px of flesh a px^2 is worth that a blade in him lays open sideways: the slit is thin

Line = collections.namedtuple("Line", "cx cy dx dy start thick")
Line.__doc__ = """The way of a blade through a sheet: from the place (cx, cy) along the unit vector (dx, dy), both in cells; start: cells
from there to his skin, below 0 if it is in him already; thick: how much more it takes than a thin part."""

Cut = collections.namedtuple("Cut", "depth through left cells into")
Cut.__doc__ = """depth: px it goes in; through: it comes out at the other side; left: share of what it was good for that
it has then; cells: [cell] on its way. What it cannot get all the way through, a cell of bone say, it leaves whole;
into: (that cell, share of what it costs that was left for it), or None: a chain wears it down by that."""

# --- bullets ----------------------------------------------------------------------------------------------
Shape = collections.namedtuple("Shape", "entry inside loss exit bone fades gives", defaults=(1.0, 1.0))
Shape.__doc__ = """What a bullet tears at full force: entry, exit: px to each side that are gone where it goes in and comes
out; inside: px to each side of its way that lose `loss` of their thickness; bone: share of a bone it meets that breaks; fades: how
much faster than its force what it tears gets less: light shot soon only drills; gives: how many times what a bullet
that goes on out of him leaves in there as pressure: all shot that arrives together stops in him."""
BULLETS = {
    "pistol": Shape(1.5, 2.0, 0.30, 2.5, 0.55),
    "smg": Shape(1.5, 2.0, 0.25, 2.0, 0.40),
    "shotgun": Shape(2.0, 3.0, 0.42, 2.0, 0.40, 3.0, 2.0),        # one pellet: near him nine of them go the same way
    "sniper": Shape(2.0, 2.5, 0.45, 5.0, 1.00, 1.0, 0.3),       # it goes on out of him, and takes most of its force along
}
SPLINTER = Shape(1.5, 1.0, 0.20, 0.0, 0.15)
NOTCH = 2                   # cells deep the entry is open
# What bullets leave along their way in one moment adds up. More than the cells there can take bursts what is beside it.
HOLDS = 34.0                # points that a cell's length of their way takes before that; a pistol alone stays under it
BESIDE = 6                  # cells across which what they leave counts as one
BURSTS = {"n": 1.25, "k": 0.95, "j": 0.9}     # cells to each side for the root of each point more: a closed skull passes it all on,
BURSTS_SOFT = 0.18           # flesh gives way and closes again
BURST_MOST = 15.0           # cells
FAR_SIDE = 0.35             # of that, how much further along their way: the far side gives

# --- far too much of it ------------------------------------------------------------------------------------
# A cell that is destroyed this many times over is not torn off but bursts to mist (papa.sever, papa.effects.Mist).
MIST = 3.0
BURSTS_AT = ("max",)        # the levels that show it
BULLETS_BURST = 18.0        # points of all bullets that meet one part of him in a frame, for each time over
BLAST_BURSTS = 60.0         # points of a blast at his skin, likewise
CRUSHES = 6.0               # a blow so many times what the whole bone takes goes on into him, and counts as once over
CRUSHED = {"head": (3.0, 44.0), "torso_upper": (0.5, 14.0), "torso_lower": (0.5, 14.0)}
CRUSHED_LIMB = (0.9, 44.0)  # cells deep that go for each time more than that, and at most: his trunk is thick and gives
CRUSH_WIDENS = 0.3          # cells wider to each side, per cell deep
CRUSH_FINDS = 14.0          # cells from where it is that his skin is, at most: the blow that crushes has moved him already

# --- blasts -----------------------------------------------------------------------------------------------
TEARS_FROM, TEARS = 40.0, 0.55      # points of a blast (items.Blast.at) that flesh takes whole; px it tears off: the rest to this power
FLAYS, FLAYED = 0.5, 0.65   # behind what it tears off, so much of that depth again is laid open: loses this share
RAGGED = 0.35               # the edge of a torn wound varies by this share of its depth
BONE_BLAST = 2.0            # cells of flesh a cell of bone is worth to it
BLAST_LEAST = 1.0           # px: a blast that would tear off less does not

# --- fire -------------------------------------------------------------------------------------------------
CHAR = 0.055                # of a cell at the skin that a point of fire chars
CHAR_DEEP = 1.6             # cells deeper that it does a third of that
FLAME_WIDE = 9.0            # cells to each side
SMOULDER = 0.014            # the same, where all of a part is alight ...
SMOULDER_FACE = 0.45        # ... and of that, on the side he shows us; the rest eats in from his edges
BONE_BURNS = 0.06           # of what fire takes of flesh it takes of bone
BARED = 0.4                 # how black a bone is that the fire has laid bare
SINEW, SINEW_KEPT = 0.6, 0.25       # what lies deeper than this share of the middle of him there dries out but holds: so much of it stays
ASH = 0.06                  # of a cell: burnt down to this it falls to ash, at the next crumble
BURNS_AWAY = 0.35           # of a cell that is charred through, what goes on burning takes

# --- acid -------------------------------------------------------------------------------------------------
ACID_DEEP, ACID_PATCHY = 2, 0.8     # cells behind the edge that it wets, and the share of them that show it
BONE_RESISTS = 0.35         # of what acid does to flesh it does to bone

_FIRE_FLOORS = {}           # (SheetMap, level) -> _fire_floors

_noise = random.Random(5)
NOISE = [_noise.random() for _ in range(4099)]      # the same roughness for every body: no luck in a hit


# --- blades -----------------------------------------------------------------------------------------------
def _enter(sheet, cx, cy, dx, dy, back=24.0):
    """The step along (dx, dy) from (cx, cy) at which his skin is met, or None. In him: back out first."""
    s = 0.0
    if sheet.at(cx, cy) >= 0:
        while s > -back and (sheet.at(cx + dx * (s - 0.5), cy + dy * (s - 0.5)) >= 0
                             or sheet.at(cx + dx * (s - 1.5), cy + dy * (s - 1.5)) >= 0):
            s -= 0.5
        return s
    return sheet.meets(cx, cy, dx, dy)


def _thick(sheet, cx, cy, dx, dy):
    """How much more than a thin part it costs a blade that goes along this line: by his thickness there, whole."""
    n = 0
    for way in (1.0, -1.0):
        s, last = 0.0 if way > 0.0 else 1.0, 0.0
        while s - last <= GAP:
            x, y = int(cx + dx * s * way), int(cy + dy * s * way)
            if 0 <= x < sheet.w and 0 <= y < sheet.h and sheet.owner[y * sheet.w + x]:
                n, last = n + 1, s
            s += 1.0
    return min(THICK_MOST, max(1.0, n * CELL / THICK))


def costs(sheet, i, mass=HEFT):
    """What cell i costs an edge, in px of flesh; mass: of the blade."""
    cost = sheet.flesh[i] * CELL
    tissue = sheet.map.tissue[i]
    if tissue in BONY:
        cost += sheet.bone[i] * (BONE_PX * THINNER.get(tissue, 1.0) * max(SPLITS, HEFT / mass) - CELL)
    return cost


def _march(sheet, cx, cy, dx, dy, px, mass):
    """The Cut of a blade that starts at the skin at (cx, cy) and is good for `px` of flesh."""
    left, s, last, cells, seen, through, into = px, 0.0, 0.0, [], set(), False, None
    thick = _thick(sheet, cx, cy, dx, dy)
    while True:
        i = sheet.at(cx + dx * s, cy + dy * s)
        if i < 0:
            if s - last > GAP:
                through = True
                break
        elif i not in seen:
            seen.add(i)
            cost = costs(sheet, i, mass) * thick
            if cost > left:
                last, into, left = s, (i, left / cost), 0.0
                break
            left -= cost
            last = s
            cells.append(i)
        s += 0.5
    return Cut(last * CELL, through, max(0.0, left / px), cells, into)


def _finds(sheet, cx, cy, dx, dy):
    """(cells beside it, steps to his flesh, steps to the skin around it) of the line that an edge really goes along: its own,
    unless there is a cut beside it: flesh that starts deeper than the skin around it. None if it misses him."""
    ways = [(o, _enter(sheet, cx - dy * o, cy + dx * o, dx, dy)) for o in range(-FINDS, FINDS + 1)]
    ways = [(o, s) for o, s in ways if s is not None]
    if not ways:
        return None
    skin = sorted(s for _o, s in ways)[len(ways) // 3]
    o, s = max(ways, key=lambda w: (max(0.0, w[1] - skin - IN_CUT), -abs(w[0])))
    return o, s, skin


def reach(flesh, bone, x, y, ux, uy, px, mass=HEFT):
    """The Cut that a blade good for `px` of flesh would make, meeting him at (x, y) of the room and going along the unit
    vector (ux, uy); None if it misses his flesh. mass: of the blade. In a cut that is there already it goes on from its end."""
    sheet = flesh.look(bone)
    cx, cy, dx, dy = flesh.way(bone, x, y, ux, uy)
    found = _finds(sheet, cx, cy, dx, dy)
    if found is None:
        return None
    o, s, skin = found
    cut = _march(sheet, cx - dy * o + dx * s, cy + dx * o + dy * s, dx, dy, px, mass)
    return cut._replace(depth=cut.depth + max(0.0, s - skin) * CELL)


def line(flesh, bone, x, y, ux, uy, edge):
    """The Line of a blade that is at (x, y) of the room and goes along the unit vector (ux, uy), with its edge or its point;
    None if it misses his flesh."""
    sheet = flesh.look(bone)
    cx, cy, dx, dy = flesh.way(bone, x, y, ux, uy)
    found = _finds(sheet, cx, cy, dx, dy) if edge else (0, _enter(sheet, cx, cy, dx, dy), None)
    if found is None or found[1] is None:
        return None
    o, s, _skin = found
    cx, cy = cx - dy * o, cy + dx * o
    return Line(cx, cy, dx, dy, s, _thick(sheet, cx + dx * s, cy + dy * s, dx, dy))


def along(sheet, line, first, last, beside=0.0):
    """[(px along it, cell or -1)] for each px of a Line after `first` up to `last`; beside: cells to the side of it."""
    cx, cy = line.cx - line.dy * beside, line.cy + line.dx * beside
    return [(float(n), sheet.at(cx + line.dx * n / CELL, cy + line.dy * n / CELL))
            for n in range(int(math.floor(first)) + 1, int(math.floor(last)) + 1)]


def ends(sheet, line, at):
    """Whether there is nothing of him before the spot `at` px along a Line."""
    return all(i < 0 for _at, i in along(sheet, line, at - 1.0, at + GAP * CELL))


def part(flesh, bone, cells, edge, level):
    """A blade in him has cut these cells of his: with its edge nothing is left of them, with its point his skin is open
    where it goes in and comes out, and there is a slit between."""
    sheet = flesh.look(bone)
    floors = flesh.floors(sheet, level)
    for i in cells:
        if sheet.map.tissue[i] in BONY:
            sheet.bone[i] = 0.0 if edge else sheet.bone[i] * (1.0 - STAB)
        sheet.take(i, 1.0 if edge or sheet.map.tissue[i] == SKIN or sheet.outermost(i) else STAB, floors)
    flesh.changed(sheet)


def severs(flesh, bone, cut, level):
    """Whether this Cut may go clean through him here: it comes out again, and the level keeps nothing on its way."""
    if cut is None or not cut.through:
        return False
    floors = flesh.floors(flesh.sheet(bone.name), level)
    return not any(floors[i] for i in cut.cells)


def slit(flesh, bone, x, y, ux, uy, px, wide, level, mass=HEFT, grinds=False):
    """A blade cuts him, as reach says. wide: its edge goes across all of his thickness, so the cells are gone; else it is a
    point, and only where it went in is he open. Returns the Cut, or None."""
    cut = reach(flesh, bone, x, y, ux, uy, px, mass)
    if cut is not None and (cut.cells or grinds and cut.into):
        sheet = flesh.look(bone)
        floors = flesh.floors(sheet, level)
        for n, i in enumerate(cut.cells):
            if sheet.map.tissue[i] in BONY:
                sheet.bone[i] = 0.0 if wide else sheet.bone[i] * (1.0 - STAB)
            sheet.take(i, 1.0 if wide or n < STAB_OPEN else STAB, floors)
        if grinds and cut.into:
            i, share = cut.into
            sheet.bone[i] = max(0.0, sheet.bone[i] - share)
            sheet.take(i, share, floors)
        flesh.changed(sheet)
    return cut


# --- bullets ----------------------------------------------------------------------------------------------
def channel(flesh, met, x0, y0, x1, y1, shape, power, out, level, points=0.0):
    """A bullet of this Shape goes along the segment (x0, y0) .. (x1, y1) of the room. met: [(bone, s, end)]: the parts of
    him in its way and the fractions of the segment at which it is in them. power(s): the share of its force left at
    fraction s, of `points` of damage. out: whether it comes out of him again. Each part of him is torn in its own sheet."""
    for bone, s0, _s1 in met:
        flesh.struck[bone.name] = flesh.struck.get(bone.name, 0.0) + points * max(0.0, power(s0)) / BULLETS_BURST
    points *= shape.gives
    passed = {}                     # sheet -> px of its way whose share it has left there: two bones there may both be met
    done = {}                       # sheet -> cells torn already: two bones of a sheet share the skin at their joint
    way = math.hypot(x1 - x0, y1 - y0) or 1.0
    ux, uy = (x1 - x0) / way, (y1 - y0) / way
    for k, (bone, s0, s1) in enumerate(met):
        sheet = flesh.look(bone)
        floors = flesh.floors(sheet, level)
        a, b = s0 * way - 3.0 * CELL, s1 * way + 3.0 * CELL
        (cx, cy), (ex, ey) = (flesh.locate(bone, x0 + ux * s, y0 + uy * s) for s in (a, b))
        long = math.hypot(ex - cx, ey - cy) or 1.0
        dx, dy = (ex - cx) / long, (ey - cy) / long
        gone = done.setdefault(sheet, set())
        line = []                   # (step, cell), once each
        just = {i for i, _piece in sheet.lost}      # what went in this moment takes its part of the next bullet's force
        load = flesh.load.setdefault(sheet, {})
        for n in range(int(long * 2.0) + 1):
            x, y = cx + dx * n / 2.0, cy + dy * n / 2.0
            i, s = sheet.at(x, y), a + (b - a) * n / 2.0 / long
            if points and s > passed.get(sheet, a - 1.0) and (i >= 0 or sheet.spot(x, y) in just):
                spot = load.setdefault((int(x) // 2, int(y) // 2), [0.0, 0.0, 0.0])
                more = points * max(0.0, power(min(1.0, max(0.0, s / way)))) / 2.0
                spot[0], spot[1], spot[2] = spot[0] + more, spot[1] + more * dx, spot[2] + more * dy
            if i >= 0 and i not in gone and (not line or line[-1][1] != i):
                line.append((n / 2.0, i))
        passed[sheet] = max(b, passed.get(sheet, b))
        if not line:
            continue
        first, last = line[0][0], line[-1][0]
        leaves = (out or k < len(met) - 1) and not sheet.open[line[-1][1]]       # through a hole that is there it does no more
        enters = not sheet.open[line[0][1]]
        want = {}
        wide = max(shape.entry, shape.inside, shape.exit) / CELL
        for s, _i in line:
            force = max(0.0, min(1.0, power(min(1.0, max(0.0, (a + (b - a) * s / long) / way)))))
            tearing = force ** shape.fades
            tears = [(shape.inside / CELL, shape.loss * tearing)]
            if enters and s - first < NOTCH:
                tears.append((shape.entry / CELL, 1.0))
            if leaves and shape.exit:       # torn open like a funnel
                cone = shape.exit * tearing / CELL
                back = last - s
                if back <= cone * 1.5 + 1.0:
                    tears.append((max(0.5, cone * (1.0 - back / (cone * 1.5 + 1.0))), 1.0))
            for o in range(-int(wide + 1), int(wide + 1) + 1):
                i = sheet.at(cx + dx * s - dy * o, cy + dy * s + dx * o)
                if i < 0 or i in gone:
                    continue
                for r, loss in tears:
                    if abs(o) <= r - 0.5 * (NOISE[i % 4099] if r > 1.5 else 0.0) and loss > want.get(i, (0.0, 0.0))[0]:
                        want[i] = (loss, force)
        for i, (loss, force) in want.items():
            if sheet.bone[i]:
                sheet.bone[i] = max(0.0, sheet.bone[i] - shape.bone * force)
                if loss < 1.0:
                    loss *= 0.6
            sheet.take(i, loss, floors)
        gone.update(want)
        flesh.changed(sheet)


def swell(flesh, level):
    """Once per frame: what all bullets since the last time left in him, where that is more than the cells on their way can
    take. It goes on to the sides. Returns whether anything burst."""
    loads, flesh.load, burst = flesh.load, {}, False
    for sheet, load in loads.items():
        w, tissue, hot = sheet.w, sheet.map.tissue, []
        for (x, y) in load:
            near = [load[k] for k in ((x + i, y + j) for i in (-1, 0, 1) for j in (-1, 0, 1)) if k in load]
            much = sum(n[0] for n in near) / BESIDE
            if much > HOLDS:
                dx, dy = sum(n[1] for n in near), sum(n[2] for n in near)
                n = math.hypot(dx, dy) or 1.0
                cx, cy = 2.0 * x + 1.0, 2.0 * y + 1.0
                gives = BURSTS.get(LETTERS.get(tissue[max(0, sheet.spot(cx, cy))]), BURSTS_SOFT)
                r = min(BURST_MOST, gives * math.sqrt(much - HOLDS))
                hot.append((r, cx + dx / n * r * FAR_SIDE, cy + dy / n * r * FAR_SIDE))
        if not hot:
            continue
        done, floors = [], flesh.floors(sheet, level)
        for r, cx, cy in sorted(hot, reverse=True):
            if r < 1.5 or any(math.hypot(cx - x, cy - y) + r * 0.7 < q for q, x, y in done):
                continue                    # too little, or as good as in a greater one
            done.append((r, cx, cy))
            for j in range(max(0, int(cy - 2.0 * r)), min(sheet.h, int(cy + 2.0 * r) + 2)):
                for i in range(max(0, int(cx - 2.0 * r)), min(w, int(cx + 2.0 * r) + 2)):
                    k = j * w + i
                    if sheet.live[k]:
                        far = math.hypot(i + 0.5 - cx, j + 0.5 - cy) / r
                        if far <= 1.0 - RAGGED * NOISE[k % 4099]:
                            sheet.take(k, 1.0, floors)
                        elif sheet.bone[k] and far < 2.0:
                            flesh.wears(sheet, k, 1.0 / max(1.0, far))      # what holds beside it is cracked
        if done:
            burst = True
            flesh.changed(sheet)
    return burst


# --- blasts -----------------------------------------------------------------------------------------------
def _tears(points):
    return max(0.0, points - TEARS_FROM) ** TEARS


def burst(flesh, body, x, y, points, level):
    """A blast at (x, y) of the room; points(px away): what it does there. Every bit of his outline that sees it is eaten away
    as deep as it is strong there, and laid open behind that. Returns [what is left to do]: one call per sheet of him, the
    nearest first. All of it at once would be a frame that stalls; the flash is longer than the few frames it takes."""
    reached = {}
    for bone in body.bones:
        far = flesh.near(bone, x, y)
        if _tears(points(far)) >= BLAST_LEAST:
            reached.setdefault(flesh.sheet(bone.name), []).append((far, bone, flesh.locate(bone, x, y)))
    return [functools.partial(_eat, flesh, body, sheet, met, points, level)
            for sheet, met in sorted(reached.items(), key=lambda r: min(m[0] for m in r[1]))]


def _eat(flesh, body, sheet, met, points, level):
    for _far, bone, (cx, cy) in met:
        if bone not in body.bones:
            continue
        flesh.look(bone)
        w, live, sees, was = sheet.w, sheet.live, sheet.sees, sheet.bone
        cells = [(math.hypot(i % w + 0.5 - cx, i // w + 0.5 - cy), i) for i in flesh.cells(bone) if live[i] == sees]
        if not cells:
            continue
        # rays from the blast, a cell apart where he is nearest to it
        per = max(8.0, min(cells)[0])
        rays = {}
        for far, i in cells:
            rays.setdefault(int(math.atan2(i // w + 0.5 - cy, i % w + 0.5 - cx) * per), []).append((far, i))
        want, heat, force = {}, [], {}
        for number, ray in rays.items():
            ray.sort()
            first, i = ray[0]
            if first > 1.5:             # behind something else of him it does not reach
                k = 1.0 - 1.5 / first
                if sheet.at(cx + (i % w + 0.5 - cx) * k, cy + (i // w + 0.5 - cy) * k) >= 0:
                    continue
            deep = _tears(points(first * CELL)) / CELL * (1.0 + RAGGED * (2.0 * NOISE[(number * 7) % 4099] - 1.0))
            if deep * CELL < BLAST_LEAST:
                continue
            raw, last, whole = -FLAYS * deep, first - 1.0, deep
            times = points(first * CELL) / BLAST_BURSTS
            for far, i in ray:
                if far - last > 2.5:    # the other side of a gap
                    break
                deep -= (far - last) * (1.0 + (BONE_BLAST - 1.0) * was[i])
                last = far
                if deep < raw:          # the heat of it reaches a little further than its force
                    heat.append(i)
                    break
                force[i] = times * max(0.0, deep) / whole
                want[i] = 1.0 if deep >= -0.5 else min(1.0, FLAYED * (0.7 + 0.6 * NOISE[i % 4099]))
        floors = flesh.floors(sheet, level)
        for i, share in want.items():
            sheet.take(i, share, floors, force[i])
            sheet.char[i] = min(1.0, sheet.char[i] + 0.35)
        for i in heat:
            sheet.char[i] = min(1.0, sheet.char[i] + 0.2)
        if want:
            flesh.changed(sheet)


# --- weight -----------------------------------------------------------------------------------------------
def opens(bone, past):
    """What `over` (crush) a blow is worth that would dent this bone's part `past` px more than it gives: it bursts that deep."""
    return CRUSHES + past / CELL / CRUSHED.get(bone.name, CRUSHED_LIMB)[0] if past >= CELL / 2.0 else 0.0


def crush(flesh, bone, x, y, ux, uy, width, over, level):
    """Something `width` px wide met him at (x, y) of the room, going along (ux, uy), with `over` times what the whole bone
    there takes: what lies in its way is destroyed as deep as that is worth. Returns the share of the blow left over."""
    if level not in BURSTS_AT or over <= CRUSHES:
        return 0.0
    sheet = flesh.look(bone)
    cx, cy, dx, dy = flesh.way(bone, x, y, ux, uy)
    half, w, floors = width / CELL / 2.0, sheet.w, flesh.floors(sheet, level)
    # as he was before the same blow dented him: (how deep, how far beside it, cell)
    way = [((i % w + 0.5 - cx) * dx + (i // w + 0.5 - cy) * dy, abs((i // w + 0.5 - cy) * dx - (i % w + 0.5 - cx) * dy), i)
           for i, piece in enumerate(sheet.live) if piece == sheet.sees]
    first = min([d for d, o, _i in way if o <= half and d > -CRUSH_FINDS], default=None)
    if first is None:
        return 0.0
    each, most = CRUSHED.get(bone.name, CRUSHED_LIMB)
    deep = min(most, each * (over - CRUSHES))
    for d, o, i in way:
        d -= first
        if 0.0 <= d <= deep * (1.0 - 0.5 * RAGGED * NOISE[i % 4099]) and o <= half + CRUSH_WIDENS * d:
            sheet.take(i, 1.0, floors, over / CRUSHES * (1.0 - 0.5 * d / max(1.0, deep)))
    flesh.changed(sheet)
    return 1.0 - CRUSHES / over


# --- acid -------------------------------------------------------------------------------------------------
def dissolve(flesh, sheet, share, level):
    """Acid all over him eats about `share` of the thickness of the cells at his edge, wherever that is by now, and wets
    those behind them. Returns the cells that are open under it: it does not let them bleed."""
    live, w, n, acid, floors = sheet.live, sheet.w, len(sheet.live), sheet.acid, flesh.floors(sheet, level)
    edge = [i for i, k in enumerate(live) if k == 1 and sheet.edge(i)]
    wetted, last = set(edge), edge
    for _ in range(ACID_DEEP):
        last = [k for i in last for k in (i - 1, i + 1, i - w, i + w) if 0 <= k < n and live[k] == 1 and k not in wetted]
        wetted.update(last)
    for i in wetted:
        if NOISE[(i * 7) % 4099] < ACID_PATCHY:
            acid[i] = 1
    for i in edge:
        sheet.take(i, share * (BONE_RESISTS if sheet.bone[i] else 1.0) * (0.4 + 1.2 * NOISE[i % 4099]), floors)
    flesh.changed(sheet)
    return [i for i in wetted if sheet.open[i]]


# --- fire -------------------------------------------------------------------------------------------------
def prepare(flesh, level):
    """Works out now what fire needs to know of him: the first time takes longer than a frame has."""
    for sheet in flesh.sheets:
        _fire_floors(flesh, sheet, level)


def smoulder(flesh, bone, points, level):
    """All of this bone's skin is alight: it chars, then what is under it burns away, until the bone lies bare. Returns the
    cells of it that are open: fire shuts what it opens."""
    sheet = flesh.look(bone)
    floors, burns = _fire_floors(flesh, sheet, level), level != "minimal"
    char, live = sheet.char, sheet.live
    for i in flesh.cells(bone):
        if live[i] != sheet.sees:
            continue
        here = points * SMOULDER * (1.0 if sheet.edge(i) else SMOULDER_FACE) * (0.4 + 1.2 * NOISE[i % 4099])
        if sheet.open[i] and sheet.bone[i]:
            char[i] = max(BARED, char[i] - here * 3.0) if burns else char[i]
            sheet.take(i, here * BONE_BURNS, floors)
        elif char[i] < 1.0:
            char[i] = min(1.0, char[i] + here)
        elif burns:
            sheet.take(i, here, floors)
    sheet.wounded += 1
    sheet.version += 1
    return [i for i in flesh.cells(bone) if sheet.open[i]]


def crumble(flesh, sheet, level):
    """What fire has burnt down to ash falls off him. Returns the cells that lie open."""
    floors, thick, live = flesh.floors(sheet, level), sheet.flesh, sheet.live
    ash = [i for i, k in enumerate(live) if k and thick[i] <= ASH and not floors[i] and sheet.char[i] > 0.0]
    if ash:
        for i in ash:
            sheet.take(i, 1.0, floors)
        flesh.changed(sheet)
    return [i for i, k in enumerate(sheet.open) if k] if ash else []


def _fire_floors(flesh, sheet, level):
    """What fire leaves of each cell: what the level keeps, ash until that crumbles, and the core that holds a part on."""
    key = (sheet.map, level)
    if key not in _FIRE_FLOORS:
        deep = depths(sheet.map)
        core = bytearray(len(deep))
        for name in sheet.map.bones:
            for _t, cells, _b in flesh.bands(name):
                most = max(deep[i] for i in cells)
                for i in cells:
                    core[i] = core[i] or deep[i] >= SINEW * most
        _FIRE_FLOORS[key] = [max(f, SINEW_KEPT if c else ASH) for f, c in zip(flesh.floors(sheet, level), core)]
    return _FIRE_FLOORS[key]


def scorch(flesh, bone, x, y, ux, uy, points, level):
    """A flame of `points` meets him at (x, y) of the room, blowing along (ux, uy): the skin there chars, then what is under
    it, and what is charred through goes on burning until it is gone."""
    sheet = flesh.look(bone)
    cx, cy, dx, dy = flesh.way(bone, x, y, ux, uy)
    face = Flesh.face(sheet, cx, cy, dx, dy, FLAME_WIDE, math.hypot(sheet.w, sheet.h))      # his skin, however far back
    if face is None:
        return
    cx, cy, _first, columns = face
    floors, burns = flesh.floors(sheet, level), level != "minimal"
    for o, s in columns:
        heat = points * CHAR * max(0.0, 1.0 - (abs(o) / (FLAME_WIDE + 1.0)) ** 2)
        for d in range(9):
            i = sheet.at(cx - dy * o + dx * (s + d), cy + dx * o + dy * (s + d))
            if i < 0:
                continue
            here = heat * math.exp(-d / CHAR_DEEP) * (0.7 + 0.6 * NOISE[i % 4099])
            if here < 0.002:
                break
            if sheet.char[i] >= 1.0 and burns:
                if sheet.bone[i]:
                    here *= 0.3
                sheet.take(i, here * BURNS_AWAY, floors)
            else:
                sheet.char[i] = min(1.0, sheet.char[i] + here)
    flesh.changed(sheet)
