"""His internal organs: where they lie in each view, what reaches them and what losing them does.

Pure simulation (no Ren'Py). Injury.organs is one Organs, new with every body. A bullet hurts every
organ its path crosses (papa.ballistics calls shot), a blade those as deep as it goes and a crushing
blow those under it (papa.injury calls cut and crush). papa.injury makes the outcome his: bleeding
inside, breath, and what his mind can still do.

    harm[name]      0 whole .. 1 destroyed; only papa.mending mends an organ
    flow()          blood lost per s inside him
    air             1 .. 0: oxygen in his blood; papa.breathing fills it and lets it run out
    jolts           what blows to the head did to his brain, added up: torn veins and swelling
    pressure        0 .. 1: of that blood and swelling in his skull; it clouds him, puts him out and kills
    cap()           0..1: how clear his mind can be with these organs
    death()         what kills him now, a key of DEATHS, or None
    diagnoses()     plain English, worst first
    mute            he cannot speak
At the Minimal level only a bullet reaches inside him, and only his brain: a headshot kills at every level.
"""
import collections
import math

Organ = collections.namedtuple("Organ", "label tough bleeds pain bruise wound")
Organ.__doc__ = """tough: damage reaching it that destroys it; bleeds: blood per s lost when it is
destroyed (torn half as wide it loses a quarter of that); pain: trauma per point of damage; bruise, wound: what is wrong with it, hurt a little and badly."""

ORGANS = collections.OrderedDict((      # the deadliest first
    ("brain", Organ("brain", 6.0, 0.0, 0.0, "Brain bleed", "Destroyed brain")),
    ("heart", Organ("heart", 6.0, 0.05, 4.0, "Bruised heart", "Ruptured heart")),
    ("neck_cord", Organ("spinal cord", 10.0, 0.0, 0.0, "Bruised neck", "Severed neck cord")),
    ("aorta", Organ("aorta", 18.0, 0.11, 2.0, "Leaking artery", "Torn main artery")),
    ("throat", Organ("throat", 18.0, 0.045, 4.0, "Bruised throat", "Torn throat")),
    ("lung_L", Organ("left lung", 38.0, 0.014, 2.5, "Bruised left lung", "Collapsed left lung")),
    ("lung_R", Organ("right lung", 38.0, 0.014, 2.5, "Bruised right lung", "Collapsed right lung")),
    ("liver", Organ("liver", 34.0, 0.020, 2.5, "Bruised liver", "Torn liver")),
    ("spleen", Organ("spleen", 20.0, 0.014, 2.5, "Bruised spleen", "Ruptured spleen")),
    ("spine", Organ("spine", 10.0, 0.0, 4.0, "Bruised spine", "Severed spine")),
    ("kidney_L", Organ("left kidney", 20.0, 0.009, 5.0, "Bruised left kidney", "Torn left kidney")),
    ("kidney_R", Organ("right kidney", 20.0, 0.009, 5.0, "Bruised right kidney", "Torn right kidney")),
    ("stomach", Organ("stomach", 30.0, 0.006, 4.0, "Bruised stomach", "Pierced stomach")),
    ("guts", Organ("intestines", 45.0, 0.010, 4.0, "Bruised gut", "Pierced intestines")),
    ("leg_artery_L", Organ("thigh artery", 28.0, 0.016, 1.0, "Leaking thigh artery", "Torn thigh artery")),
    ("leg_artery_R", Organ("thigh artery", 28.0, 0.016, 1.0, "Leaking thigh artery", "Torn thigh artery")),
    ("arm_artery_L", Organ("arm artery", 28.0, 0.008, 1.0, "Leaking arm artery", "Torn arm artery")),
    ("arm_artery_R", Organ("arm artery", 28.0, 0.008, 1.0, "Leaking arm artery", "Torn arm artery")),
))

# Where they lie: an ellipse in the frame of a bone. t, rt: along it, in its lengths (a -> b);
# u, ru: across it, in half its widths, + toward where he looks (front view: screen right, his left).
# fills: how much of him it fills across the screen there, so its share of what goes through its outline.
# Two names: the pair of them, one behind the other; what goes in meets the last, on the side he shows us.
Place = collections.namedtuple("Place", "names bone t rt u ru fills")


