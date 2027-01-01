"""Target poses for his muscles, and the geometry that turns a pose into a place for every point.

A Pose is written in his own frame: x forward (the side he faces), heights above the floor, the
hips' centre at x = 0. So one pose serves both facings. A front view has no forward: there a
pose's x is "outward from the body's middle", one value mirrored for the left and right limbs.
A front view lies on its side, though, and gets up from there; those poses (SIDE_*) are "tipped":
forward is then away from his head, and "near" is the limb underneath, on the head's side.
Limbs are placed by their ends (hand, ankle) and two-bone IK finds the elbow and knee, so a
pose says what he does ("hands before the face") and not which angles do it.

Pure geometry: nothing here moves a point.
"""
import collections
import math

from papa.physics import wrap

# hip: hips' height as a fraction of standing; lean: torso forward from upright (deg);
# bend: the chest further forward than the hips (deg); head: nod forward from the torso (deg);
# hands: (near, far), each (anchor, x, up) with anchor "sh" (that shoulder), "head", "chest" or
# "floor"; feet: (near, far), each (x, up) of the ankle, up = height above resting on the floor
Pose = collections.namedtuple("Pose", "hip lean bend head hands feet")
TOE_DOWN, TOE_UP = math.radians(30), math.radians(38)       # his ankle gives this much to stand flat
GRIP = 0.6      # how far along the hand, from the wrist, the spot is that a pose places


def pose(hip=1.0, lean=0.0, bend=0.0, head=0.0, hands=(("sh", 6, -104), ("sh", 10, -104)),
         feet=((-7, 0), (5, 0))):
    return Pose(hip, lean, bend, head, hands, feet)


STAND = pose()
BRACE = pose(0.93, 12, 4, 6, (("sh", 38, -55), ("sh", 46, -48)), ((-22, 0), (18, 0)))
FLINCH = pose(0.92, -6, -4, -28, (("head", 22, -4), ("chest", 34, 6)), ((-16, 0), (12, 0)))
GUARD_HEAD = pose(0.91, 8, 10, 14, (("head", 24, 6), ("head", 20, -12)), ((-18, 0), (14, 0)))
GUARD_BODY = pose(0.91, 16, 12, 12, (("chest", 22, -6), ("chest", 18, -26)), ((-18, 0), (14, 0)))
HOLD_PART = pose(0.95, 8, 8, 16)          # the near hand's target is the hurt bone itself
BACK_AWAY = pose(0.95, -4, 2, -4, (("sh", 40, -22), ("sh", 48, -12)))
FLEE = pose(0.94, 17, 4, -8, (("sh", 30, -60), ("sh", -26, -82)))
WALK = pose(0.98, 4, 0, 0)
# afraid: one arm held out to keep it off him; both hands up; turned away from it, bent, his arms over his head; and how
# he stands when nothing happens and he waits for it
WARD_OFF = pose(0.93, -6, 6, 6, (("sh", 84, 2), ("chest", 40, 10)), ((-24, 0), (14, 0)))
SURRENDER = pose(0.95, -3, 4, 6, (("sh", 66, 40), ("sh", 54, 54)), ((-10, 0), (8, 0)))
SHRINK = pose(0.84, 24, 26, 26, (("head", 8, 20), ("head", -10, 22)), ((-14, 0), (16, 0)))
UNEASY = pose(0.95, 5, 10, 4, (("chest", 30, -18), ("chest", 26, -30)), ((-14, 0), (12, 0)))
# what his wounds do to him on his feet: bent double over one; unsteady; alight, arms flying; burnt, his arms held off
# himself. FOLDED: as far as he bends to get a hand on something low (its hands and feet say nothing)
DOUBLED = pose(0.82, 50, 28, 14, (("chest", 22, -30), ("chest", 26, -36)), ((-26, 0), (22, 0)))
STAGGER = pose(0.92, 16, 12, 14)
PANIC = pose(0.93, 6, 0, -14, (("sh", 40, 34), ("sh", -22, 40)))
BURNT = pose(0.93, 16, 12, 10, (("sh", 54, -48), ("sh", -46, -56)), ((-22, 0), (16, 0)))
FOLDED = pose(0.70, 64, 34, 4)
CRADLED = ("chest", 62, -8)              # where the hand of an arm goes that the other one holds

