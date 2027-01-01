"""What is left of him, turned into bodies: where a bone gives, what hangs, what comes off, what falls as bits.

Pure simulation (no Ren'Py). papa.wounds takes cells away; settle() then looks at every sheet that lost some and makes the
ragdoll agree with them. So there is one way to lose a part, whatever did it and wherever on it:

    his bone is gone in a row of cells, flesh is left     it bends there (papa.cutting.loosen)
    nothing joins the two sides any more                  it comes off there: papa.cutting.split, at a joint Body.detach
    nothing is left beyond a row                          the bones there go (Body.drop)
    cells that hold on to nothing                         fall as bits

A part that came off is a piece: its bones share a number (Bone.piece) and so do its cells (Sheet.live), and it can be
taken apart further the same way. Limbs hang on the trunk by their own cells, not by those of the trunk beside them.
"""
import collections
import itertools
import operator

from papa import cutting, flesh as fl
from papa.flesh import CELL
from papa.wounds import BURSTS_AT, MIST

LEAST = 8.0                 # px of bone: a cut nearer to a joint than this is at the joint
TAIL = 10.0                 # px of a bone's end that may be gone without the bone getting shorter
BONE_OUT = 0.12             # share of a bone left in a row: less does not hold
BITS_PER, BITS_MOST = 0.35, 80      # bits seen per cell that went, and at most from one hit
MIST_BITS = 0.8             # of these, for a cell that went as mist
BURSTS_FROM = 24            # cells of one bone gone at once: they burst, whatever did it, if not many times over
LONG = ("upper_arm", "forearm", "thigh", "shin")
_BANDS = {}                 # (SheetMap, bone name) -> [(t, what picks the cells there)]

Lost = collections.namedtuple("Lost", "stump t part names")
Lost.__doc__ = """stump: the Bone he keeps, cut at fraction t of it; part: the Bone that starts the piece that came off,
None if nothing is left of it; names: of all the bones that went."""

Went = collections.namedtuple("Went", "name cell piece over")
Went.__doc__ = """A cell that was destroyed: of which bone and piece it was, and how many times over it was hit."""


def settle(body, level, broke):
    """Make body agree with its cells, which this level keeps from being lost altogether where it says so. broke(bone, t) is
    called for every bone that gave. Returns ([Lost], [Went]: a sample of the cells that went, for the eye, [Went]: every cell
    that went as mist)."""
    lost, bits, mist = [], [], []
    todo = [s for s in body.flesh.sheets if s.torn]
    while todo:
        sheet = todo.pop(0)
        sheet.torn = False
        names, floors = set(sheet.map.bones), body.flesh.floors(sheet, level)
        for piece in sorted({b.piece for b in body.bones if b.name in names}):
            found = _part(body, sheet, names, piece, floors)
            while found is not None:
                lost.append(found)
                found = _part(body, sheet, names, piece, floors)
        for bone in [b for b in body.bones if b.name in names and fl.flex.part(b.name) in LONG]:
            _bend(body, sheet, bone, broke)
        for out, new in zip((bits, mist), _bits(body, sheet, names, floors, level)):
            out += new
        sheet.version += 1
        if sheet.torn:                  # what came off may be in pieces itself
            todo.append(sheet)
    return lost, bits, mist


def _chains(body, names, piece):
    """[[Bone]]: the bones of a piece in this sheet, each chain from its root outward. The trunk's upper half is the root of
    two: neck and head, and the belly."""
    mine = [b for b in body.bones if b.name in names and b.piece == piece]
    tops = [b for b in mine if b.parent not in mine]
    if tops and tops[0].name == "torso_upper":
        tops = [b for b in mine if b.parent is tops[0]]
    chains = []
    for top in tops:
        chain = [top]
        while True:
            child = next((b for b in mine if b.parent is chain[-1]), None)
            if child is None:
                break
            chain.append(child)
        chains.append(chain)
    return chains


def _owners(sheet, piece):
    """(per cell the number of its group, from 1 for the largest, 0 for a cell that is not of this piece; [Part])."""
    found = fl.parts(sheet, piece)
    group, w = bytearray(len(sheet.live)), sheet.w
    for k, part in enumerate(found, 1):
        for row, a, b in part.runs:
            group[row * w + a:row * w + b] = bytes((min(k, 255),)) * (b - a)
    return group, found


def _along(body, sheet, chain, group):
    """[(bone, fraction of the whole bone, group of most of the cells there or None)] along a chain."""
    out = []
    for bone in chain:
        t0, t1 = bone.span
        key = (sheet.map, bone.name)
        if key not in _BANDS:           # one more cell each: of one cell the getter would give no tuple
            _BANDS[key] = [(t, operator.itemgetter(cells[0], *cells)) for t, cells, _b in body.flesh.bands(bone.name)]
        for t, there in _BANDS[key]:
            if t0 <= t <= t1 or (t < 0.0 and t0 <= 0.0) or (t > 1.0 and t1 >= 1.0):
                has = there(group)[1:]
                most = max(set(has) - {0}, key=lambda k: (has.count(k), -k), default=None)
                out.append((bone, min(1.0, max(0.0, t)), most))
    return out