def _place(names, bone, t, rt, u, ru, fills=1.0):
    return Place(names if isinstance(names, tuple) else (names,), bone, t, rt, u, ru, fills)


PLACES = {
    "side": (
        _place("brain", "head", 1.13, .38, -.10, .57),
        _place("brain", "head", .82, .20, -.34, .30, .7),       # the small one at the back ...
        _place("brain", "head", .56, .24, -.16, .14, .5),       # ... and its stem
        _place("throat", "head", .06, .20, .27, .18, .6),
        _place("neck_cord", "head", .06, .20, -.19, .12, .35),
        _place(("lung_L", "lung_R"), "torso_upper", .94, .59, .30, .75),
        _place("heart", "torso_upper", 1.06, .29, .55, .33),
        _place("spine", "torso_upper", .75, .80, -.48, .12, .25),
        _place("liver", "torso_lower", .30, .11, .45, .50, .7),
        _place("stomach", "torso_lower", .33, .11, .40, .40, .5),
        _place("spleen", "torso_lower", .28, .07, -.10, .30, .3),
        _place(("kidney_L", "kidney_R"), "torso_lower", .40, .09, -.35, .20, .5),
        _place("guts", "torso_lower", .63, .20, .35, .65),
        _place("aorta", "torso_lower", .36, .29, -.10, .10, .15),
        _place("spine", "torso_lower", .45, .40, -.48, .12, .25),
    ),
    "front": (
        _place("brain", "head", 1.09, .44, 0.0, .80),
        _place("brain", "head", .48, .22, 0.0, .30, .7),
        _place("throat", "head", .08, .20, 0.0, .30, .6),
        _place("neck_cord", "head", .08, .20, 0.0, .15, .35),
        _place("lung_L", "torso_upper", .94, .59, .50, .38),
        _place("lung_R", "torso_upper", .94, .59, -.50, .38),
        _place("heart", "torso_upper", 1.06, .29, .15, .28),
        _place("spine", "torso_upper", .75, .80, 0.0, .12, .25),
        _place("liver", "torso_lower", .30, .11, -.35, .50, .7),
        _place("stomach", "torso_lower", .33, .11, .30, .35, .5),
        _place("spleen", "torso_lower", .28, .07, .72, .20, .3),
        _place("kidney_L", "torso_lower", .40, .09, .45, .18, .5),
        _place("kidney_R", "torso_lower", .40, .09, -.45, .18, .5),
        _place("guts", "torso_lower", .63, .20, 0.0, .75),
        _place("aorta", "torso_lower", .36, .29, .03, .08, .15),
        _place("spine", "torso_lower", .45, .40, 0.0, .12, .25),
    ),
}
for _view, _places in list(PLACES.items()):     # the great arteries of the limbs, along their bones
    PLACES[_view] = _places + tuple(
        _place("%s_artery_%s" % (limb, s), "%s_%s" % (bone, s), .5, .5, 0.0, .3, .35)
        for limb, bone in (("leg", "thigh"), ("arm", "upper_arm")) for s in "LR")
HOUSE = {name: p.bone for p in PLACES["side"] for name in p.names}      # organ -> a bone it is in
HOUSES = frozenset(HOUSE.values())
LIMB_ARTERIES = frozenset(name for name in HOUSE if "_artery_" in name)
CORDS = ("neck_cord", "spine")
FAINT = 0.02                # harm under this has healed
TRUNK = ("head", "torso_upper", "torso_lower")      # one thing, however its bones overlap; blows crush organs in these

# blades
DEPTH_PER = 1.3             # px of flesh that a blow with a blade is good for per point of damage ...
BONE_DEPTH = {"head": 14.0, "torso_upper": 7.0, "torso_lower": 0.0}     # ... less what skull or ribs take ...
LIMB_DEPTH = 5.0            # ... or the bone of a limb
DEEPER = 0.6                # s: cuts into one part this close together go deeper each time (a saw)
# crushing blows
CRUSH_FROM = 35.0           # damage of a blow that reaches no organ yet
CRUSH_TOUGH = 60.0          # damage above that which destroys an organ, whichever it is
CRUSH_DEPTH = 32.0          # px under the blow
CRUSH_REST = 0.5            # what the organs behind the first take of it
UNCRUSHED = ("spine", "neck_cord", "aorta")      # blows break the spine by papa.injury's rules; vessels give