# on the ground (hip heights: kneeling hips are about a thigh above the floor)
KNEEL = pose(0.47, 6, 4, 0, (("sh", 12, -100), ("sh", 16, -100)), ((-60, 0), (-52, 0)))
BEG = pose(0.47, 12, 8, -18, (("chest", 40, 8), ("chest", 40, 4)), ((-60, 0), (-52, 0)))
# on his knees, the rest of him doing what FLINCH, GUARD_HEAD, GUARD_BODY and HOLD_PART do
KNEEL_FLINCH = pose(0.44, -6, 4, -24, (("head", 22, -4), ("chest", 34, 6)), ((-56, 0), (-48, 0)))
KNEEL_GUARD_HEAD = pose(0.44, 10, 20, 18, (("head", 24, 6), ("head", 20, -12)), ((-48, 0), (-40, 0)))
KNEEL_GUARD_BODY = pose(0.44, 14, 18, 14, (("chest", 22, -6), ("chest", 18, -26)), ((-48, 0), (-40, 0)))
KNEEL_HOLD = pose(0.45, 12, 14, 18, feet=((-48, 0), (-40, 0)))
KNEEL_WARD = pose(0.45, -4, 8, 8, (("sh", 84, 4), ("chest", 40, 10)), ((-54, 0), (-46, 0)))
KNEEL_SURRENDER = pose(0.47, 2, 4, 6, (("sh", 64, 42), ("sh", 52, 56)), ((-60, 0), (-52, 0)))
PRONE = pose(0.14, 86, 0, -40, (("floor", 100, 8), ("floor", 110, 8)), ((-112, 0), (-106, 0)))
DRAG = pose(0.14, 72, 0, -34, (("floor", 112, 8), ("floor", 112, 8)), ((-112, 0), (-106, 0)))
ALL_FOURS = pose(0.47, 76, 0, -38, (("floor", 92, 8), ("floor", 100, 8)), ((-64, 0), (-56, 0)))
# sat back from all fours: his weight is over his shins, so his hands can leave the floor
HAUNCHES = pose(0.32, 58, 14, -24, (("floor", 88, 8), ("floor", 94, 8)), ((-16, 0), (-8, 0)))
LUNGE = pose(0.47, 24, 8, -8, (("floor", 52, 62), ("sh", 30, -70)), ((32, 0), (-62, 0)))
COWER = pose(0.41, 86, 38, 20, (("head", 4, 18), ("head", -4, 20)), ((-34, 0), (-28, 0)))
# from his back: hands down to his belly (from over his head they would go up behind him as he
# sits up); sat up on his hands, the feet drawn in; on his far heel, that knee on the floor; on
# his way backward on seat, hands and heels; knees to his chest, arms over his head
GATHER = pose(0.15, -90, 4, 10, (("chest", 34, 30), ("chest", 26, 32)), ((62, 0), (70, 0)))
SIT = pose(0.14, -32, 28, 4, (("floor", -46, 8), ("floor", -38, 8)), ((50, 0), (56, 0)))
ON_HEEL = pose(0.38, -4, 26, -10, (("floor", -26, 30), ("sh", 34, -70)), ((56, 0), (-22, 0)))
SCOOT = pose(0.16, -42, 12, 14, (("floor", -84, 8), ("floor", -72, 8)), ((74, 0), (88, 0)))
BALL = pose(0.15, -90, 2, 4, (("head", -14, 24), ("head", -4, 30)), ((36, 40), (46, 32)))
FALL_REACH = pose(0.95, 0, 0, -12, (("sh", 74, 6), ("sh", 62, 34)), ((-20, 14), (16, 20)))
FALL_BACK = pose(0.95, -4, 8, 24, (("sh", -52, -62), ("sh", -40, -74)), ((-20, 14), (16, 20)))
# front view, lying: drawn up, by his joints alone
CURL = pose(0.14, 72, 24, 30, (("head", 14, -2), ("head", 10, -10)), ((28, 0), (38, 2)))
# up from lying on his side, front view (tipped): on his elbow, a knee under him, on his feet
SIDE_LIE = pose(0.14, -80, 0, 6, (("floor", -98, 8), ("floor", -62, 10)), ((116, 0), (108, 6)))
SIDE_PROP = pose(0.16, -46, 6, 10, (("floor", -92, 8), ("floor", -48, 10)), ((118, 0), (100, 0)))
SIDE_KNEE = pose(0.47, -14, 6, 6, (("sh", -22, -92), ("sh", 26, -62)), ((58, 0), (44, 0)))
SIDE_DRAG = pose(0.15, -62, 4, 12, (("floor", -112, 8), ("floor", -76, 8)), ((114, 0), (84, 0)))
SIDE_BEG = pose(0.46, -4, 8, -14, (("chest", 8, 2), ("chest", 12, -2)), ((58, 0), (44, 0)))
SIDE_COVER = pose(0.46, -4, 12, 8, (("head", 8, 4), ("head", 14, -2)), ((58, 0), (44, 0)))
SIDE_STAND = pose(hands=(("sh", -6, -104), ("sh", 6, -104)), feet=((-24, 0), (24, 0)))
# hurt, on the ground: sat over his drawn-up knees; the same in a front view (tipped); lying as he fell, knees drawn up
# a little, on his back, on his face, and in a front view (tipped)
HUNCHED = pose(0.07, 6, 36, 24, (("chest", 24, -24), ("chest", 28, -30)), ((82, 0), (94, 0)))
SIDE_HUNCHED = pose(0.16, -26, 14, 14, (("chest", 14, -24), ("chest", 20, -30)), ((104, 0), (88, 0)))
LIE_BACK = pose(0.15, -88, 8, 12, (("chest", 34, 26), ("chest", 28, 30)), ((62, 6), (82, 0)))
# propped on the arm behind him, one knee up: the other hand holds what comes at him off, or lies on what hurts
FENDS = pose(0.14, -44, 20, 16, (("sh", 82, 22), ("floor", -62, 8)), ((44, 0), (84, 0)))
PROPPED = pose(0.14, -52, 26, 20, (("chest", 36, -10), ("floor", -70, 8)), ((48, 0), (90, 0)))
# down on one knee to get his breath, a forearm over the other
ONE_KNEE = pose(0.44, 30, 26, 16, (("floor", 46, 74), ("chest", 26, -30)), ((32, 0), (-62, 0)))
# flat on the floor with his arms over his head, on his back or on his face
COVER_BACK = (("head", 16, 12), ("head", 4, 22))
COVER_FRONT = (("head", 10, 16), ("head", -8, 18))
LIE_FRONT = pose(0.16, 84, 10, -4, (("chest", 10, -22), ("chest", 4, -26)), ((-70, 0), (-92, 0)))
LET_DOWN = LIE_FRONT._replace(hands=(("floor", 66, 8), ("floor", 74, 8)))     # on the way there his arms carry him
LIE_SIDE = pose(0.14, -80, 10, 12, (("chest", 26, 14), ("chest", 34, 18)), ((78, 4), (92, 8)))
TUCK = pose(0.9, 14, 18, 30, (("head", 14, 2), ("head", 10, -8)), ((22, 70), (30, 62)))


