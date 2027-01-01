"""A long bone in two pieces, anywhere along it. Body.detach parts him at his joints only.

    loosen(body, bone, s)   it broke there: two halves that share a point and bend at it
    knit(body, bone)        and back: the two halves are one bone again
    split(body, bone, s)    cut through there: nothing ties the pieces together any more

Pure simulation (no Ren'Py). The bone keeps its joint end and gets shorter; a new Bone, same name and
image, carries everything beyond. Bone.span says which stretch of the whole bone each of them is, and
Body.bone(name) stays the piece nearest to him.
"""
from papa.body import Body, Bone
from papa.physics import Drag

BREAK_RANGE = 70.0          # deg a broken bone bends each way
LEAST = 8.0                 # px: neither half is shorter


def loosen(body, bone, s):
    """The bone broke at fraction s of its length from a: returns the far half, still attached, with a loose joint
    where it broke. None if it is broken in two already or too short. Mass, centre of mass and momentum are kept."""
    length = bone.stick.length
    if length < 2.0 * LEAST or bone.span[0] > 0.0 or any(o.parent is bone and o.name == bone.name for o in body.bones):
        return None
    s = min(1.0 - LEAST / length, max(LEAST / length, s))
    world, a, b = body.world, bone.a, bone.b
    ma, mb = _mass(a), _mass(b)
    k = min(ma / (2.0 * (1.0 - s)), mb / (2.0 * s))
    mid = _point(body, a, b, s, k, "_break")
    _set_mass(a, ma - k * (1.0 - s))
    _set_mass(b, mb - k * s)
    far = _far_piece(body, bone, mid, b, s, True)
    own = set(bone.joints)
    for j in body.joints:
        if j in own:
            j.c = mid if j.c is b else j.c
        elif a in (j.a, j.b, j.c) and b in (j.a, j.b, j.c):      # the next joint down
            j.a, j.b, j.c = [mid if p is a else p for p in (j.a, j.b, j.c)]
    bend = world.add_joint(a, mid, b, -BREAK_RANGE, BREAK_RANGE)
    body.joints.append(bend)
    far.joints.append(bend)
    bone.b = bone.stick.b = mid
    bone.stick.length = length * s
    far.stick = world.add_stick(mid, b, bone.stick.stiffness, length * (1.0 - s), bone.stick.half_width)
    body.sticks.append(far.stick)
    for grip in world.solvers:              # the player holds one of the halves
        if isinstance(grip, Drag) and grip.a is a and grip.b is b:
            if grip.t <= s:
                grip.b, grip.t = mid, grip.t / s
            else:
                grip.a, grip.t = mid, (grip.t - s) / (1.0 - s)
    return far


def far_half(body, bone):
    """The other half of a bone that broke, still on it, or None."""
    return next((b for b in body.bones if b.parent is bone and b.attached and b.name == bone.name), None)


def knit(body, bone):
    """Undo loosen: bone and its far half are one again, as straight as the two lie now. Mass, centre of mass and
    momentum are kept."""
    far = far_half(body, bone)
    if far is None:
        return
    world, a, mid, b = body.world, bone.a, bone.b, far.b
    length = bone.stick.length + far.stick.length
    s, k = bone.stick.length / length, _mass(mid)
    for p, share in ((a, k * (1.0 - s)), (b, k * s)):
        if p.inv_mass:
            m = _mass(p)
            for at, was in (("x", "px"), ("y", "py")):
                v = (m * (getattr(p, at) - getattr(p, was)) + share * (getattr(mid, at) - getattr(mid, was))) / (m + share)
                setattr(p, was, getattr(p, at) - v)
            _set_mass(p, m + share)
    for j in far.joints:
        world.remove_joint(j)
        body.joints.remove(j)
    world.remove_stick(far.stick)
    body.sticks.remove(far.stick)
    own = set(bone.joints)
    for j in body.joints:
        if j in own:
            j.c = b if j.c is mid else j.c
        elif mid in (j.a, j.b, j.c):
            j.a, j.b, j.c = [a if p is mid else p for p in (j.a, j.b, j.c)]
    for grip in world.solvers:
        if isinstance(grip, Drag) and mid in (grip.a, grip.b):
            grip.t = grip.t * s if grip.b is mid else s + grip.t * (1.0 - s)
            grip.a, grip.b = a, b
    bone.b = bone.stick.b = b
    bone.stick.length = length
    bone.hit_extend = (bone.hit_extend[0], far.hit_extend[1])
    bone.span = far.span = (bone.span[0], far.span[1])      # what is tied to the half looks for it by this
    for other in body.bones:
        if other.parent is far:
            other.parent = bone
    body.bones.remove(far)
    del body.P[next(name for name, p in body.P.items() if p is mid)]
    world.remove_point(mid)