# A blast's pressure wave goes through him whole. Damage of the blast at his trunk ...
WAVE_LUNGS = (35.0, 60.0)   # ... that his lungs take unharmed, and how much more destroys them ...
WAVE_HEART = (120.0, 120.0)         # ... and his heart
# A shaken brain. The knock (injury.on_head) is to scale: 25 rad/s^2 of twist to a point, so a boxer's punch
# (6,300) is about 250 and the 10,000 that tears veins under the skull is 400. What is torn or bruised stays so.
JOLT_FROM = 200.0           # knock a brain takes unharmed (one hurt already gets more of it: concussion)
JOLT_PER = 600.0            # knock above that for one whole jolt
BLEEDS_FROM = 1.0           # jolts from which it goes on bleeding and swelling
FILLS_IN = 45.0             # s in which one jolt more than that fills his skull (in life: hours) ...
FILLS_FASTEST = 8.0         # ... and never faster
WRECKED = 4.0               # jolts that kill at once
PRESSURE_CLOUDS, PRESSURE_OUT = 0.3, 0.7        # his mind: unlimited .. none
SEEP_TIME = 20.0            # s in which 2/3 of the blood lost into broken bones and bruises is gone

SERIOUS = 0.35              # harm from which an organ is not just bruised
FATAL = {"brain": 0.6, "heart": 0.7}        # harm that stops it
# His heart stands still, and his brain lives on what oxygen it has: 10 to 15 s of acting on purpose, by the FBI's
# "Handgun Wounding Factors and Effectiveness"; about 10 s with a large hole in the heart (Karger 1999)
SINKS_FROM = 4.0            # s from then until it tells on him ...
SINKS = 10.0                # ... until he is out ...
ARREST = 14.0               # ... and until he is dead
LUNG_LEAK = 1.0 / 45.0      # harm per s a badly hurt lung collapses by
AIR_OUT, AIR_CLEAR = 0.35, 0.8      # his mind: none .. unlimited
CLOTS = 40.0                # s in which a bruised organ loses 2/3 of its flow; a torn one never does
LEVEL_FLOW = {"standard": 1.0, "max": 1.4}      # a level that is not here spares his organs ...
ALWAYS_SHOT = ("brain",)    # ... but these from a bullet
FLOW_END = 0.0004           # blood per s: less than this has stopped

DEATHS = ("brain", "heart", "neck", "blood", "air", "water", "burns", "command")     # (the last is the admin console's)


def depth(name, amount):
    """px a blade that does `amount` damage goes into the bone of this name, if nothing stops it."""
    return amount * DEPTH_PER - BONE_DEPTH.get(name, LIMB_DEPTH)


def _frame(body, bone):
    """(x, y, ux, uy, nx, ny, length, half): the bone's frame: a, along it, across it toward where he
    looks, and its size."""
    dx, dy = bone.b.x - bone.a.x, bone.b.y - bone.a.y
    length = math.hypot(dx, dy) or 1.0
    ux, uy = dx / length, dy / length
    side = (-1.0 if bone.name == "head" else 1.0) * (-1.0 if bone.flip else 1.0)     # its bone runs up
    return bone.a.x, bone.a.y, ux, uy, uy * side, -ux * side, length, bone.width * 0.5


def outlines(body):
    """[(Place, x, y, along (x, y), across (x, y))]: every organ still on him as an ellipse in the
    room: its centre and its two half axes."""
    out = []
    for place in PLACES[body.view]:
        bone = body.bone(place.bone)
        if body.connected(bone):
            x, y, ux, uy, nx, ny, length, half = _frame(body, bone)
            t, u = place.t * length, place.u * half
            rt, ru = place.rt * length, place.ru * half
            out.append((place, x + ux * t + nx * u, y + uy * t + ny * u,
                        (ux * rt, uy * rt), (nx * ru, ny * ru)))
    return out