class Measure(object):
    """The body's proportions, read once from the standing pose it was built in."""

    def __init__(self, body):
        P = body.P
        self.side = body.view == "side"
        hips = (P["hipL"], P["hipR"])
        hx = (hips[0].x + hips[1].x) / 2.0
        hy = (hips[0].y + hips[1].y) / 2.0
        self.hip_height = body.world.bottom - hy
        self.torso = {n: (P[n].x - hx, hy - P[n].y)
                      for n in ("pelvis", "hipL", "hipR", "chest", "neck", "shL", "shR")}

        def length(name):
            return body.bone(name).stick.length

        self.arm = {s: (length("upper_arm_" + s), length("forearm_" + s), length("hand_" + s))
                    for s in "LR"}
        self.leg = {s: (length("thigh_" + s), length("shin_" + s)) for s in "LR"}
        head = body.bone("head")
        self.head = (head.b.x - head.a.x, head.a.y - head.b.y)
        foot = body.bone("foot_R")
        self.foot = (foot.b.x - foot.a.x, foot.a.y - foot.b.y)
        # heights above the floor of the ankle and the toe point of a foot he stands on
        self.ankle = body.world.bottom - foot.a.y
        self.toe = body.world.bottom - foot.b.y


def _rot(x, up, forward):
    """(x, up) turned forward (clockwise as seen facing +x) by `forward` radians."""
    s, c = math.sin(forward), math.cos(forward)
    return x * c + up * s, up * c - x * s


