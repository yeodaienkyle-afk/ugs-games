"""Violence levels and the rules for one hit: pain, what he feels of it, impulse.

Pure simulation (no Ren'Py). A hit goes through apply_hit. What it does to him over time
(weak and broken limbs, stun, blood loss, wounds) is papa.injury's: a body it watches carries
it as body.injury. `minimal` never draws blood and never cuts, whatever the kind of hit.

Damage and trauma: a hit's `amount` wounds the bone (papa.flesh, papa.wounds); what
he feels of it (the first pain, and at Minimal breaking) is its trauma(), weighted by kind and by how
vital the part is. What throws him down is another thing: how much of it goes through all of him
(SHAKES). To his consciousness a blow to the head also counts by where it lands
(head_zone, KNOCK).

A moving object's `amount` is blow_damage(), from its speed and mass (Arena.blow).
"""
import collections
import functools
import math

Rules = collections.namedtuple("Rules", "cuts")
Rules.__doc__ = """cuts: blades and bullets go into him; else they bruise. How far wounds may go: papa.flesh.floors."""

VIOLENCE = {
    "minimal": Rules(False),
    "standard": Rules(True),
    "max": Rules(True),
}

CUTTING_KINDS = ("sharp", "bullet")   # bruise instead in a level that never cuts

# trauma per point of damage, by kind
TRAUMA = {"blunt": 3.2, "sharp": 4.0, "bullet": 8.4, "blast": 8.0, "impact": 3.2, "burn": 2.0}
# Of what he feels of a hit, how much shakes all of him, which stuns him and throws him down (Injury.on_felt). A blow
# or a landing brings weight; a bullet hurts far more than it moves, so it takes a rifle, a load of shot or a burst.
SHAKES = {"blunt": 1.0, "sharp": 0.15, "bullet": 0.12, "blast": 1.0, "impact": 1.0, "burn": 0.0}
HEAVY_AT = 18.0       # a blunt blow above this damage counts extra: x amount / HEAVY_AT ...
HEAVY_MAX = 1.8       # ... up to this
# part (bone name without its side) -> weight of its trauma; a blast shakes all of him
VITAL = {"head": 2.4, "torso_upper": 1.0, "torso_lower": 1.0, "upper_arm": 0.5, "forearm": 0.4,
         "hand": 0.25, "thigh": 0.6, "shin": 0.45, "foot": 0.25}

# A blow by a moving object. Crushing goes with momentum x sqrt(speed), the middle between its
# momentum and its energy, so mass keeps mattering at speed; cutting goes with edge and speed.
TOUCH_SPEED = 250.0       # px/s: slower contacts push, they do not hurt
CRUSH = 2.6e-4            # damage per unit of mass x (px/s)^1.5 ...
CRUSH_FULL = 1750.0       # ... up to this much over TOUCH_SPEED; a whipping swing reaches three
CRUSH_OVER = 1.0          # times that, and mostly throws him: one blow more each time over
CUT = 0.021               # damage per px/s of a perfect edge of mass 1
CUT_MASS = 1.0 / 3.0      # cutting grows with mass to this power
BODY_MASS = 22.0          # all of him (the rigs' total)
KG = BODY_MASS / 80.0     # one kilogram: he weighs 80
METRE = 189.0             # px
NEWTON = KG * METRE       # one newton, mass x px/s^2
BACKING = 0.4             # share of a blow that the rest of him stands behind, not the part alone
# part -> its mass with what hangs from it, as in the rigs; the arms and legs are not the torso's
PART_MASS = {"head": 2.1, "torso_upper": 10.0, "torso_lower": 10.0, "upper_arm": 2.6, "forearm": 1.4,
             "hand": 0.65, "thigh": 3.6, "shin": 2.0, "foot": 0.95}

