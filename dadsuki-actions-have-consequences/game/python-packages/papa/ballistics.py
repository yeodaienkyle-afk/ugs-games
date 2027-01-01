"""Bullets: what a line through the room meets, and what a bullet does on its way along it.

Pure simulation (no Ren'Py). A bullet goes into flesh, not up to it: each px of him and each bone
takes some of its reach (items.Gun), it hurts as much as it has left, and it flies on out of him into
whatever is behind. Wood and glass take some too; anything harder stops it.
"""
import collections
import math

from papa import damage, wounds
from papa.body import HEAD_BONE, TORSO_BONES
from papa.physics import seg_dist

SLOP = 3.0                  # px outside a part's hit box that still counts as a hit
STEP = 5.0                  # px between the spots of an item looked at
RANGE = 2000.0              # px a bullet flies
BONE_COST = {"head": 12.0, "torso_upper": 7.0, "hand": 3.0, "foot": 4.0}     # px of flesh its bone is worth ...
LIMB_COST = 6.0             # ... in any other part
THROUGH = {"wood": 0.5, "glass": 0.4}       # items.Item.shards -> px of flesh a px of it is worth
HIDES = 0.8                 # a part hides another in the line if it is at least this much as thick there
SPENT = 0.05                # share of its reach at which a bullet stops

Met = collections.namedtuple("Met", "s end what t")
Met.__doc__ = """The line is in `what` (a Bone or a Prop) from fraction s to end of its length; t: where
along the bone, None for an item."""


def to_wall(arena, x, y, ux, uy):
    """px from (x, y) along (ux, uy) to the wall, floor or ceiling, at most RANGE."""
    left, top, right, bottom = arena.world.bounds
    return min([RANGE] + [(edge - p) / u for edge, p, u in ((left, x, ux), (right, x, ux),
                                                            (top, y, uy), (bottom, y, uy))
                          if abs(u) > 1e-9 and (edge - p) / u > 0.0])


def _span(bone, x0, y0, dx, dy):
    """(s, end) of the line from (x0, y0) going (dx, dy) in the bone's hit box, or None."""
    ax, ay = bone.a.x, bone.a.y
    bx, by = bone.b.x - ax, bone.b.y - ay
    length = math.hypot(bx, by) or 1.0
    ux, uy = bx / length, by / length
    half = bone.hit_width * 0.5 + SLOP
    s, end = 0.0, 1.0
    for p, d, lo, hi in (((x0 - ax) * ux + (y0 - ay) * uy, dx * ux + dy * uy,
                          -bone.hit_extend[0], length + bone.hit_extend[1]),
                         ((x0 - ax) * -uy + (y0 - ay) * ux, dx * -uy + dy * ux, -half, half)):
        if abs(d) < 1e-9:
            if not lo <= p <= hi:
                return None
            continue
        near, far = sorted(((lo - p) / d, (hi - p) / d))
        s, end = max(s, near), min(end, far)
    return (s, end) if s < end else None


def _through(body, x0, y0, dx, dy):
    """The parts of a body the line goes through. Of parts that lie over each other in it, what is
    hidden is beside the line, not in it: his far arm behind his chest, one leg behind the other, one
    half of the trunk behind the other. A hand over his head, his trunk or his thigh does not shield
    it: both are met."""
    spans = [(bone, _span(bone, x0, y0, dx, dy)) for bone in body.bones]
    spans = [(bone, span) for bone, span in spans if span is not None]
    trunk = TORSO_BONES + (HEAD_BONE,)
    found = []
    for bone, (s, end) in spans:
        middle = (s + end) / 2.0
        if any(over.layer > bone.layer and a <= middle <= b and b - a >= HIDES * (end - s)
               and (bone.name not in trunk or over.name in trunk) for over, (a, b) in spans if over is not bone):
            continue
        x, y = x0 + dx * middle, y0 + dy * middle
        t = seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)[1]
        found.append(Met(s, end, bone, t))
    return found