def _roots(body, sheet, names, piece, group):
    """[(chain, its _along, index of the last spot that still holds on to its root, or -1, number of the root's group)]."""
    out = []
    trunk = next((b for b in body.bones if b.name == "torso_upper" and b.name in names and b.piece == piece), None)
    root = None
    if trunk is not None:               # its spine never goes
        count = collections.Counter(k for _b, _t, k in _along(body, sheet, [trunk], group) if k is not None)
        root = min(count, key=lambda k: (-count[k], k)) if count else None
    for chain in _chains(body, names, piece):
        way = _along(body, sheet, chain, group)
        mine = root
        if trunk is None:               # a limb hangs by its first cells, and those are at its joint
            at = next((w for w in way if w[2] is not None), None)
            mine = at[2] if at is not None and _px(body, chain[0], at) <= TAIL else None
        last = max([n for n, (_b, _t, k) in enumerate(way) if k == mine and mine is not None] or [-1])
        out.append((chain, way, last, mine))
    return out


def _part(body, sheet, names, piece, floors):
    """Take the first part off this piece that nothing joins to its root any more: the Lost, or None if it is whole."""
    group, _found = _owners(sheet, piece)
    kept = set(itertools.compress(group, floors))           # these never go
    for chain, way, last, mine in _roots(body, sheet, names, piece, group):
        top, end = chain[0], chain[-1]
        size = _px(body, top, (end, end.span[1], None))
        rest = way[last + 1:]
        beyond = next((n for n, (_b, _t, k) in enumerate(rest) if k is not None), None)
        if beyond is not None and size - _px(body, top, rest[beyond]) < LEAST and rest[beyond][2] not in kept:
            beyond = None                               # too little to be a part of him
        if last < 0 and not top.attached:
            if beyond is None:                          # it came off, and now nothing is left of it
                body.drop(chain)
                continue
            far = _cut(body, chain, *_between(rest[beyond - 1] if beyond else None, rest[beyond]))[0]
            if far is None:
                continue
            body.drop([b for b in chain if not body.is_in_subtree(b, far)])     # its near end is eaten away
            return _part(body, sheet, names, piece, floors)
        stump = way[last] if last >= 0 else None
        if beyond is None:
            if last >= 0 and size - _px(body, top, stump) < TAIL:
                continue
            far, stays, t = _cut(body, chain, *_between(stump, rest[0]))
            if far is None:
                continue
            off = [b for b in _hanging(body, far) if b.name in names]
            _halve(body, off)
            body.drop(off)
            return Lost(stays, t, None, {b.name for b in off})
        far, stays, t = _cut(body, chain, *_between(rest[beyond - 1] if beyond else stump, rest[beyond]))
        if far is None:
            continue
        off = _hanging(body, far)
        went = {b.name for b in off}
        _halve(body, off)
        _own(body, off, piece, {k for _b, _t, k in rest[beyond:] if k is not None and k != mine}, mine, sheet, group)
        if beyond and (stump is None or _px(body, top, rest[beyond]) - _px(body, top, stump) > TAIL):
            tail, before, u = _cut(body, chain, *_between(stump, rest[0]))       # nothing is left between the two either
            if tail is not None:
                between = [b for b in _hanging(body, tail) if b.name in names]
                went |= {b.name for b in between}
                body.drop(between)
                stays, t = before, u
        return Lost(stays, t, far, went)
    return None


def _px(body, top, at):
    """px along the chain that starts with top, from its joint to a spot of _along."""
    bone, t, _k = at
    far = t * _whole(body, bone)
    while bone is not top:
        if bone.parent.name != bone.name:
            far += _whole(body, bone.parent)
        bone = bone.parent
    return far if top.attached else far - top.span[0] * _whole(body, top)


def _hanging(body, top):
    """The bones of the piece that begins with top."""
    out = []
    for bone in body.bones:             # parents come before children
        if bone is top or (bone.attached and bone.parent in out):
            out.append(bone)
    return out


def _halve(body, off):
    """Cut in two: his hips are no longer of him."""
    if any(b.name == "torso_lower" for b in off):
        ends = {p for b in off for p in (b.a, b.b)}
        kept = {p for b in body.bones if b not in off for p in (b.a, b.b)}
        body.torso_points = [p for p in body.torso_points if p in kept or p not in ends]
        body.refit()