def crossed(body, x0, y0, x1, y1, bones):
    """[(fraction of the way, Place)], nearest first: the organs whose outline the segment meets; bones: as in inside."""
    return [(near, place) for near, _far, place in inside(body, x0, y0, x1, y1, bones)]


def inside(body, x0, y0, x1, y1, bones, shapes=None):
    """[(fraction, fraction, Place)], nearest first: from where to where the segment is in the outline of an organ. bones: the
    names of those it goes into: what is in a limb, or in the trunk, that is only behind or before them is not in its way.
    shapes: outlines(body), if they are known."""
    found, trunk = [], any(name in TRUNK for name in bones)
    for place, x, y, (ax, ay), (bx, by) in shapes or outlines(body):
        if not (trunk if place.bone in TRUNK else place.bone in bones):
            continue
        aa, bb = ax * ax + ay * ay, bx * bx + by * by
        # with the ellipse as the unit circle: from p, going d
        px, py = ((x0 - x) * ax + (y0 - y) * ay) / aa, ((x0 - x) * bx + (y0 - y) * by) / bb
        dx, dy = ((x1 - x0) * ax + (y1 - y0) * ay) / aa, ((x1 - x0) * bx + (y1 - y0) * by) / bb
        a, b, c = dx * dx + dy * dy, px * dx + py * dy, px * px + py * py - 1.0
        root = b * b - a * c
        if a < 1e-12 or root < 0.0:
            continue
        near, far = (-b - math.sqrt(root)) / a, (-b + math.sqrt(root)) / a
        if far >= 0.0 and near <= 1.0:
            found.append((max(0.0, near), min(1.0, far), place))
    found.sort(key=lambda f: f[0])
    return found


