"""The dad's body at run time: bones over physics points, hit lookup, mirroring and
dismemberment. His muscles are papa.motion.

Built from rig data by papa.rig.build_body, standing (Body reads its rest roles from that
pose). The body owns its sticks and joints (they also live in the shared World); it never
touches other objects in the world.
"""
import math

from papa.physics import JOINT_FRICTION, seg_dist

# Bone names by role: the owner's art changes positions, not these names.
TORSO_BONES = ("torso_upper", "torso_lower")    # upper.a = neck, lower.b = pelvis
HEAD_BONE = "head"
CHIN = 0.4                  # fraction of the head's bone: what is left of it below this is only neck

UPRIGHT_RISE = 2.0 / 3  # upright: head this fraction of its rest height above the pelvis,
UPRIGHT_HIPS = 0.75     # and hips this fraction of stand_hip_gap above the floor

# Front view legs: degrees a joint may move from its rest angle (inward, outward), so the legs
# can neither cross nor do the splits. A side view hides one leg behind the other instead, and
# keeps the rig's ranges.
FRONT_LIMITS = {"thigh": (6.0, 48.0), "shin": (70.0, 8.0), "foot": (20.0, 30.0)}
# ... and limp: a knee bends one way only. (Hips are not kept from closing or opening:
# that left him upright in the splits.)
FRONT_LIMP = {"shin": (140.0, 0.0)}

# A limp body. Hips and shoulders are balls in a socket: in the room such a limb swings out
# sideways, which the flat picture shows as turning this far past the range: seen from the side an arm goes all the way
# round, else it would stand up in the air behind his back.
# In a front view he also folds forward over his legs, which shows as lying along one of them.
BALL_PLAY = {"side": {"thigh": math.radians(15), "upper_arm": math.pi},
             "front": {"thigh": math.radians(60), "upper_arm": math.radians(60)}}
# physics rule 5, limp: heavy flesh takes the swing out of a joint (damping, 1/s) and stiffens toward the
# end of its range, but holds no pose (damping 4 let him stop in a bridge, his hips up on his feet)
LIMP_DRAG, LIMP_END_DRAG, LIMP_DAMPING = 5.0, 4.0, 2.0
# Muscles that are tense but aim at nothing hold no pose, they only yield slowly (physics rule 5, brake). Part ->
# the most torque its joint does that with, N m; the ankles have none: nobody is there to balance on them.
NM = 22.0 / 80.0 * 189.0 ** 2       # one N m in mass x px^2/s^2 (he is 22 for 80 kg, 189 px for a metre)
TONE = {"head": 15.0, "torso_lower": 120.0, "thigh": 90.0, "shin": 90.0, "upper_arm": 10.0, "forearm": 8.0}

# Limp, seen from the side: his ribs are a cage, so his back gives only so far (deg backward, forward) before his
# hips have to fold. The rig's whole range is for muscles that round it.
LIMP_BACK = (20.0, 45.0)
# The small of his back has no joint of its own: what it bends forward, limp, is the hips'.
LIMP_LOIN = 10.0

HIT_EXTEND = 6.0        # px: default reach of a bone's hit box past each end of a -> b


def _part(name):
    return name[:-2] if name.endswith(("_L", "_R")) else name


class Bone(object):
    """A drawable, hittable part from point a (the joint it hangs from) to point b."""
    __slots__ = ("name", "a", "b", "width", "image", "parent", "layer", "damage", "attached",
                 "stick", "anchors", "joints", "soft", "hit_width", "hit_extend", "body", "flip", "span", "piece")

    def __init__(self, name, a, b, width, image, parent, layer, damage=0.0, attached=True,
                 hit_width=None, hit_extend=None):
        self.name, self.a, self.b = name, a, b
        self.width = width
        # the box bullets look for it in: hit_width wide, reaching (past a, past b) = hit_extend px
        self.hit_width = width if hit_width is None else hit_width
        self.hit_extend = self.reach(hit_extend)
        self.image = image
        self.parent = parent        # Bone it hangs from; None for the root
        self.layer = layer          # draw order, low first
        self.damage = damage
        self.attached = attached    # still joined to its parent
        self.stick = None           # the a-b stick
        self.anchors = None         # image pixel positions of a and b, or None (default)
        self.joints = []            # angle limits holding it to its parent (removed on detach)
        self.soft = []              # soft sticks it owns (removed on detach)
        self.body = None            # the Body it belongs to (also after it was cut off)
        self.flip = False           # drawn mirrored (Body.turn); a cut-off part keeps its side
        self.span = (0.0, 1.0)      # the stretch of the whole bone that this is (papa.cutting)
        self.piece = 0              # 0: of him, else the number of the severed part it belongs to (papa.sever)

    @staticmethod
    def reach(hit_extend):
        """(past a, past b) of a hit_extend as the rig gives it: a pair, one number for both, or None."""
        if hit_extend is None:
            hit_extend = HIT_EXTEND
        return tuple(hit_extend) if isinstance(hit_extend, (list, tuple)) else (hit_extend, hit_extend)