# where a blow meets the head (head_zone) -> how hard it knocks him out
KNOCK = {"back": 1.7, "temple": 1.35, "jaw": 1.35, "crown": 1.1, "front": 0.8, None: 1.0}
KNOCKING_KINDS = ("blunt", "impact", "bullet", "blast")     # shake the brain in a head they hit
ZONE_ALONG = 0.7          # share of the push along the head's own axis that makes it crown or jaw
CHIN_BELOW = 0.6          # fraction of the head bone, neck to middle, that is still the jaw

HEAD_BONE = "head"
LONG_PARTS = ("upper_arm", "forearm", "thigh", "shin")   # these bend where they break

IMPULSE_GAIN = 1.4        # hit velocity x this goes onto the bone's points, split by t
SPARKS_PER_HIT = 3        # every level: a small puff, never red
RING_SIZE = 18.0          # px base of the impact ring
RING_PER_DAMAGE = 0.1     # px added per point of damage
RING_MAX_EXTRA = 30.0     # px cap on that addition


HitResult = collections.namedtuple("HitResult", "detached")
HitResult.__doc__ = """detached: the Bone (or cut-off piece of one) severed by this hit, or None."""


@functools.lru_cache(maxsize=None)         # there are fifteen names, asked for hundreds of times a frame
def part(name):
    """The part a bone is, whichever side: "forearm_L" -> "forearm"."""
    return name[:-2] if name.endswith(("_L", "_R")) else name


def trauma(amount, kind, bone_name):
    """What he feels of `amount` damage of this kind on this bone."""
    felt = amount * TRAUMA[kind]
    if kind == "blunt":
        felt *= max(1.0, min(HEAVY_MAX, amount / HEAVY_AT))
    if kind != "blast":
        felt *= VITAL[part(bone_name)]
    return felt


def _shared(m1, m2):
    """The mass that counts when two free masses meet."""
    return m1 * m2 / (m1 + m2)


def blow_damage(speed, mass, kind, bone_name, hard=1.0, sharp=0.0, backing=BACKING, held=0.0):
    """Damage of an object meeting this bone at speed px/s with `mass` (rig units) behind the
    contact. hard: 1 steel, wood or stone, less for a fist; sharp (kind "sharp" only): 0..1
    how keen its edge is; what the edge does not cut, the weight crushes. backing: the share of it
    that all of him stands behind; held: 0..1, how squarely the floor or a wall does (Injury.behind)."""
    v = speed - TOUCH_SPEED
    if v <= 0.0 or mass <= 0.0:
        return 0.0
    met = (1.0 - backing) * _shared(mass, PART_MASS[part(bone_name)]) + backing * _shared(mass, BODY_MASS)
    met += held * (mass - met)          # what cannot move aside takes all of it
    over = max(0.0, v / CRUSH_FULL - 1.0)
    crush = CRUSH * hard * met * min(v, CRUSH_FULL) ** 1.5 * (1.0 + CRUSH_OVER * over)
    if kind != "sharp":
        return crush
    return CUT * sharp * mass ** CUT_MASS * v + (1.0 - sharp) * crush


def from_behind(body, bone, vx, vy):
    """-1..1: how much a push along (vx, vy) goes the way he faces at this bone (1: straight
    from behind). 0 without a direction, or in a front view, which cannot tell."""
    speed = math.hypot(vx, vy)
    up_x, up_y = bone.b.x - bone.a.x, bone.b.y - bone.a.y       # the head's; the torso runs down
    if bone.name != HEAD_BONE:
        up_x, up_y = -up_x, -up_y
    n = math.hypot(up_x, up_y)
    if body.view != "side" or not speed or not n:
        return 0.0
    return body.facing * (up_x * vy - up_y * vx) / (n * speed)