def _far_piece(body, bone, start, b, s, attached):
    """The new Bone beyond fraction s of bone, from start to b, with bone's children; bone is cut short to match."""
    far = Bone(bone.name, start, b, bone.width, bone.image, bone, bone.layer, bone.damage,
               attached=attached, hit_width=bone.hit_width, hit_extend=(0.0, bone.hit_extend[1]))
    far.body, far.flip, far.piece = body, bone.flip, bone.piece
    t0, t1 = bone.span
    bone.span, far.span = (t0, t0 + (t1 - t0) * s), (t0 + (t1 - t0) * s, t1)
    far.anchors = bone.anchors          # both are drawn from the whole picture
    for other in body.bones:
        if other.parent is bone and (other.a is b or (other.attached and hangs_at(body, bone, other) > far.span[0])):
            other.parent = far          # the hips hang beside the end of the trunk, not from it
    body.bones.insert(body.bones.index(bone) + 1, far)      # parents stay before children
    bone.hit_extend = (bone.hit_extend[0], 0.0)
    return far


def hangs_at(body, bone, other):
    """The fraction of the whole bone beside which other hangs from it. As he is built: a blow can bend his hips anywhere."""
    points, whole = body.flesh.spec.points, body.flesh.spec.bone(bone.name)
    (ax, ay), (bx, by) = points[whole.a][:2], points[whole.b][:2]
    x, y = points[body.flesh.spec.bone(other.name).a][:2]
    dx, dy = bx - ax, by - ay
    return ((x - ax) * dx + (y - ay) * dy) / (dx * dx + dy * dy)


def split(body, bone, s):
    """Cut bone at fraction s (0 < s < 1) of its length from a. bone becomes the a -> cut piece;
    returns the cut -> b piece: not attached (Body.connected is False for it), with bone's
    former children. Mass, centre of mass and momentum are kept."""
    if not 0.0 < s < 1.0:
        raise ValueError("cut fraction %r outside 0..1" % (s,))
    world = body.world
    a, b = bone.a, bone.b
    length = bone.stick.length

    # The two new points take s and 1-s shares of the same mass k from the ends, at the cut:
    # that keeps both the centre of mass and the momentum.
    ma, mb = _mass(a), _mass(b)
    k = min(ma / (2.0 * (1.0 - s)), mb / (2.0 * s))
    end = _point(body, a, b, s, k * s, "_stump")       # the stump's new far end
    start = _point(body, a, b, s, k * (1.0 - s), "_cut")  # the far piece's new near end
    _set_mass(a, ma - k * (1.0 - s))
    _set_mass(b, mb - k * s)

    far = _far_piece(body, bone, start, b, s, False)
    beyond = {b}
    for other in body.bones:
        if Body.is_in_subtree(other, far) and other is not far:
            beyond.update((other.a, other.b))
    _rewire(body, bone, a, b, end, start, beyond)

    bone.b = end
    bone.stick.b = end
    bone.stick.length = length * s
    far.stick = world.add_stick(start, b, bone.stick.stiffness, length * (1.0 - s),
                                bone.stick.half_width)
    body.sticks.append(far.stick)
    return far


def _rewire(body, bone, a, b, end, start, beyond):
    """Move every stick and joint to its side of the cut; drop what would still tie the two."""
    world = body.world
    own = set(bone.joints) | set(bone.soft)
    for c, names, drop, mine in (
            [(j, ("a", "b", "c"), world.remove_joint, body.joints) for j in list(body.joints)]
            + [(x, ("a", "b"), world.remove_stick, body.sticks) for x in list(body.sticks)]):
        if c is bone.stick:
            continue
        pts = [getattr(c, n) for n in names]
        if c in own:            # holds the stump to the body
            swap = {b: end}
        elif any(p in beyond for p in pts):     # belongs to the far side
            swap = {a: start}
        else:
            continue
        new = [swap.get(p, p) for p in pts]
        if any(p in beyond for p in new) and not all(p in beyond or p is start for p in new):
            drop(c)
            mine.remove(c)
            if c in own:
                (bone.joints if c in bone.joints else bone.soft).remove(c)
            continue
        if new != pts:
            for n, p in zip(names, new):
                setattr(c, n, p)
            if len(names) == 2:
                c.length = ((c.b.x - c.a.x) ** 2 + (c.b.y - c.a.y) ** 2) ** 0.5


def _mass(p):
    return 0.0 if p.inv_mass == 0.0 else 1.0 / p.inv_mass


def _set_mass(p, mass):
    if p.inv_mass:
        p.inv_mass = 1.0 / mass


def _point(body, a, b, s, mass, suffix):
    """A new point at fraction s from a to b, moving as the bone does there."""
    name = b.name + suffix
    while name in body.P:
        name += "_"
    p = body.world.add_point(name, a.x + (b.x - a.x) * s, a.y + (b.y - a.y) * s, mass,
                             a.r + (b.r - a.r) * s)
    p.px = a.px + (b.px - a.px) * s
    p.py = a.py + (b.py - a.py) * s
    body.P[name] = p
    return p