def line(arena, x0, y0, x1, y1, but=None):
    """[Met] of the segment, nearest first; `but`: the item it comes from."""
    dx, dy = x1 - x0, y1 - y0
    length = math.hypot(dx, dy)
    found = []
    for actor in arena.actors:
        found += _through(actor.body, x0, y0, dx, dy)
    for prop in arena.props.items:
        if prop is but:
            continue
        d, s = seg_dist(prop.x, prop.y, x0, y0, x1, y1)
        if d > prop.R:
            continue
        spots = range(max(0, int((s * length - prop.R) / STEP)), int((s * length + prop.R) / STEP) + 1)
        inside = [i for i in spots if i * STEP <= length
                  and prop.contains(x0 + dx * i * STEP / length, y0 + dy * i * STEP / length, 1.0)]
        if inside:
            found.append(Met(inside[0] * STEP / length, min(1.0, (inside[-1] + 1) * STEP / length), prop, None))
    found.sort(key=lambda m: m.s)
    return found


def _cost(arena, met, length):
    """px of flesh that going through it is worth."""
    px = (met.end - met.s) * length
    if met.t is None:
        return px * THROUGH.get(met.what.spec.shards, float("inf"))
    return (px + BONE_COST.get(damage.part(met.what.name), LIMB_COST)) / arena.actor_of(met.what.body).serums.lets_in("bullet")


def fly(arena, x0, y0, ux, uy, gun, prop):
    """One bullet of gun, fired by prop, from (x0, y0) along (ux, uy). Returns (x, y, spent): where
    it ended, and whether that was in something rather than at the room's edge."""
    length = to_wall(arena, x0, y0, ux, uy)
    x1, y1 = x0 + ux * length, y0 + uy * length
    left, stop = float(gun.reach), None
    legs = [(0.0, left)]        # (fraction of the way, reach left there), in order
    parts = {}                  # Body -> [(Met, reach left at it, reach it took)]
    for met in line(arena, x0, y0, x1, y1, prop):
        if left <= SPENT * gun.reach:
            break
        cost = _cost(arena, met, length)
        took = min(left, cost)
        end = met.s + (met.end - met.s) * took / cost if cost else met.end
        if met.t is None:
            arena.props.shot(met.what, x0 + ux * length * met.s, y0 + uy * length * met.s,
                               ux * gun.push * took / gun.reach, uy * gun.push * took / gun.reach,
                               gun.damage * left / gun.reach)
        else:
            parts.setdefault(met.what.body, []).append((met, left, took))
        legs += [(max(met.s, legs[-1][0]), left), (max(end, legs[-1][0]), left - took)]
        left -= took
        if left <= SPENT * gun.reach:
            stop = end
    end = 1.0 if stop is None else stop

    def power(s):
        """The damage it can still do at fraction s of the way."""
        for (a, before), (b, after) in zip(legs, legs[1:]):
            if a <= s <= b and b > a:
                return gun.damage * (before + (after - before) * (s - a) / (b - a)) / gun.reach
        return gun.damage * legs[-1][1] / gun.reach

    for body, met in parts.items():
        for m, had, took in met:
            arena.hit(m.what, m.t, ux * gun.speed, uy * gun.speed, gun.damage * had / gun.reach, "bullet",
                      source=prop.id, push=False)
            push = gun.push * took / gun.reach      # what the bullet leaves in him moves him
            damage.shove(m.what, m.t, ux * push, uy * push)
        if end <= 0.0:                          # it was in something hard already: it went nowhere
            continue
        out = max(m.end for m, _l, _t in met)
        arena.pierce(body, x0, y0, x0 + (x1 - x0) * end, y0 + (y1 - y0) * end, lambda s: power(s * end),
                     [(m.what, m.s / end, min(1.0, m.end / end)) for m, _l, _t in met],
                     wounds.BULLETS.get(prop.id, wounds.SPLINTER), gun.damage, out < end)
    return x0 + (x1 - x0) * end, y0 + (y1 - y0) * end, stop is not None
