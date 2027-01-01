"""Soft joints: how a part's picture bends where it meets its neighbour, instead of turning as a
stiff cut-out. Pure math (no Ren'Py); playground/pg_flex.rpy runs the same formula on the
graphics card for every point of a fine grid laid over the picture.

At a joint the skin turns gradually from the parent's angle to the child's, over a stretch of
the body on both sides of it (BENDS). The angle depends only on where a spot is in the resting
body, so the two pictures that overlap there agree on every spot and stay one surface: as
they fit when he stands, they fit in any pose.

    link(spec, bone)      the resting geometry of the joint between a bone and its parent
    turn_of(spec, bone)   how far a bone is turned from its resting angle
    share(link, along)    0 (all parent) .. 1 (all child) at a distance along the body
    bend(...)             where a spot of a part goes
    unbend(...)           and back: which spot of a part went there
    links_of(spec, body)  which joints of a live body bend ...
    joints_of(spec, body) ... and by how much
    on_skin(...)          where a spot of the picture is in the room (the tests hold the cells against it)
"""
import collections
import functools
import math

# part -> px of skin that bends on the parent's side and on its own side of the joint it hangs
# from, and whether the parent's picture bends too (else its hem, cuff or collar stays stiff)
Bend = collections.namedtuple("Bend", "parent child both")
BENDS = {
    "torso_lower": Bend(34.0, 70.0, True),      # ribs to belt: the back curves, it has no hinge
    "head": Bend(12.0, 8.0, False),             # the neck, under the collar
    "forearm": Bend(15.0, 15.0, True),
    "hand": Bend(5.0, 6.0, False),
    "thigh": Bend(14.0, 18.0, False),           # under the seat of the trousers
    "shin": Bend(18.0, 18.0, True),
    "foot": Bend(6.0, 8.0, False),
}

BREAK = 5.0         # px on each side over which the skin bends where a bone is broken in two

# axis: unit vector along the resting body at the joint, parent to child (body facing right)
Link = collections.namedtuple("Link", "parent child both axis")


def part(name):
    """The part a bone is, whichever side: "forearm_L" -> "forearm"."""
    return name[:-2] if name.endswith(("_L", "_R")) else name


@functools.lru_cache(maxsize=None)
def rest_angle(spec, name, flip=False):
    """A bone's angle in the resting body, mirrored for a flipped bone."""
    b = spec.bone(name)
    (ax, ay), (bx, by) = spec.points[b.a][:2], spec.points[b.b][:2]
    return math.atan2(by - ay, ax - bx if flip else bx - ax)


def rest_length(spec, name):
    """How long (px) a whole bone is in the resting body."""
    b = spec.bone(name)
    (ax, ay), (bx, by) = spec.points[b.a][:2], spec.points[b.b][:2]
    return math.hypot(bx - ax, by - ay)


@functools.lru_cache(maxsize=None)
def link(spec, name):
    """The Link by which bone `name` hangs from its parent, or None if it does not bend there."""
    bend_ = BENDS.get(part(name))
    parent = spec.bone(name).parent
    if bend_ is None or parent is None:
        return None
    t, u = rest_angle(spec, name), rest_angle(spec, parent)
    if part(name) in ("foot", "head"):          # they do not continue the parent's line
        u = t
    x, y = math.cos(t) + math.cos(u), math.sin(t) + math.sin(u)
    n = math.hypot(x, y)
    return Link(bend_.parent, bend_.child, bend_.both, (x / n, y / n))


@functools.lru_cache(maxsize=None)
def break_link(spec, name):
    """The Link between the two halves of a broken bone."""
    a = rest_angle(spec, name)
    return Link(BREAK, BREAK, True, (math.cos(a), math.sin(a)))


def wrap(a):
    """An angle brought into -pi..pi."""
    return (a + math.pi) % (2.0 * math.pi) - math.pi


def turn_of(spec, bone):
    """How far (rad) a papa.body.Bone is turned from its resting angle."""
    return wrap(math.atan2(bone.b.y - bone.a.y, bone.b.x - bone.a.x) - rest_angle(spec, bone.name, bone.flip))


def share(parent_px, child_px, along):
    """The child's share of the angle at `along` px past the joint: 0 .. 1, smooth at both ends."""
    x = max(0.0, min(1.0, (along + parent_px) / (parent_px + child_px)))
    return x * x * (3.0 - 2.0 * x)


def bend(x, y, axis, parent_px, child_px, angle, child_side):
    """Where the spot (x, y), px from the joint in a part's own resting frame, goes when the
    neighbour is turned by `angle` relative to the part. child_side: the part is the child."""
    k = share(parent_px, child_px, x * axis[0] + y * axis[1])
    a = angle * (1.0 - k if child_side else k)
    c, s = math.cos(a), math.sin(a)
    return x * c - y * s, x * s + y * c


def unbend(x, y, axis, parent_px, child_px, angle, child_side):
    """The spot that bend() with the same joint moves to (x, y)."""
    if not angle:
        return x, y
    low, high = 0.0, angle          # how far it was turned lies between: halve that until it fits
    for _ in range(14):
        a = (low + high) / 2.0
        c, s = math.cos(a), math.sin(a)
        px, py = x * c + y * s, y * c - x * s
        k = share(parent_px, child_px, px * axis[0] + py * axis[1])
        if (angle * (1.0 - k if child_side else k) - a) * angle > 0.0:
            low = a
        else:
            high = a
    return px, py


def links_of(spec, body):
    """{Bone: [at its a end, at its b end]} for a body as it is joined now: each (Link, the neighbour), or None where the
    picture stays stiff or was cut."""
    ends = {b: [None, None] for b in body.bones}
    for bone in body.bones:
        k = None
        if bone.attached:
            k = link(spec, bone.name) if bone.span[0] == 0.0 else break_link(spec, bone.name)
        if k is None:
            continue
        ends[bone][0] = (k, bone.parent)
        if k.both:
            ends[bone.parent][1] = (k, bone)
    return ends


def joints_of(spec, body):
    """links_of with, for the neighbour, its angle relative to the bone."""
    turns = {b: turn_of(spec, b) for b in body.bones}
    return {b: [None if end is None else (end[0], wrap(turns[end[1]] - turns[b])) for end in ends]
            for b, ends in links_of(spec, body).items()}


def on_skin(spec, bone, ends, t, across=0.0):
    """Where the skin at fraction t along a bone (and `across` px to its side) is in the room:
    (x, y, angle of the skin there compared with the resting body). ends: joints_of()[bone]."""
    rest = rest_angle(spec, bone.name, bone.flip)
    length = bone.stick.length
    ux, uy = math.cos(rest), math.sin(rest)
    x, y = ux * length * t - uy * across, uy * length * t + ux * across
    angle = turn_of(spec, bone)
    far = (ux * length, uy * length)
    for end, (ox, oy), child_side in ((ends[0], (0.0, 0.0), True), (ends[1], far, False)):
        if end is None:
            continue
        k, a = end
        axis = (-k.axis[0], k.axis[1]) if bone.flip else k.axis
        s = share(k.parent, k.child, (x - ox) * axis[0] + (y - oy) * axis[1])
        angle += a * (1.0 - s if child_side else s)
        x, y = bend(x - ox, y - oy, axis, k.parent, k.child, a, child_side)
        x, y = x + ox, y + oy
    c, s = math.cos(turn_of(spec, bone)), math.sin(turn_of(spec, bone))
    return bone.a.x + x * c - y * s, bone.a.y + x * s + y * c, angle