def _ik(root, end, l1, l2, bend):
    """(joint, end) of a two-bone limb from root reaching for end. bend +1/-1: the way the
    joint folds (the second bone turns anticlockwise/clockwise from the first, up = up)."""
    dx, dy = end[0] - root[0], end[1] - root[1]
    d = math.hypot(dx, dy)
    if d < 1e-6:
        dx, dy, d = 0.0, -1.0, 1.0
    ux, uy = dx / d, dy / d
    d = min(max(d, abs(l1 - l2) + 2.0), l1 + l2 - 0.5)
    along = (l1 * l1 - l2 * l2 + d * d) / (2.0 * d)
    out = math.sqrt(max(0.0, l1 * l1 - along * along))
    mx, my = root[0] + ux * along, root[1] + uy * along
    joint = mx + bend * uy * out, my - bend * ux * out
    return joint, (root[0] + ux * d, root[1] + uy * d)


def arm(m, s, sh, hand, sign=None):
    """{"el" + s, "wr" + s, "ha" + s: (x, up)} of arm s from the shoulder sh with its hand on `hand`, or as near as
    it reaches. sign: a front view's way outward (+1/-1); None: a side view, where the forearm folds forward and up."""
    ua, fa, ha = m.arm[s]
    way = 1.0 if sign is None else -sign if hand[1] < sh[1] else sign
    (ex, eu), wrist = _ik(sh, hand, ua, fa + ha * GRIP, way)
    ux, uu = wrist[0] - ex, wrist[1] - eu
    n = math.hypot(ux, uu) or 1.0
    return {"el" + s: (ex, eu), "wr" + s: (ex + ux / n * fa, eu + uu / n * fa),
            "ha" + s: (ex + ux / n * (fa + ha), eu + uu / n * (fa + ha))}


def arm_at(m, s, sh, hand, sign=None):
    """arm(), for a hand on a place on himself. In a front view an elbow bends one way only: for a hand on his face it
    has to come in before his chest."""
    if sign and hand[1] >= sh[1] and (hand[0] - sh[0]) * sign < 0.0:
        sign = -sign
    return arm(m, s, sh, hand, sign)


def solve(m, p, anchors=None, feet=None, tip=0):
    """{key: (x, up)} for every point of a whole body in pose p. Keys are torso point names,
    "head", and "el"/"wr"/"ha"/"kn"/"an"/"ft" + "L"/"R" (R is the near side in side view).
    anchors: {"L"/"R": (x, up)} hand targets that replace the pose's (a hand on a hurt part,
    a swinging arm); feet: {"L"/"R": (x, up)} likewise for ankles (planted or stepping).
    tip: for a tipped pose of a front view, the room direction (-1/+1) of its forward."""
    hip = m.hip_height * p.hip
    turn = 1.0 if m.side else float(tip)
    lean = math.radians(p.lean) * turn
    bend = math.radians(p.bend) * turn
    out = {}

    def low(name):
        x, up = _rot(m.torso[name][0], m.torso[name][1], lean)
        return x, up + hip

    for n in ("pelvis", "hipL", "hipR", "chest"):
        out[n] = low(n)
    cx, cu = out["chest"]
    for n in ("neck", "shL", "shR"):
        x, up = _rot(m.torso[n][0] - m.torso["chest"][0], m.torso[n][1] - m.torso["chest"][1],
                     lean + bend)
        out[n] = cx + x, cu + up
    nod = math.radians(p.head) * turn
    x, up = _rot(m.head[0], m.head[1], lean + bend + nod)
    out["head"] = out["neck"][0] + x, out["neck"][1] + up

    for i, s in enumerate("RL"):
        sign = 1.0 if s == "L" else -1.0        # front view: which way is outward
        if tip:
            i = 0 if sign == -tip else 1        # near: the limb underneath
        sh = out["sh" + s]
        if anchors and s in anchors:
            out.update(arm_at(m, s, sh, anchors[s], None if m.side else sign))
        else:
            where, x, up = p.hands[i]
            base = {"sh": sh, "head": out["head"], "chest": out["chest"], "floor": (0.0, 0.0)}[where]
            if tip:
                x *= tip
            elif not m.side:
                x = sign * abs(x) * 0.4
                if where == "floor":
                    x += sh[0]
            out.update(arm(m, s, sh, (base[0] + x, base[1] + up), None if m.side else sign))

        th, sn = m.leg[s]
        hipp = out["hip" + s]
        if feet and s in feet:
            ax, au = feet[s]
        else:
            ax, au = p.feet[i]
            au += m.ankle
            if tip:
                ax *= tip
            elif not m.side:
                ax = sign * (abs(m.torso["hip" + s][0]) + 8.0)
        # side: the shin folds backward; front: the knee goes outward
        out["kn" + s], out["an" + s] = _ik(hipp, (ax, au), th, sn, -1.0 if m.side else -sign)
        kx, ku = out["kn" + s]
        ax, au = out["an" + s]
        fx, fu = m.foot
        if not m.side:
            out["ft" + s] = ax + fx * -sign * (1 if m.foot[0] < 0 else -1), au + fu
            continue
        # the foot keeps its angle to the shin, but flattens as the ankle comes down
        shin = math.atan2(ax - kx, ku - au)
        turn = shin
        if ku - au > 20.0:
            turn *= min(1.0, max(0.0, (au - m.ankle - 2.0) / 16.0))
            turn = min(max(turn, shin - TOE_DOWN), shin + TOE_UP)
        x, up = _rot(fx, fu, -turn)
        out["ft" + s] = ax + x, max(au + up, m.toe)
    return out