class Body(object):
    def __init__(self, world, points, bones, sticks, joints, torso_points, stand_hip_gap,
                 view="front"):
        self.world = world
        self.P = points             # point name -> Point
        self.bones = bones          # parents before children
        self.sticks = sticks
        self.joints = joints
        self.torso_points = torso_points
        self.stand_hip_gap = stand_hip_gap
        self.view = view            # "front" or "side" (RigSpec.view)
        self.facing = 1             # side view: +1 looks right (as the art is drawn), -1 left
        self.flesh = None           # papa.flesh.Flesh, if the rig came with a map ...
        self.skin = None            # ... and papa.skin.Skin, the shape that things meet
        self.gone = []              # bones of which nothing is left (drop)
        self.loose = 0.0            # rad every joint of his gives past its range, unharmed (papa.serums)
        for b in bones:
            b.body = self
        self._by_name = {b.name: b for b in bones}
        self._rest_roles()

    def _rest_roles(self):
        """What upright() and the mirrorings need from the standing pose the body was built in.
        Torso points never move to a cut part (Body.detach gives the cut part new points), so
        these stay valid until he is cut in two (refit)."""
        _, cy = self.torso_centre()
        self._hips = [p.name for p in self.torso_points if p.y > cy]
        self.refit()
        self._upright_rise = (self._pelvis.y - self.bone(HEAD_BONE).b.y) * UPRIGHT_RISE
        self._fit_thickness()
        self.thick = {b.name: b.stick.half_width for b in self.bones}
        self.limp = False           # as go_limp last set it
        # the soft sticks are the tone of neck and back: muscles, so a limp body has none
        self._tone = []
        for b in self.bones:
            for s in b.soft:
                self.tone(s, b)
        self._held, self._slumped = {}, {}      # front view: Joint -> its range holding himself, limp
        for b in self.bones:
            for j in b.joints:
                self.limit(b, j)

    def limit(self, bone, joint):
        """A front view keeps this joint of his legs to FRONT_LIMITS and, limp, to FRONT_LIMP."""
        part, _, side = bone.name.rpartition("_")
        for limits, ranges in ((FRONT_LIMITS, self._held), (FRONT_LIMP, self._slumped)):
            if self.view == "front" and part in limits:
                inward, outward = limits[part]
                # his left leg is on screen right, and turns outward toward smaller angles
                lo, hi = (outward, inward) if side == "L" else (inward, outward)
                ranges[joint] = (max(joint.range[0], joint.rest - math.radians(lo)),
                                 min(joint.range[1], joint.rest + math.radians(hi)))

    def tone(self, stick, bone):
        """This soft stick is a muscle of bone."""
        self._tone.append((stick, bone, stick.stiffness))

    # --- what grows on him (papa.regrow) ---------------------------------------------------
    def adopt(self, bone):
        """A new bone, in place of the one of that name that he lost."""
        self._by_name[bone.name] = bone
        self.refit()

    def rename(self, point, name):
        """This point is the one the rig calls `name`; what had the name has lost it with the part it came off with."""
        old = next((n for n, p in self.P.items() if p is point), None)
        if old == name:
            return
        if old is not None:
            del self.P[old]
        other = self.P.get(name)
        if other is not None:
            other.name = name + "_lost"
            while other.name in self.P:
                other.name += "_"
            self.P[other.name] = other
        self.P[name], point.name = point, name

    def tied(self, a, b):
        """A stick holds these two points together."""
        return any((s.a is a and s.b is b) or (s.a is b and s.b is a) for s in self.sticks)

    def refit(self):
        """Where his trunk ends now: he was cut in two, or is whole again."""
        lower = self.bone(TORSO_BONES[1])
        self._neck = self.bone(TORSO_BONES[0]).a
        self._pelvis = self.trunk_end
        self._lower = [p for p in self.torso_points if p.name in self._hips] or [self._pelvis]
        self.halved = not self.connected(lower) or lower.span[1] < 1.0

    @property
    def trunk_end(self):
        """The lower end of his trunk, whatever is left of it: his pelvis, if he is whole."""
        lower = self.bone(TORSO_BONES[1])
        return lower.b if self.connected(lower) else self.bone(TORSO_BONES[0]).b

    def mine(self):
        """Every point of his own body: none of a part that came off."""
        return {p for b in self.bones if self.connected(b) for p in (b.a, b.b)} | set(self.torso_points)

    def _fit_thickness(self):
        """No bone is thicker against the floor than the standing pose allows. A shoe is drawn
        wide across its slanted bone; taken as thickness (physics rule 6), that would hold the
        toe off the floor and tip it up."""
        for b in self.bones:
            dx, dy = b.b.x - b.a.x, b.b.y - b.a.y
            n = math.hypot(dx, dy)
            if abs(dx) < 1e-6:
                continue
            gap = self.world.bottom - max(b.a.y, b.b.y)     # under its lower end
            gap = max(gap, min(b.a.r, b.b.r))
            b.stick.half_width = min(b.stick.half_width, gap * n / abs(dx))

    def go_limp(self, limp, held=True, tone=0.0):
        """Set how his joints turn: limp ones drag, hips and shoulders give (play), and nothing holds
        his neck and back up. tone: 0..1, how tense his muscles still are, limp. Front
        view: while he is held up by himself his legs keep to FRONT_LIMITS; getting up (held
        False) they have the rig's whole ranges, so he can kneel. A part cut off is limp."""
        self.limp = limp
        for s, b, stiffness in self._tone:
            s.stiffness = 0.0 if limp or not self.connected(b) else stiffness
        for s in self.sticks:
            s.firm = limp and s.stiffness >= 1.0
        for b in self.bones:
            slack = limp or not self.connected(b) or b.span[0] > 0.0     # nothing holds a break
            special = self._slumped if slack else self._held if held else {}
            play = self.play(b)
            for j in b.joints:
                lo, hi = special.get(j, j.range)
                if slack and self.view == "side":
                    lo, hi = self._slump(b, j, lo, hi)
                j.set_range(lo - play, hi + play)
                if not slack:
                    j.drag, j.end_drag, j.damping, j.brake = JOINT_FRICTION, 1.0, 0.0, 0.0
                    continue
                j.drag, j.end_drag, j.damping = LIMP_DRAG, LIMP_END_DRAG, LIMP_DAMPING
                j.brake = tone * NM * TONE.get(_part(b.name), 0.0) if tone and self.connected(b) else 0.0

    def _slump(self, bone, joint, lo, hi):
        """The range (lo, hi) of a joint of his back or hips, seen from the side, when he is limp."""
        f = self.facing
        if bone.name == TORSO_BONES[1]:
            back, ahead = (math.radians(v) for v in LIMP_BACK)
            a, b = sorted((joint.rest - f * ahead, joint.rest + f * back))
            return max(lo, a), min(hi, b)
        if bone.name.startswith("thigh"):
            more = math.radians(LIMP_LOIN)
            return (lo - more, hi) if f > 0 else (lo, hi + more)
        return lo, hi

    def play(self, bone):
        """rad the joint of this bone may turn past the rig's range just now, unharmed."""
        ball = BALL_PLAY[self.view].get(_part(bone.name), 0.0) if self.limp and bone.span[0] == 0.0 else 0.0
        return ball + (self.loose if self.connected(bone) else 0.0)

    def _mine(self):
        """Every point still joined to him; mirrors the images and joint ranges of those
        bones on the way (a mirrored body bends the other way)."""
        mine = set(self.torso_points)
        for b in self.bones:
            if self.connected(b):
                mine.update((b.a, b.b))
                b.flip = self.facing < 0
                for j in b.joints:
                    j.mirror()
        return mine

    def turn(self, facing, axis=None):
        """Side view: look right (+1) or left (-1) by mirroring everything still joined to him
        about x = axis (None: his pelvis), with its speed and joint ranges. Only for a body that
        is upright: lying, nobody can do that. A front view has no other side, so nothing
        happens there. Returns True if he turned."""
        if self.view != "side" or facing == self.facing:
            return False
        self.facing = facing
        if axis is None:
            axis = self._pelvis.x
        for p in self._mine():
            p.x, p.px = 2.0 * axis - p.x, 2.0 * axis - p.px
        return True

    def bone(self, name):
        """The bone of this name; of one in pieces, the piece nearest to him."""
        return self._by_name[name]

    def piece(self, bone, whole):
        """Of a bone that may be in pieces, the one that fraction `whole` of all of it lies on. What came off him is never
        his again, though he may have grown another."""
        there = [b for b in self.bones if b.name == bone.name and b.span[0] <= whole <= b.span[1] and (b.piece or not bone.piece)]
        return bone if bone in there else next(iter(there), bone)

    @staticmethod
    def top_of(bone):
        """The topmost bone it still hangs on: the root, or the first of a part cut off."""
        while bone.parent is not None and bone.attached:
            bone = bone.parent
        return bone

    @staticmethod
    def connected(bone):
        """Still joined to the body: attached all the way up to the root (a shin whose thigh
        was cut off is attached to the thigh, but not connected)."""
        while bone.parent is not None:
            if not bone.attached:
                return False
            bone = bone.parent
        return True

    def has_head(self):
        """His head is still on him: a stump of the neck is none."""
        head = self.bone(HEAD_BONE)
        return self.connected(head) and head.span[1] > CHIN

    def trunk_up(self):
        """Head (still on) well above the pelvis: he stands, kneels or sits up."""
        head = self.bone(HEAD_BONE)
        return self.has_head() and self._pelvis.y - head.b.y > self._upright_rise

    def upright(self):
        """On his feet: trunk up, and hips near standing height (sitting up does not count)."""
        hips = self.world.bottom - sum(p.y for p in self._lower) / len(self._lower)
        return self.trunk_up() and hips > self.stand_hip_gap * UPRIGHT_HIPS

    @staticmethod
    def is_in_subtree(bone, root):
        while bone is not None:
            if bone is root:
                return True
            bone = bone.parent
        return False

    def nearest_bone(self, x, y, among=None):
        """(bone, dist, t): the bone a click at (x, y) lands on, as the player sees it: of those whose flesh is there
        the one drawn on top (highest layer), else the one with the nearest skin. dist: px from (x, y) to its skin, negative =
        inside; t = 0..1 along a -> b. among: only these of its bones. None, inf: nothing is left of them.
        Without a flesh map (papa.skin reads that) each bone has a flat-ended hit box: its a -> b segment stretched hit_extend
        (past a, past b) px, hit_width wide. Where boxes overlap, the bone drawn on top
        (highest layer; on a tie, the one the point is deeper in) wins. Outside every box,
        the bone with the nearest surface (hit_width/2 around a -> b) wins. dist: from (x, y) to that box or
        surface."""
        if self.skin is not None:
            return self.skin.nearest(x, y, among)
        top, td, tt = None, 0.0, 0.0
        near, nd, nt = None, float("inf"), 0.0
        for bn in self.bones if among is None else among:
            ax, ay = bn.a.x, bn.a.y
            dx, dy = bn.b.x - ax, bn.b.y - ay
            half = bn.hit_width * 0.5
            length = math.hypot(dx, dy)
            if length > 1e-9:
                ux, uy = dx / length, dy / length
                s = (x - ax) * ux + (y - ay) * uy
                ea, eb = bn.hit_extend
                box = max(abs((y - ay) * ux - (x - ax) * uy) - half, -ea - s, s - length - eb)
                if box <= 0.0 and (top is None or bn.layer > top.layer
                                   or (bn.layer == top.layer and box < td)):
                    top, td, tt = bn, box, max(0.0, min(1.0, s / length))
            d, t = seg_dist(x, y, ax, ay, bn.b.x, bn.b.y)
            d -= half
            if d < nd:
                near, nd, nt = bn, d, t
        if top is not None:
            return top, td, tt
        return near, nd, nt

    def torso_centre(self):
        ps = self.torso_points
        n = float(len(ps))
        return sum(p.x for p in ps) / n, sum(p.y for p in ps) / n

    def detach(self, bone):
        """Cut bone off its parent at bone.a. Returns the new point that now ends the cut
        part at the joint, or None if the bone is the root or already cut off."""
        if not bone.attached or bone.parent is None:
            return None
        old = bone.a
        owned = set(bone.joints) | set(bone.soft)
        part = self._part_beyond(bone.b, old, owned)
        if bone.parent.a in part or bone.parent.b in part:
            raise ValueError("rig: %r is tied to its parent by a joint or soft stick it does not own"
                             % bone.name)

        w = self.world
        for j in bone.joints:
            w.remove_joint(j)
            self.joints.remove(j)
        for s in bone.soft:
            w.remove_stick(s)
            self.sticks.remove(s)
        bone.joints, bone.soft = [], []

        new = self._split_point(old)
        for b in self.bones:
            if self.is_in_subtree(b, bone):
                b.a = new if b.a is old else b.a
                b.b = new if b.b is old else b.b
        for s in self.sticks:
            if s.a is old and s.b in part:
                s.a = new
            elif s.b is old and s.a in part:
                s.b = new
        for j in list(self.joints):
            others = [p for p in (j.a, j.b, j.c) if p is not old]
            if len(others) == 3 or not any(p in part for p in others):
                continue
            if all(p in part for p in others):
                j.a, j.b, j.c = [new if p is old else p for p in (j.a, j.b, j.c)]
            else:  # spans the cut but nobody owns it: drop it rather than glue the part back
                w.remove_joint(j)
                self.joints.remove(j)
        bone.attached = False
        return new

    def drop(self, bones):
        """Nothing is left of these bones (cut off already): they leave the world, and what hangs from them comes loose. bone()
        still answers for them, and they are not connected."""
        bones = set(bones)
        for b in self.bones:
            if b.attached and b.parent in bones and b not in bones:
                self.detach(b)
        self.bones = [b for b in self.bones if b not in bones]
        self.gone += sorted(bones, key=lambda b: b.name)
        for b in self.bones[::-1]:          # of one in pieces, what is left answers
            if self._by_name[b.name] in bones:
                self._by_name[b.name] = b
        used = {p for b in self.bones for p in (b.a, b.b)} | set(self.torso_points)
        for s in {b.stick for b in bones}:
            self.world.remove_stick(s)
            self.sticks.remove(s)
        held = [s for s in self.sticks if s.a not in used or s.b not in used]
        while True:                         # hips that came off with them are no bone's end: they stay with what they are tied to
            more = {p for s in held if s.a in used or s.b in used for p in (s.a, s.b)} - used
            if not more:
                break
            used |= more
        for p in [p for p in self.P.values() if p not in used]:
            self.world.remove_point(p)
        self.sticks = [s for s in self.sticks if s in self.world.sticks]
        self.joints = [j for j in self.joints if j in self.world.joints]
        here = set(self.world.points)
        self.P = {name: p for name, p in self.P.items() if p in here}

    def _part_beyond(self, start, cut, skip):
        """Points reachable from start through the body's sticks and joints without passing
        through the cut point, ignoring the constraints in skip."""
        adj = {}
        links = [(s, (s.a, s.b)) for s in self.sticks] + [(j, (j.a, j.b, j.c)) for j in self.joints]
        for c, pts in links:
            if c in skip:
                continue
            pts = [p for p in pts if p is not cut]
            for p in pts:
                adj.setdefault(p, []).extend(q for q in pts if q is not p)
        part, todo = {start}, [start]
        while todo:
            for q in adj.get(todo.pop(), ()):
                if q not in part:
                    part.add(q)
                    todo.append(q)
        return part

    def _split_point(self, old):
        """A new point on top of old, same velocity; the two share old's mass."""
        name = old.name + "_cut"
        while name in self.P:
            name += "_"
        mass = 0.0 if old.inv_mass == 0.0 else 1.0 / old.inv_mass
        new = self.world.add_point(name, old.x, old.y, mass * 0.5, old.r)
        new.px, new.py = old.px, old.py
        if mass:
            old.inv_mass = new.inv_mass
        self.P[name] = new
        return new