def head_zone(body, bone, t, vx, vy):
    """Which part of the head a push along (vx, vy) at fraction t meets: a key of KNOCK."""
    speed = math.hypot(vx, vy)
    dx, dy = bone.b.x - bone.a.x, bone.b.y - bone.a.y
    n = math.hypot(dx, dy)
    if not speed or not n:
        return None
    up = (dx * vx + dy * vy) / (n * speed)
    if abs(up) >= ZONE_ALONG:
        return "jaw" if up > 0.0 else "crown"
    behind = from_behind(body, bone, vx, vy)
    if not behind:
        return "temple"
    if behind > 0.0:
        return "back"
    return "jaw" if t < CHIN_BELOW else "front"


def _push(point, vx, vy, gain):
    if point.pinned or point.inv_mass == 0.0:
        return
    point.add_velocity(vx * gain, vy * gain)


def shove(bone, t, jx, jy):
    """Give him the momentum (jx, jy), mass x px/s, at fraction t along bone."""
    for p, share in ((bone.a, 1.0 - t), (bone.b, t)):
        _push(p, jx, jy, share * p.inv_mass)


def effective_kind(kind, level):
    """The kind a hit really does at this level: a level that never cuts (minimal) turns
    sharp and bullet hits into bruises (spec section 7)."""
    if not VIOLENCE[level].cuts and kind in CUTTING_KINDS:
        return "blunt"
    return kind


def apply_hit(body, brain, effects, bone, t, vx, vy, amount, kind, level, now, feel=True, push=True, touch=None):
    """One hit on `bone` at fraction t along it (a -> b) with velocity (vx, vy) px/s.
    touch: papa.flesh.Touch, if known. push=False: (vx, vy) is only its direction and speed; the physics has moved him
    already. feel=False: only the wound; no pain, spray, sparks or ring. A blast wounds every bone that way and calls
    feel_hit once."""
    if kind not in TRAUMA:
        raise ValueError("unknown hit kind %r" % (kind,))
    injury = getattr(body, "injury", None)
    bone.damage += amount
    if push:
        _push(bone.a, vx, vy, (1.0 - t) * IMPULSE_GAIN)
        _push(bone.b, vx, vy, t * IMPULSE_GAIN)
    if injury is not None:
        injury.on_hit(bone, t, amount, effective_kind(kind, level), vx, vy, touch)
    if feel:
        feel_hit(body, brain, effects, bone, t, vx, vy, amount, kind, now)
    # an edge must know at once what it went through; the rest waits for the end of the frame
    at_once = injury is not None and kind == "sharp" and not (touch and (touch.grinds or touch.cuts and not touch.cuts.wide))
    off = injury.come_off() if at_once else []
    return HitResult(off[0] if off else None)


def feel_hit(body, brain, effects, bone, t, vx, vy, amount, kind, now, felt=None, head=None):
    """What he feels and the player sees of one hit at fraction t along bone: trauma and stun
    (only while the part is still on him; a cut-off part bruises and bleeds but he feels
    nothing), sparks and a ring. Changes no damage or position. felt: the trauma,
    when it is not trauma(amount, kind, bone); head: (trauma of his head, the zone
    met) when the hit is not simply one on this bone."""
    x = bone.a.x + (bone.b.x - bone.a.x) * t
    y = bone.a.y + (bone.b.y - bone.a.y) * t
    if body.connected(bone):
        if felt is None:
            felt = trauma(amount, kind, bone.name)
        if head is None and bone.name == HEAD_BONE and kind in KNOCKING_KINDS:
            head = (felt, head_zone(body, bone, t, vx, vy))
        share, zone = head or (0.0, None)
        knock = share * KNOCK[zone]
        injury = getattr(body, "injury", None)
        jolt = felt * SHAKES[kind]
        if injury is not None:
            jolt = injury.on_felt(felt, kind)
            knock = injury.on_head(knock)
        brain.on_hit(now, felt, head=(share, knock), jolt=jolt, at=(bone.name, vx))
    effects.sparks(x, y, SPARKS_PER_HIT)
    effects.ring(x, y, RING_SIZE + min(RING_MAX_EXTRA, amount * RING_PER_DAMAGE), now)