def _forward(m, a, b, x, up):
    """How far forward (rad) the line (x, up) is turned from the resting line a -> b."""
    rx, rup = m.torso[b][0] - m.torso[a][0], m.torso[b][1] - m.torso[a][1]
    return wrap(math.atan2(x, up) - math.atan2(rx, rup))


def read(m, at, like, tip=0):
    """The pose a body is in: solve() backwards. at: {key: (x, up)} of its points, in solve()'s
    frame. The hands are tied to the anchors `like` uses, so that mix() goes smoothly from
    this pose to that one; a limb he has lost is taken from `like`. A front view must be tipped."""
    turn = 1.0 if m.side else float(tip)
    mid = (at["hipL"][0] + at["hipR"][0]) / 2.0
    hip = (at["hipL"][1] + at["hipR"][1]) / 2.0

    def line(a, b):
        return turn * (at[b][0] - at[a][0]), at[b][1] - at[a][1]

    lean = _forward(m, "pelvis", "chest", *line("pelvis", "chest"))
    bend = wrap(_forward(m, "chest", "neck", *line("chest", "neck")) - lean)
    head = math.radians(like.head)
    if "head" in at:
        x, up = line("neck", "head")
        head = wrap(math.atan2(x, up) - math.atan2(*m.head) - lean - bend)
    hands, feet = list(like.hands), list(like.feet)
    for i, s in enumerate("RL"):
        if tip:
            i = 0 if (s == "L") == (tip < 0) else 1
        if "ha" + s in at:
            where = like.hands[i][0]
            base = {"sh": at["sh" + s], "head": at.get("head", at["neck"]), "chest": at["chest"],
                    "floor": (mid, 0.0)}[where]
            (wx, wup), (hx, hup) = at["wr" + s], at["ha" + s]
            hands[i] = (where, turn * (wx + (hx - wx) * GRIP - base[0]), wup + (hup - wup) * GRIP - base[1])
        if "an" + s in at:
            feet[i] = (turn * (at["an" + s][0] - mid), at["an" + s][1] - m.ankle)
    return Pose(hip / m.hip_height, math.degrees(lean), math.degrees(bend), math.degrees(head),
                tuple(hands), tuple(feet))


def mix(a, b, f):
    """Pose between a and b (f 0..1). A hand tied to another anchor in b takes b's place at
    once (the two cannot be averaged; read() a pose with b's anchors to avoid it)."""
    if f <= 0.0:
        return a
    if f >= 1.0:
        return b

    def lerp(x, y):
        return x + (y - x) * f

    hands = tuple((ha[0], lerp(ha[1], hb[1]), lerp(ha[2], hb[2])) if ha[0] == hb[0]
                  else hb for ha, hb in zip(a.hands, b.hands))
    feet = tuple((lerp(fa[0], fb[0]), lerp(fa[1], fb[1])) for fa, fb in zip(a.feet, b.feet))
    return Pose(lerp(a.hip, b.hip), lerp(a.lean, b.lean), lerp(a.bend, b.bend),
                lerp(a.head, b.head), hands, feet)