class Organs(object):
    FAINTS = 0.3                # air at which he is out, and far from dead

    def __init__(self, arena, body):
        self.arena, self.body = arena, body
        self.harm = dict.fromkeys(ORGANS, 0.0)
        self.air = 1.0
        self.stopped = None         # clock at which his heart stopped
        self._flow = {}             # name -> blood per s
        self._cuts = {}             # Bone -> (clock, damage) of the last cut into it
        self.jolts = self.pressure = 0.0
        self._seeping = 0.0         # blood on its way into his flesh

    @property
    def mute(self):
        return self.harm["throat"] >= SERIOUS

    @property
    def _torn(self):
        """Whether this level tears his organs."""
        return self.arena.level in LEVEL_FLOW

    # --- what reaches them: each returns the trauma he feels of it --------------------------
    def shot(self, x0, y0, x1, y1, power, bones):
        """A bullet went along the segment, into the bones of these names; power(s): the damage it could do at fraction s."""
        return self._reach((place, power(s)) for s, place in crossed(self.body, x0, y0, x1, y1, bones)
                           if self._torn or place.names[0] in ALWAYS_SHOT)

    def cut(self, bone, t, amount, vx, vy):
        """A blade did `amount` at (bone, t), going along (vx, vy)."""
        speed = math.hypot(vx, vy)
        if not self._torn or bone.name not in HOUSES or not speed:
            return 0.0
        at, before = self._cuts.get(bone, (-1e9, 0.0))
        total = amount + (before if self.arena.now - at <= DEEPER else 0.0)
        self._cuts[bone] = (self.arena.now, total)
        deep = depth(bone.name, total)
        if deep <= 0.0:
            return 0.0
        return self._reach((place, amount * (1.0 - s)) for s, place in self._under(bone, t, vx / speed, vy / speed, deep))

    def stab(self, bone, amount, cuts):
        """A blade in him went on (papa.blades.Cuts), which did `amount`: each organ gets what was done inside it. An edge does
        there what the spot of it does that is deepest in."""
        if not self._torn or bone.name not in HOUSES:
            return 0.0
        if cuts.lanes:
            shapes, before, now = outlines(self.body), {}, {}
            for (x0, y0), was, at in cuts.lanes:
                for (x, y), deepest in ((was, before), (at, now)):
                    for near, far, place in inside(self.body, x0, y0, x, y, (bone.name,), shapes):
                        deepest[place] = max(deepest.get(place, 0.0), (far - near) * math.hypot(x - x0, y - y0))
            return self._reach((place, px - before.get(place, 0.0)) for place, px in now.items())
        return self._reach((place, amount * DEPTH_PER * (far - near))
                           for near, far, place in inside(self.body, cuts.x0, cuts.y0, cuts.x1, cuts.y1, (bone.name,)))

    def crush(self, bone, t, amount, vx, vy):
        """A blunt blow or a blast did `amount` at (bone, t), pushing along (vx, vy)."""
        amount -= CRUSH_FROM
        if not self._torn or bone.name not in TRUNK or amount <= 0.0:
            return 0.0
        speed = math.hypot(vx, vy)
        if speed:
            under = [place for _s, place in self._under(bone, t, vx / speed, vy / speed, CRUSH_DEPTH)]
        else:                       # from nowhere in particular: what lies nearest
            x, y = bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t
            under = [o[0] for o in sorted(outlines(self.body), key=lambda o: math.hypot(o[1] - x, o[2] - y))
                     if o[0].bone == bone.name and o[0].names[0] not in UNCRUSHED][:1]
        hits, met = [], []
        for place in [p for p in under if p.names[0] not in UNCRUSHED]:
            if place.names not in met:
                met.append(place.names)
            hits.append((place, amount * CRUSH_REST ** met.index(place.names)))
        return self._reach(hits, CRUSH_TOUGH)

    def shake(self, knock):
        """A knock to the head (injury.on_head) shook his brain."""
        if self._torn:
            self.jolts += max(0.0, knock - JOLT_FROM) / JOLT_PER

    def wave(self, amount):
        """A blast that did `amount` at his trunk went through him."""
        if self._torn:
            for names, (spared, tough) in ((("lung_L", "lung_R"), WAVE_LUNGS), (("heart",), WAVE_HEART)):
                for name in names:
                    self._hurt(name, amount - spared, tough)

    def pierce_lung(self):
        """A broken rib went into one, the better one."""
        if self._torn:
            self._hurt(min(("lung_L", "lung_R"), key=self.harm.get), SERIOUS, 1.0)

    def seep(self, blood):
        """He loses this much blood into his own flesh, over the next while."""
        if self._torn:
            self._seeping += blood

    def _under(self, bone, t, ux, uy, depth):
        """The organs within depth px of his skin at (bone, t), going in along (ux, uy)."""
        half = bone.width * 0.5
        x = bone.a.x + (bone.b.x - bone.a.x) * t - ux * half
        y = bone.a.y + (bone.b.y - bone.a.y) * t - uy * half
        return crossed(self.body, x, y, x + ux * depth, y + uy * depth, (bone.name,))

    def _reach(self, hits, tough=None):
        """One blow reached these [(Place, amount)]. An organ of several shapes is hurt once: where it got the most."""
        most = {}
        for place, amount in hits:
            best = most.get(place.names)
            if best is None or amount * place.fills > best[1] * best[0].fills:
                most[place.names] = place, amount
        return sum(self._meet(place, amount, tough) for place, amount in most.values())

    def _meet(self, place, amount, tough=None):
        """`amount` damage reaches the outline of place; tough: see Organ, if not its own."""
        amount *= place.fills
        if amount <= 0.0:
            return 0.0
        name = place.names[-1]
        self._hurt(name, amount, tough or ORGANS[name].tough)
        return amount * ORGANS[name].pain

    def _hurt(self, name, amount, tough):
        """The organ takes `amount` damage, of which `tough` destroys it."""
        if amount <= 0.0:
            return
        organ = ORGANS[name]
        harm = self.harm[name] = min(1.0, self.harm[name] + amount / tough)
        self._flow[name] = max(self._flow.get(name, 0.0), organ.bleeds * harm * harm * LEVEL_FLOW.get(self.arena.level, 0.0))
        if name == "heart" and self.stopped is None and harm >= FATAL[name]:
            self.stopped = self.arena.now

    def _badly(self, name):
        """Whether it is torn, not just bruised. A cord still works until it is through."""
        return self.harm[name] >= (1.0 if name in CORDS else SERIOUS)

    # --- what losing them does --------------------------------------------------------------
    def update(self, dt):
        """Once per frame."""
        for name, flow in list(self._flow.items()):
            if self.harm[name] < SERIOUS:
                flow *= math.exp(-dt / CLOTS)
            if flow < FLOW_END:
                del self._flow[name]
            else:
                self._flow[name] = flow
        self._seeping *= math.exp(-dt / SEEP_TIME)
        if self.jolts > BLEEDS_FROM:
            self.pressure = min(1.0, self.pressure + min(1.0 / FILLS_FASTEST, (self.jolts - BLEEDS_FROM) / FILLS_IN) * dt)
        for lung in ("lung_L", "lung_R"):
            if SERIOUS <= self.harm[lung] < 1.0:
                self.harm[lung] = min(1.0, self.harm[lung] + LUNG_LEAK * dt)

    def severed(self, bone):
        """The limb went through this bone: papa.blood pours its great artery out of the stump from now on."""
        for name, home in HOUSE.items():
            if home == bone.name and name in LIMB_ARTERIES:
                self._flow.pop(name, None)

    def mend(self, share):
        """So much of the harm goes (papa.mending); a heart that can beat again does."""
        left = 1.0 - share
        for table in (self.harm, self._flow):
            for name in table:
                table[name] = table[name] * left if table[name] * left > FAINT else 0.0
        self.jolts, self.pressure, self._seeping = self.jolts * left, self.pressure * left, self._seeping * left
        self.air += (1.0 - self.air) * share
        if self.harm["heart"] < FATAL["heart"]:
            self.stopped = None
        if share >= 1.0:
            self._flow, self._cuts = {}, {}

    def flow(self):
        still_his = (f for name, f in self._flow.items() if self.body.connected(self.body.bone(HOUSE[name])))
        return sum(still_his) + self.seeping

    @property
    def seeping(self):
        """Blood per s that goes into his own flesh, whatever his heart does."""
        return self._seeping / SEEP_TIME

    def breath(self):
        """0..1: what his lungs and his windpipe let through."""
        lungs = 1.0 - (self.harm["lung_L"] + self.harm["lung_R"]) / 2.0
        return lungs * (1.0 - 0.8 * self.harm["throat"])

    def cap(self):
        """0..1: how clear he can be at most."""
        heart = 1.0 if self.stopped is None else (SINKS - (self.arena.now - self.stopped)) / (SINKS - SINKS_FROM)
        air = (self.air - AIR_OUT) / (AIR_CLEAR - AIR_OUT)
        skull = (PRESSURE_OUT - self.pressure) / (PRESSURE_OUT - PRESSURE_CLOUDS)
        return max(0.0, min(1.0, heart, air, skull, 1.0 - self.harm["brain"]))

    def peril(self):
        """0..1: how near what is hurt in him is to killing him."""
        if self.stopped is not None:
            return 1.0
        return min(1.0, max(1.0 - self.air, self.pressure, *(self.harm[name] / fatal for name, fatal in FATAL.items())))

    def death(self):
        if self.harm["brain"] >= FATAL["brain"] or self.pressure >= 1.0 or self.jolts >= WRECKED:
            return "brain"
        if self.harm["neck_cord"] >= 1.0:
            return "neck"
        if self.stopped is not None and self.arena.now - self.stopped >= ARREST:
            return "heart"
        return "air" if self.air <= 0.0 else None

    def diagnoses(self):
        hurt = [(name, organ) for name, organ in ORGANS.items() if self.harm[name] > 0.0
                and self.body.connected(self.body.bone(HOUSE[name]))]
        skull = ["Bleeding in the skull"] if self.jolts > BLEEDS_FROM and self.body.has_head() else []
        return (skull + [o.wound for n, o in hurt if self._badly(n)]
                + [o.bruise for n, o in hurt if not self._badly(n)])