def _own(body, off, piece, groups, mine, sheet, group):
    """The bones that came off are a piece of their own, and so are its cells: those of `groups`, and whatever hangs about
    where these bones were."""
    used = {b.piece + 1 for b in body.bones}.union(*(s.live for s in body.flesh.sheets))
    number = next(n for n in range(1, 255) if n + 1 not in used)        # there are never so many: a piece has a bone of 4 px
    for bone in off:
        bone.piece = number
    for other in body.flesh.sheets:
        here = {other.map.bones.index(b.name) + 1 for b in off if b.name in other.map.bones}
        if not here:
            continue
        if other is not sheet:
            for i, o in enumerate(other.owner):
                if o in here and other.live[i] == piece + 1:
                    other.live[i] = number + 1
        else:
            for i, k in enumerate(group):
                if k and k != mine and (k in groups or other.owner[i] in here):
                    other.live[i] = number + 1
        other.torn = True
        other.version += 1
        other.shape += 1


def _whole(body, bone):
    return body.flesh.spec_length(bone.name)


def _between(near, far):
    """(bone, fraction of the whole bone) of a cut between two neighbours of _along; near None: where the chain begins."""
    if near is None:
        return far[0], far[0].span[0]
    (bone, t, _k), (other, u, _l) = near, far
    return (bone, (t + u) / 2.0) if other is bone else (other, other.span[0])


def _cut(body, chain, bone, t):
    """Part him at fraction t of the whole bone: (the first bone of what comes off, the bone that stays, where on it), or
    (None, None, None) if there is nothing to part."""
    t0, t1 = bone.span
    whole, least = _whole(body, bone), LEAST
    after = next((b for b in chain if b.parent is bone and b.attached), None)
    if (t1 - t) * whole < LEAST and after is not None:
        bone, t, t0, t1 = after, after.span[0], after.span[0], after.span[1]
    elif bone is chain[0] and bone.attached and t > t0:     # what is left of a shoulder or a hip shows
        t = max(t, t0 + LEAST / whole)
        least = 0.0
    if (t - t0) * whole < least or t <= t0:
        if not bone.attached or bone.parent is None:
            return None, None, None
        parent = bone.parent
        spot = _spot(parent, bone.a)
        body.detach(bone)
        return bone, parent, spot
    s = min(1.0 - LEAST / 2.0 / bone.stick.length, (t - t0) / (t1 - t0))
    if s <= 0.0:
        return None, None, None
    far = cutting.split(body, bone, s)
    return far, bone, 1.0


def _spot(bone, p):
    dx, dy = bone.b.x - bone.a.x, bone.b.y - bone.a.y
    return min(1.0, max(0.0, ((p.x - bone.a.x) * dx + (p.y - bone.a.y) * dy) / (dx * dx + dy * dy or 1.0)))


def _bend(body, sheet, bone, broke):
    """The bone is gone somewhere along this piece of it, and flesh holds the two sides."""
    (t0, t1), whole = bone.span, _whole(body, bone)
    for t, cells, bony in body.flesh.bands(bone.name):
        if bony and t0 * whole + LEAST < t * whole < t1 * whole - LEAST and any(sheet.live[i] for i in cells):
            if sum(sheet.bone[i] for i in bony) <= BONE_OUT * len(bony):
                broke(bone, (t - t0) / (t1 - t0))
                return


def _bits(body, sheet, names, floors, level):
    """What holds on to nothing falls, and what was destroyed this time: a sample of it, evenly; and what burst to mist."""
    there = {b.piece for b in body.bones if b.name in names}
    for piece in {n - 1 for n in sheet.live if n}:
        group, found = _owners(sheet, piece)
        if len(found) < 2 and piece in there:
            continue
        held = {mine for _c, _w, _l, mine in _roots(body, sheet, names, piece, group)} if piece in there else set()
        if piece in there:
            held |= set(itertools.compress(group, floors))
        for i, k in enumerate(group):
            if k and k not in held:
                sheet.flesh[i] = sheet.bone[i] = 0.0
                sheet.live[i] = 0
                sheet.shape += 1
                sheet.lost.append((i, piece))
    gone, force = sheet.lost, sheet.force
    sheet.lost, sheet.force = [], {}
    names = {k + 1: name for k, name in enumerate(sheet.map.bones)}
    struck = body.flesh.struck
    gone = [Went(names[sheet.owner[i]], i, piece, max(force.get(i, 1.0), struck.get(names[sheet.owner[i]], 0.0))) for i, piece in gone]
    much = collections.Counter(g.name for g in gone)
    mist = [g for g in gone if g.over >= MIST or much[g.name] >= BURSTS_FROM] if level in BURSTS_AT else []
    n = min(BITS_MOST, int((len(gone) - len(mist) * (1.0 - MIST_BITS)) * BITS_PER + 0.99))
    return gone[::max(1, len(gone) // max(1, n))][:n], mist
