"""What damage does to his body: impacts, weak limbs, broken bones, wrenched joints, concussion,
the torso's own injuries, stun and blood loss.

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks). It marks its
actor's body with body.injury, and papa.damage tells it of every hit, felt blow and cut.

For the rest of the game:
    strength(bone_name)   0..1, how well that bone's muscles still work
    fractured(bone_name)  broken until heal or respawn; a limb's joint also bends far too far
                          (head: the skull; torso_upper: the ribs)
    dislocated(bone_name) its joint is out: weak and slack until heal or respawn
    diagnoses()           plain-English strings of what is wrong with him now, worst first
    concussion            0..1+, fading: dazed, wakes slowly, the next knock counts more
    ribs                  how many are broken (0..RIBS)
    spine, neck, nose     True when broken: his legs are dead; he is; it bleeds
    winded                s left without breath
    organs                papa.organs.Organs: what the wounds and blows did inside him
    internal              blood lost per s inside him while his heart is strong
    mute                  he cannot speak
    cause                 what killed him, if not all of it together: a key of organs.DEATHS
    stun                  seconds left without control after a heavy blow
    pain                  papa.pain.Pain: what hurts him, by his wounds
    shock                 papa.shock.Shock: what all of it together does to him
    blood                 1 (full) to 0, where he dies (half of what he had)
    heart                 papa.heart.Heart: how it beats, and its trace
    circulation           papa.blood.Circulation: the pressure, and what bleeds
    stumps                the bones that end in a cut

He tells the brain of its share every frame: brain.fog (concussion), brain.breath, brain.ache (what his wounds hurt) and
brain.clearest (how clear his mind can be). Pain never throws him down. What does is a blow that shakes all of him
(damage.SHAKES), a leg or a spine that no longer carries him, a knock to his head, or no blood or air.

A bone breaks by a blunt blow (papa.flesh.press), where a blade, bullet or blast destroyed it (papa.wounds), by the jolt
of a blast (PARTS.blow, or PARTS.total added up) or by its joint being forced past its range (BENDS). Which way it was
loaded counts: see _load. What his flesh no longer holds comes off (come_off, papa.sever).

Events: "detach", once per part that came off; "impact" (strength = px/s), once per crash, where he hit the room hardest; "fracture"
(strength = damage of the blow that did it, or BEND_STRENGTH): a bone broke or a joint came out.
"""
import collections
import math

from papa.behaviour import BREAK_DAMAGE
from papa.effects import STICKS
from papa import blood, breathing, cutting, damage, flex, heart, organs, pain, sever, shock, tearing, wounds
from papa.flesh import CELL, LETTERS, RIB_WIDTH, WHOLE
from papa.physics import GRAVITY, STEP, Drag, rel_angle, seg_dist, wrap

# part -> landing speed (m/s) that starts to hurt, damage per (m/s)^2 of a landing above that, damage of one
# blow that breaks it, blows added up that break it, damage that leaves its muscles useless.
# A landing hurts by its energy. So a hard floor breaks (flesh map, "What a fall does"): the skull at some 7 m/s, the neck
# under him at 5.5, ribs at 8, a straight arm at 5.5, a heel and a straight shin at 8.
Part = collections.namedtuple("Part", "lands_at lands_per blow total weak")
PARTS = {
    "head": Part(3.0, 2.1, 55.0, 160.0, 150.0),
    "torso_upper": Part(4.0, 1.6, 45.0, 170.0, 220.0),     # each time: a rib
    "torso_lower": Part(4.0, 1.6, 60.0, 170.0, 220.0),
    "upper_arm": Part(3.5, 1.1, 40.0, 110.0, 130.0),
    "forearm": Part(3.0, 1.0, 40.0, 100.0, 120.0),
    "hand": Part(4.0, 0.6, 35.0, 90.0, 100.0),
    "thigh": Part(4.0, 0.85, 40.0, 120.0, 140.0),
    "shin": Part(4.0, 0.5, 40.0, 110.0, 130.0),
    "foot": Part(4.0, 0.7, 35.0, 90.0, 100.0),
}
TORSO = ("torso_upper", "torso_lower")
LEGS = ("thigh", "shin", "foot")
JOINT_NAMES = {"upper_arm": "shoulder", "forearm": "elbow", "hand": "wrist", "thigh": "hip",
               "shin": "knee", "foot": "ankle"}

ROOM = ("floor", "wall", "ceiling")     # the surfaces of the impacts counted here
CRASH_WINDOW = 0.3          # s: impacts this close together are one crash (a landing, a slam)
OTHERS_DAMAGE = 0.6         # share of their damage for parts other than the worst of a crash
OTHERS_TRAUMA = 0.25        # share of their trauma in what he feels of a crash
MIN_ADD = 0.5               # damage too small to count

# kind of hit -> how much of its damage counts toward breaking the bone at once, and toward the
# blows that add up
Breaking = collections.namedtuple("Breaking", "once adds")
BREAKING = {"blast": Breaking(0.55, 0.55)}
PRESSING = ("blunt", "impact")          # these break what papa.flesh.press says
FACE = ("j", "k")           # the bone under his face, by its letter in papa.flesh
# a blow on a long bone counts this much toward breaking it: along the bone .. across it
ALONG, ACROSS = 0.6, 1.1
# landing on the end of a straight limb (or on his head) puts all of him on top of it
STACK_FROM = 0.75           # how straight: cosine of the worst angle in the chain
STACK_LOAD = 0.8            # added load when it is quite straight
PASSES_ON = {"foot": "shin", "hand": "forearm"}     # a landing on the first loads the second
NECK_STACK = 45.0           # damage of a landing or a blow straight down on the head that breaks the neck
AGAINST = 4.0               # px: a part this close to the floor or a wall is pressed on it
FRACTURE_STRENGTH = 0.05    # a broken limb, and everything hanging from it
DISLOCATED_STRENGTH = 0.15  # the same for a joint that is out
FRACTURE_SLACK = math.radians(60)   # how much further its joint bends, each way
MUSCLE = (0.25, 0.75)       # share of its flesh left where a limb is thinnest: no strength .. all of it
RECOVERY = 2.0              # hurt (not fractures) healing, damage per s

# A joint forced past its range: the deg it gives without harm, and the strain (rad x s beyond
# that) it takes. How far the solver lets it past grows with the load. The limits lie above what
# limp falls, being carried and his own muscles do (tests: Bending).
Bend = collections.namedtuple("Bend", "give strain")
BENDS = {part: Bend(math.radians(give), strain) for part, give, strain in (
    ("head", 10, 0.030), ("torso_lower", 15, 0.016), ("upper_arm", 15, 0.045), ("forearm", 12, 0.020),
    ("hand", 25, 0.014), ("thigh", 15, 0.010), ("shin", 12, 0.012), ("foot", 35, 0.018))}
STRAIN_FADE = 0.93          # of the strain is left after a step back within the give
MIN_STRAIN = 1e-5           # less is none
# The player's pull on a joint already at the end of its range stretches it too, though the
# solver does not let it turn further: rad per unit of torque (mass x px^2 / s^2)
STRETCH = 2.4e-8
AT_END = math.radians(3)    # this close to the end of its range a joint is at it
SNAP_ANGLE = math.radians(35)       # wrenched this far past the range the bone breaks; else it
                                    # is dislocated
WORST_ANGLE = math.radians(45)      # further counts no more: one step of it is a point that was
                                    # moved (out of a wall), not a load
BEND_STRENGTH = 40.0        # strength of its "fracture" event

# the head
CONCUSS_FROM = 100.0        # knock (trauma weighted by zone) that leaves no concussion ...
CONCUSS_PER = 400.0         # ... and how much more makes a full one (three hard punches in the face do)
CONCUSSION_MAX = 1.5
CONCUSSION_FADE = 45.0      # s for a full one to pass
CONCUSSION_SHOWS = 0.15     # less is not worth a diagnosis
SKULL_CONCUSSION = 0.5      # a broken skull adds
DAZE_PER = 250.0            # knock per s of stun
DAZE_MAX = 7.0
BONE_OF = {"k": "head", "r": "torso_upper", "p": "torso_lower"}      # tissue of papa.flesh -> the bone it breaks
NOSE_GIVES = 0.42           # of what the bone under a blow to the face takes: that breaks the nose

# the torso
RIBS = 4
RIBS_HOLD = 2               # broken ribs; the next go into his lungs
WIND_FROM = 20.0            # damage of a body blow that winds him
WIND_PER = 0.07             # s per damage
WIND_MAX = 4.0
FROM_BEHIND = 0.6           # damage.from_behind of a blow that counts as from behind
SPINE_BLOW = 40.0           # damage of a blow to the lower back, from behind
FLAT = 0.5                  # of a landing on his trunk bears on one place in it, his spine or an organ: the floor holds all of it
TRAUMA_KINDS = ("blunt", "impact", "blast")     # the kinds that wind him and crush what is inside

# Blood he loses into his own flesh, of all he has: by a broken bone (torso_upper: each rib), and by a blow
BREAK_BLOOD = {"head": 0.02, "torso_upper": 0.03, "torso_lower": 0.25, "upper_arm": 0.06, "forearm": 0.03,
               "hand": 0.0, "thigh": 0.20, "shin": 0.08, "foot": 0.01}
BRUISE_FROM = 10.0          # damage of a blow that bruises no deeper than the skin ...
BRUISE_BLOOD = 0.0006       # ... and blood lost per point above it

INTERNAL_SHOWS = 0.001      # blood lost per s inside him that his card names: a bruise is less

BLOW_WINDOW = 0.1           # s: contacts of one thing with one bone this close are one blow
MIN_BLOW = 1.0              # damage: a weaker blow does nothing

STUN_FROM = 50.0            # shaking (damage.SHAKES) below this leaves him in control
STUN_PER = 150.0            # shaking per second of stun
STUN_MAX = 4.0
SHAKEN = 0.35               # s in which 2/3 of it is gone: what meets him closer together adds up

BULLET_KICK, BLAST_KICK = 520.0, 700.0      # px/s of what these tear off him
NO_ENDS = (None, None)      # of a bone whose joints do not bend its picture
ONE_CRUSH = 0.3             # s in which what crushes more than one part of him is the same thing
CRUSH_KICK = 0.6            # of its speed, the bits of what a heavy thing crushes
BITS_FASTER = 2.5           # times these, at most, for what was destroyed many times over
FLUNG, FLUNG_MOST = 0.5, 90      # drops thrown for each cell that burst, and at most from one hit
MIST_LOOKS = 24             # cells of a part that burst which say where its mist is and of what
HALVED = 3.0                # s he is dead in once he is cut in two
INSIDE = {"n": ("brain",), "e": ("heart",), "l": ("lung_L", "lung_R"), "g": ("guts",)}   # tissue of papa.flesh -> organs
VITAL_SHARE = 0.5           # of an organ's cells gone: it is destroyed
SKULL_OPEN = 2              # cells of his skull gone: it is fractured

# He cannot die (papa.serums): what is left of his strength, breath and mind at the worst, more than behaviour.WAKE_AT needs;
# and the s for which what would have killed him puts him out.
SHORT_AIR = 0.7             # air left below which his strength goes with it
UNDYING, SPARED_OUT = 0.45, 3.5
LOOSE_STRENGTH = 0.06       # of his muscles, over joints that give way
LIVES_CLEAR = 0.6           # a dead body lives again from this clear a mind on (organs.cap)

NOSEBLEED = (0.003, 12.0)   # blood per s of a broken nose, and the s in which it loses 2/3 of that
WEAK_BLOOD, FULL_BLOOD = 0.19, 0.81     # muscles: none left .. full strength
OUT_BLOOD, CLEAR_BLOOD = 0.19, 0.69     # consciousness: none .. unlimited
# % of his skin on each part (the rule of nines doctors use), front and back
SKIN = {"head": 9.0, "torso_upper": 18.0, "torso_lower": 19.0, "upper_arm": 4.0, "forearm": 3.0, "hand": 2.0,
        "thigh": 9.0, "shin": 6.0, "foot": 3.0}
CHARRED = 570.0             # burn damage that burns a part as deep as it goes (all alight he takes 29 a second)
BURNT = 60.0                # % of his skin burnt that deep that kills


class _Crash(object):
    __slots__ = ("start", "done", "worst", "felt", "head", "zone")

    def __init__(self, start):
        self.start = start
        self.done = {}          # Bone -> damage this crash gave it
        self.worst = None       # (score, Bone) of the part that took it hardest
        self.felt = 0.0         # trauma given so far
        self.head = 0.0         # his head's share of it
        self.zone = None        # where the head met the room (damage.head_zone)


class Injury(object):
    def __init__(self, arena, actor):
        self.arena = arena
        self.actor = actor          # body and brain change on respawn: read them from here
        self._reset()

    def _reset(self):
        self.stun = 0.0
        self._shaken = (-1e9, 0.0)  # (clock, how much) of what shook him last
        self._clear = 1.0           # 0..1: how clear blood, air and organs leave him (_weaken_mind)
        self.concussion = 0.0
        self.ribs = 0
        self.spine = self.neck = self.nose = False
        self.winded = 0.0
        self._burns = {}            # Bone -> burn damage it took
        self.cause = None
        self._alive = True          # he was not broken when this frame began
        self.stumps = set()
        self.halved = None          # clock at which he was cut in two
        self._crushed = (-1e9, 0.0) # (clock, how many times over) of the last thing that crushed him
        self._carried = None        # (bone name, vx, vy): what a heavy thing tears off him and takes along
        self._blasts = []           # what blasts have still to do to him, a sheet of him each (papa.wounds.burst)
        self._kick = (0.0, 0.0)     # px/s of the last thing that tore flesh off him: what it tore flies that way
        self._centre = None         # where that was a blast: away from there then
        self._hurt = {}             # Bone -> damage still weakening it
        self._blows = {}            # Bone -> damage counted toward breaking it
        self._broken = set()        # fractured bones
        self._slack = set()         # bones whose joint was loosened
        self._out = set()           # bones whose joint is dislocated
        self._strain = {}           # Joint -> strain, while it is past its give
        self._contacts = {}         # (Bone, source) -> (clock, damage) of its last blow
        self._crash = None
        self._cracks_nose = False   # the last blow to his face was hard enough for that
        self._spared = set()        # what would have killed him since he cannot die: each puts him out once
        self._scars = {}            # letter of a bone, or name of an organ -> its cells gone that he has got over

    def on_new_body(self):
        """The actor's body was just replaced."""
        self._reset()
        body = self.actor.body
        body.injury = self
        self._set_frail()
        self.organs = organs.Organs(self.arena, body)
        self.heart = heart.Heart(self)
        self.circulation = blood.Circulation(body, self.arena.effects.frng, self.heart)
        self.tearing = tearing.Tearing(body)
        self.pain = pain.Pain(self)
        self.shock = shock.Shock(self)
        self.breathing = breathing.Breathing(self)

    def _set_frail(self):
        self.actor.brain.frail = self.arena.level == "minimal"

    # --- what others read -------------------------------------------------------------
    @property
    def internal(self):
        return self.organs.flow()

    @property
    def blood(self):
        return self.circulation.blood

    @blood.setter
    def blood(self, left):
        self.circulation.blood = left

    @property
    def burnt(self):
        """% of his skin burnt away."""
        return self.skin_burnt(None)

    def skin_burnt(self, deep):
        """% of his skin burnt; deep: how deep (0..1 of CHARRED) counts whole, None: by its depth."""
        return sum(SKIN[damage.part(bone.name)] * (bone.span[1] - bone.span[0])     # of a bone in pieces, its piece of the skin
                   * min(1.0, burn / CHARRED / (deep or 1.0)) for bone, burn in self._burns.items())

    def skin_alight(self):
        """0..1: how much of his skin is in flames now."""
        return min(1.0, sum(SKIN[damage.part(b.name)] * (b.span[1] - b.span[0]) for b in self.arena.fire.alight(self.actor.body)) / 100.0)

    def burn_of(self, bone_name):
        """0..1: how deep this bone is burnt."""
        return self._burns.get(self.actor.body.bone(bone_name), 0.0) / CHARRED

    @property
    def gagged(self):
        """What he is saying breaks off: his mouth went under water."""
        return self.breathing.under

    @property
    def mute(self):
        """He cannot speak."""
        return self.organs.mute or self.breathing.mute

    def strength(self, bone_name):
        """0..1: how well the muscles of this bone still work."""
        body = self.actor.body
        bone = body.bone(bone_name)
        if not body.connected(bone) or bone in self.stumps:
            return 0.0
        part = damage.part(bone_name)
        most = 1.0
        if (self.spine and part in LEGS) or (self.neck and bone_name == damage.HEAD_BONE):
            most = FRACTURE_STRENGTH
        limb = bone
        low, high = MUSCLE
        while limb is not None and limb.name not in TORSO:
            if limb.name != damage.HEAD_BONE:
                most = min(most, max(0.0, min(1.0, (body.flesh.muscle(limb.name) - low) / (high - low))))
            if limb in self._broken and limb.name != damage.HEAD_BONE:
                most = min(most, FRACTURE_STRENGTH)
            elif limb in self._out:
                most = min(most, DISLOCATED_STRENGTH)
            limb = limb.parent
        if bone_name == "torso_lower" and bone in self._broken:
            most = FRACTURE_STRENGTH
        hurt = self._hurt.get(bone, 0.0) / PARTS[part].weak
        serums = self.actor.serums
        if serums.on("loose"):
            most = min(most, LOOSE_STRENGTH)
        full = (self.blood - WEAK_BLOOD) / (FULL_BLOOD - WEAK_BLOOD)
        if serums.on("immortal"):
            full = max(UNDYING, full)
        if part in LEGS:
            full = min(1.0, full) * self._clear       # as he fades his legs give way first
        return min(most, max(0.0, 1.0 - hurt) * max(0.0, min(1.0, full)))

    def fractured(self, bone_name):
        return self.actor.body.bone(bone_name) in self._broken

    def dislocated(self, bone_name):
        return self.actor.body.bone(bone_name) in self._out

    def diagnoses(self):
        body = self.actor.body
        lost, broken, out = [], [], []
        lower = body.bone("torso_lower")
        halved = lower in self.stumps or not body.connected(lower)
        for bone in body.bones + body.gone:
            if bone.attached and bone.span[0] > 0.0:
                continue                    # the far half of a broken bone: named once
            if bone.name == "torso_lower" and halved:
                continue                    # that is "Cut in two"
            mine = body.bone(bone.name)
            if mine is not bone and body.connected(mine):
                continue                    # it came off and he has another
            part, _, side = bone.name.rpartition("_")
            if side not in ("L", "R"):
                part, side = bone.name, None
            where = " ".join(w for w in ({"L": "left", "R": "right"}.get(side), part.replace("_", " ")) if w)
            if not body.connected(bone):
                if not bone.attached and body.connected(bone.parent) and bone.parent not in self.stumps:
                    lost.append("Lost " + where)
            elif bone in self.stumps:
                lost.append("Lost " + where)
            elif side is not None and bone in self._broken:
                broken.append("Broken " + where)
            elif bone in self._out:
                out.append("Dislocated %s %s" % (where.split()[0], JOINT_NAMES[part]))
        torso = [body.bone(n) in self._broken for n in (damage.HEAD_BONE, "torso_lower")]
        inside, burnt = self.organs.diagnoses(), self.shock.burnt_skin()
        found = [(halved, "Cut in two"), (self.spine and not halved and "Severed spine" not in inside, "Broken back"),
                 (self.blood < CLEAR_BLOOD, "Severe blood loss"), (self.shock.level >= shock.SHOWS, "In shock"),
                 (burnt >= 1.0, "Burnt, %d%% of his skin" % burnt),
                 (torso[0], "Fractured skull"), (self.internal > INTERNAL_SHOWS, "Internal bleeding")]
        after = [(torso[1], "Broken pelvis"),
                 (self.ribs, "Broken rib" if self.ribs == 1 else "%d broken ribs" % self.ribs),
                 (self.concussion >= CONCUSSION_SHOWS, "Concussion")]
        inside = inside + self.breathing.diagnoses()
        minor = [(self.nose, "Broken nose"), (self.winded > 0.0, "Winded")]
        return (["Broken neck"] * self.neck + inside + [text for true, text in found if true] + lost + [text for true, text in after if true]
                + broken + out + [text for true, text in minor if true])

    def behind(self, bone, t, nx, ny):
        """What stands behind the spot (bone, t) against a push along (nx, ny), as blow_damage takes it:
        (backing, held). Pressed down his spine, a head has all of him behind it; pressed on the floor or a
        wall, any part has the room."""
        backing = damage.BACKING
        if bone.name == damage.HEAD_BONE and self.actor.body.connected(bone):
            backing += (1.0 - backing) * self._neck_load(bone, nx, ny)
        floor = self.arena.world.bottom
        left, right = self.arena.around((bone.a.x + bone.b.x) / 2.0)
        half = bone.hit_width / 2.0 + AGAINST
        x, y = bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t
        held = 0.0
        for push, gap in ((ny, floor - y), (nx, right - x), (-nx, x - left)):
            if gap <= half:
                held = max(held, push)
        return backing, held

    # --- told by papa.damage ----------------------------------------------------------
    def fresh_blow(self, bone, source, amount):
        """How much of a blow of `amount` by source is new: a thing that bounces and scrapes on
        a bone hits it once, as hard as its hardest contact. 0 when nothing worth counting."""
        now = self.arena.now
        since, done = self._contacts.get((bone, source), (now, 0.0))
        if now - since >= BLOW_WINDOW:
            since, done = now, 0.0
        if amount - done < MIN_BLOW:
            return 0.0
        self._contacts[(bone, source)] = (since, amount)
        return amount - done

    def on_hit(self, bone, t, amount, kind, vx=0.0, vy=0.0, touch=None):
        """A wound of `amount` at (bone, t); kind as it is at this level; (vx, vy): the way it
        pushed him, if known; touch: papa.flesh.Touch. (A bullet's way through him: on_pierce.)"""
        if amount <= 0.0 or bone in self.actor.body.gone:
            return
        self._hurt[bone] = self._hurt.get(bone, 0.0) + amount
        self.pain.struck(bone, t, kind)
        if kind in PRESSING:
            self._press(bone, t, amount, kind, vx, vy, touch)
        elif kind == "sharp":
            self._cut(bone, t, amount, vx, vy, touch)
        elif kind == "burn":
            self._scorch(bone, amount, touch)
        if not self.actor.body.connected(bone):
            return
        if kind == "burn":
            self._burn(bone, amount)
        if kind in BREAKING:
            self._batter(bone, t, amount, BREAKING[kind], self._load(bone, kind, vx, vy))
        if kind == "sharp":
            self._feel_inside(self.organs.stab(bone, amount, touch.cuts) if touch and touch.cuts else
                              self.organs.cut(bone, t, amount, vx, vy))
        if kind in TRAUMA_KINDS:
            self.organs.seep(max(0.0, amount - BRUISE_FROM) * BRUISE_BLOOD)
            felt = self.organs.crush(bone, t, amount * (FLAT if kind == "impact" else 1.0), vx, vy)
            self._feel_inside(felt if kind == "blunt" else 0.0)     # the others are felt as one, elsewhere
            if bone.name in TORSO:
                self._body_blow(bone, t, amount, kind, vx, vy)
            elif bone.name == damage.HEAD_BONE:
                self._face_blow(bone, t, amount, kind, vx, vy)

    def _way(self, bone, t, vx, vy, touch):
        """(x, y, ux, uy): where something meets him, and the way it goes in."""
        x, y = (touch.x, touch.y) if touch else (bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t)
        if touch and touch.way:
            return (x, y) + touch.way
        speed = math.hypot(vx, vy)
        if speed:
            return x, y, vx / speed, vy / speed
        dx, dy = bone.b.x - bone.a.x, bone.b.y - bone.a.y       # from nowhere in particular: across it
        n = math.hypot(dx, dy) or 1.0
        return x, y, dy / n, -dx / n

    def _cut(self, bone, t, amount, vx, vy, touch):
        """A blade: with its edge it parts him, with its point it goes in."""
        self._kick, self._centre = (vx, vy), None
        if touch and touch.cuts:
            wounds.part(self.actor.body.flesh, bone, touch.cuts.cells, touch.cuts.wide, self.arena.level)
            return
        wounds.slit(self.actor.body.flesh, bone, *self._way(bone, t, vx, vy, touch), px=amount * organs.DEPTH_PER,
                    wide=touch is None or touch.width > 0.0, level=self.arena.level,
                    mass=touch.mass if touch and touch.mass else wounds.HEFT, grinds=bool(touch and touch.grinds))

    def _scorch(self, bone, amount, touch):
        flesh = self.actor.body.flesh
        if touch is None:                       # it is alight
            sheet = flesh.sheet(bone.name)
            self.circulation.known(sheet, wounds.smoulder(flesh, bone, amount, self.arena.level))
        else:
            wounds.scorch(flesh, bone, *self._way(bone, 0.5, 0.0, 0.0, touch), points=amount, level=self.arena.level)

    def crumble(self, sheet):
        """What burnt to ash in this sheet falls off him."""
        self.circulation.known(sheet, wounds.crumble(self.actor.body.flesh, sheet, self.arena.level))

    def on_blast(self, x, y, points):
        """Something blew up at (x, y), doing points(px away): it tears at every part of him that it reaches."""
        body = self.actor.body
        self._blasts += wounds.burst(body.flesh, body, x, y, points, self.arena.level)
        self._centre = (x, y)

    def _flies(self, x, y):
        """px/s: the way what is torn off him at (x, y) flies."""
        if self._centre is None:
            return self._kick
        dx, dy = x - self._centre[0], y - self._centre[1]
        n = math.hypot(dx, dy) or 1.0
        return dx / n * BLAST_KICK, dy / n * BLAST_KICK - BLAST_KICK / 4.0

    def on_pierce(self, x0, y0, x1, y1, power, met, shape, full, out):
        """A bullet went through him along the segment (see Arena.pierce)."""
        met = [m for m in met if m[0] not in self.actor.body.gone]
        wounds.channel(self.actor.body.flesh, met, x0, y0, x1, y1, shape, lambda s: power(s) / full, out, self.arena.level, full)
        way = math.hypot(x1 - x0, y1 - y0) or 1.0
        self._kick, self._centre = ((x1 - x0) / way * BULLET_KICK, (y1 - y0) / way * BULLET_KICK), None
        self._feel_inside(self.organs.shot(x0, y0, x1, y1, power, [m[0].name for m in met]))

    def on_wave(self, amount):
        """The pressure wave of a blast that did `amount` at his trunk."""
        self.organs.wave(amount)
        self._feel_inside(0.0)

    def _feel_inside(self, felt):
        """What has just happened to his organs: the trauma of it, and what stops at once."""
        if self.organs.harm["spine"] >= 1.0 and not self.spine:
            self.spine = True
            self._emit_fracture(self.actor.body.bone("torso_lower"), 0.5, BEND_STRENGTH)
        self.pain.stale()
        if felt:
            self.actor.brain.on_hit(self.arena.now, felt, jolt=0.0)      # it hurts; it does not throw him down
        self._weaken_mind()

    def peril(self):
        """0..1: how near he is to breaking, by whatever is nearest to it."""
        brain = self.actor.brain
        if brain.frail:
            return min(1.0, brain.total_damage / BREAK_DAMAGE)
        return min(1.0, max(1.0 - self.blood, self.burnt / BURNT, self.shock.level, self.organs.peril()))

    def die(self, cause):
        """He breaks of one thing alone; also when the same blow was too much for him anyway."""
        if self.actor.serums.on("immortal"):
            if cause not in self._spared:
                self._spared.add(cause)
                self.actor.brain.black_out(SPARED_OUT)
            return
        if self._alive and self.cause is None:
            self.actor.brain.state, self.cause = "broken", cause

    def _press(self, bone, t, amount, kind, vx, vy, touch):
        """A blunt blow on the flesh there: it bruises, dents and breaks what papa.flesh says."""
        speed, body = math.hypot(vx, vy), self.actor.body
        if not speed:
            return
        self._kick, self._centre = (vx * CRUSH_KICK, vy * CRUSH_KICK), None
        done = body.flesh.press(bone, t, vx / speed, vy / speed, amount, touch, self._load(bone, kind, vx, vy),
                                self.arena.level)
        if kind != "impact":            # the floor is wider than he is: it breaks him and does not go on into him
            self._crush(bone, done.over, vx, vy, t, touch)
            if done.over <= wounds.CRUSHES and done.past:       # too little for that, but his skull does not bend: it breaks open
                wounds.crush(body.flesh, bone, *self._way(bone, t, vx, vy, touch), touch.width if touch else WHOLE,
                             wounds.opens(bone, done.past), self.arena.level)
        self._cracks_nose = done.tissue in FACE and done.ratio >= NOSE_GIVES
        if not done.gave or not body.connected(bone) or done.tissue == "j":
            return
        if done.tissue in BONE_OF:          # a blow near his neck may reach another bone than the one it was meant for
            bone = body.bone(BONE_OF[done.tissue])
        if done.ribs:
            if self.ribs < RIBS:
                self._break_ribs(done.ribs)
                self._fracture(body.bone("torso_upper"), t if bone.name == "torso_upper" else 1.0, amount)
        elif done.tissue != "v" and bone not in self._broken:
            if bone.name == damage.HEAD_BONE:
                self.concussion = min(CONCUSSION_MAX, self.concussion + SKULL_CONCUSSION)
            self._fracture(bone, t, amount)

    def _crush(self, bone, over, vx, vy, t, touch):
        """The blow was `over` times what the bone takes: far too much destroys what is there, and what is left of it goes on."""
        body, level, now = self.actor.body, self.arena.level, self.arena.now
        if over <= wounds.CRUSHES:
            return
        at, spent = self._crushed           # it goes on through him: what it did to one part it cannot do to the next
        spent = spent if now - at < ONE_CRUSH else 0.0
        self._crushed = (now, spent + max(0.0, over - spent))
        over -= spent
        x, y, ux, uy = self._way(bone, t, vx, vy, touch)
        left = wounds.crush(body.flesh, bone, x, y, ux, uy, touch.width if touch else WHOLE, over, level)
        if left <= 0.0:
            return
        if touch and touch.mass and self.tearing.jerk(bone, left * touch.mass * (vx * vx + vy * vy) / 2.0, ux, uy, level):
            self._carried = (bone.name, vx * left, vy * left)

    def _batter(self, bone, t, amount, share, load):
        """Break the bone if this blow, or all of them together, is too much for it."""
        ribs = bone.name == "torso_upper"
        if (self.ribs >= RIBS) if ribs else (bone in self._broken):
            return
        limit = PARTS[damage.part(bone.name)]
        once = amount * share.once * load
        total = self._blows[bone] = self._blows.get(bone, 0.0) + amount * share.adds * load
        breaks = once >= limit.blow or total >= limit.total
        if not breaks:
            return
        if ribs:
            self._blows[bone] = 0.0
            self._break_ribs(max(1, int(once / limit.blow)))
        elif bone.name == damage.HEAD_BONE:
            self.concussion = min(CONCUSSION_MAX, self.concussion + SKULL_CONCUSSION)
        self._fracture(bone, t, amount)

    def _break_ribs(self, more):
        self.ribs = min(RIBS, self.ribs + more)
        if self.ribs > RIBS_HOLD:
            self.organs.pierce_lung()

    def _load(self, bone, kind, vx, vy):
        """How much the direction of a blow helps it break this bone: a long bone breaks easier
        across than along, but a landing on the end of a straight limb carries all his weight."""
        speed = math.hypot(vx, vy)
        if not speed or damage.part(bone.name) not in damage.LONG_PARTS:
            return 1.0
        if kind == "impact":
            return 1.0 + STACK_LOAD * self._stacked((bone, bone.parent), vx / speed, vy / speed)
        a, b = bone.a, bone.b
        n = math.hypot(b.x - a.x, b.y - a.y) or 1.0
        across = abs((b.x - a.x) * vy - (b.y - a.y) * vx) / (n * speed)
        return ALONG + (ACROSS - ALONG) * across

    @staticmethod
    def _stacked(chain, nx, ny):
        """0..1: how straight the bones of chain stand on a surface that pushes along (nx, ny),
        their far ends (b) toward it."""
        worst = 1.0
        for bone in chain:
            if bone.name in TORSO:
                break
            dx, dy = bone.a.x - bone.b.x, bone.a.y - bone.b.y
            worst = min(worst, (dx * nx + dy * ny) / (math.hypot(dx, dy) or 1.0))
        return max(0.0, (worst - STACK_FROM) / (1.0 - STACK_FROM))

    def _body_blow(self, bone, t, amount, kind, vx, vy):
        """What a blunt blow to the trunk does besides its bones."""
        on_spine = amount * (FLAT if kind == "impact" else 1.0)
        if amount >= WIND_FROM:
            self.winded = max(self.winded, min(WIND_MAX, amount * WIND_PER))
        if (bone.name == "torso_lower" and on_spine >= SPINE_BLOW and not self.spine
                and damage.from_behind(self.actor.body, bone, vx, vy) >= FROM_BEHIND):
            self.spine = True
            self._emit_fracture(bone, t, amount)

    def _face_blow(self, bone, t, amount, kind, vx, vy):
        """A blow to the head from the front can break his nose; a landing straight on the head,
        with his weight behind it, his neck."""
        body = self.actor.body
        speed = math.hypot(vx, vy)
        if not speed:
            return
        if kind in ("impact", "blunt") and amount * self._neck_load(bone, vx / speed, vy / speed) >= NECK_STACK:
            self._break_neck(bone, amount)
        if self._cracks_nose and not self.nose and damage.head_zone(body, bone, t, vx, vy) == "front":
            self.nose = True
            if self.arena.level != "minimal":
                self.circulation.weep(bone, *self._way(bone, t, vx, vy, None)[:2], *NOSEBLEED)
            self._emit_fracture(bone, t, amount)

    def _neck_load(self, head, nx, ny):
        """0..1+: how much of him stands on his neck when his head is pushed along (nx, ny)."""
        neck, pelvis = head.a, self.actor.body.bone("torso_lower").b
        dx, dy = pelvis.x - neck.x, pelvis.y - neck.y
        trunk = (dx * nx + dy * ny) / (math.hypot(dx, dy) or 1.0)
        above = max(0.0, (trunk - STACK_FROM) / (1.0 - STACK_FROM))
        return min(self._stacked((head,), nx, ny), above)

    def _break_neck(self, bone, strength):
        if self.neck:
            return
        self.neck = True
        self._slacken(bone)
        self._emit_fracture(bone, 0.0, strength)
        self.die("neck")

    def on_felt(self, felt, kind):
        """He feels `felt` of a hit of this kind (damage.trauma). Returns how much he is shaken now: that is what stuns
        him and throws him down."""
        now, (at, was) = self.arena.now, self._shaken
        shaken = was * math.exp((at - now) / SHAKEN) + felt * damage.SHAKES[kind]
        self._shaken = (now, shaken)
        if shaken >= STUN_FROM:
            self.stun = max(self.stun, min(STUN_MAX, shaken / STUN_PER))
        return shaken

    def _burn(self, bone, amount):
        """It takes fire over much of him, for long: one part alone never kills."""
        self._burns[bone] = min(CHARRED, self._burns.get(bone, 0.0) + amount)
        if self.burnt >= BURNT and not self.actor.brain.frail:
            self.die("burns")

    def on_head(self, knock):
        """A knock to the head (its trauma, weighted by zone). Returns what it does to his
        consciousness: more when he is concussed already."""
        knock *= 1.0 + self.concussion
        if knock > CONCUSS_FROM:
            self.concussion = min(CONCUSSION_MAX,
                                  self.concussion + (knock - CONCUSS_FROM) / CONCUSS_PER)
            self.stun = max(self.stun, min(DAZE_MAX, knock / DAZE_PER))
        self.organs.shake(knock)
        return knock

    # --- what his flesh no longer holds ---------------------------------------------------
    def come_off(self):
        """Once per frame, and at once after a blade (a blast takes a few of these): what the wounds since the last time break and part. Returns the
        Bones that start the pieces that came off."""
        body, arena = self.actor.body, self.arena
        if self._blasts:
            self._blasts.pop(0)()
        wounds.swell(body.flesh, arena.level)
        if not any(sheet.torn for sheet in body.flesh.sheets):
            body.flesh.struck.clear()
            return []
        self._gone_inside()
        bones, ends = list(body.bones), flex.joints_of(body.flesh.spec, body)
        lost, bits, mist = sever.settle(body, arena.level, self._gave)
        body.flesh.struck.clear()
        for part in lost:
            self._lost(part)
        self._carried = None
        if bits or mist:
            self._scatter(bits, mist, bones, ends)
        if lost or body.gone:
            arena._check_hold()
            arena.props.untie(body.gone)
        return [part.part for part in lost if part.part is not None]

    def _gave(self, bone, t):
        if not self.actor.body.connected(bone):
            cutting.loosen(self.actor.body, bone, t)
        elif bone not in self._broken:
            self._fracture(bone, t, BEND_STRENGTH)

    def _lost(self, lost):
        """A part of him came off (papa.sever.Lost)."""
        self.pain.stale()
        stump, part = lost.stump, lost.part
        body, arena = self.actor.body, self.arena
        if stump.name in lost.names:                # through the bone, not at its joint
            self.stumps.add(stump)
            self.pain.cut(stump)
            if part is not None and part.name == stump.name:
                self._share_marks(stump, part, stump.stick.length / (stump.stick.length + part.stick.length))
        if part is not None:
            arena.cut_at[part] = arena.now          # the swing that cut it is over
        x, y = stump.a.x + (stump.b.x - stump.a.x) * lost.t, stump.a.y + (stump.b.y - stump.a.y) * lost.t
        arena.emit("detach", x, y, stump.width, arena.hurt_by)
        if self._carried and part is not None and self._carried[0] in lost.names:
            for p in {p for b in body.bones if b.piece == part.piece for p in (b.a, b.b)}:
                p.set_velocity(*self._carried[1:])
        if not body.connected(stump):
            return
        cut = next(b.name for b in arena.rig_spec.bones if b.name in lost.names)
        if part is not None and stump.name not in lost.names:
            x, y = part.a.x, part.a.y           # at the joint, which is not always on the line of the stump's bone
        self.circulation.severed(stump, x, y, damage.part(cut))
        self.organs.severed(stump)
        if damage.HEAD_BONE in lost.names:
            self.die("neck")
        if "torso_lower" in lost.names and self.halved is None:
            self.halved = arena.now
            self.spine = True

    def _gone_inside(self):
        """What the cells that went mean for his skull, ribs, pelvis and organs."""
        body, flesh = self.actor.body, self.actor.body.flesh
        sheet = flesh.sheet(damage.HEAD_BONE)
        if not sheet.lost:
            return
        cells = _inner(sheet.map, body.view)
        for bone, letter in ((damage.HEAD_BONE, "k"), ("torso_lower", "p"), ("torso_upper", "r")):
            gone = self._gone(sheet, letter, cells[letter])
            if gone < SKULL_OPEN:
                continue
            if letter == "r":
                self.ribs = max(self.ribs, min(RIBS, int(gone * CELL / RIB_WIDTH + 0.5)))
            if body.bone(bone) not in self._broken and body.connected(body.bone(bone)):
                self._fracture(body.bone(bone), 0.5, BEND_STRENGTH)
        for organ, where in cells.items():
            if organ in self.organs.harm:
                gone = self._gone(sheet, organ, where) / float(len(where))
                more = min(1.0, gone / VITAL_SHARE) - self.organs.harm[organ]
                if more > 0.0:
                    self.organs._hurt(organ, more, 1.0)

    def _gone(self, sheet, of, where):
        """How many of these cells, of a bone (its letter) or an organ, went since he last got over it."""
        there = sheet.bone if of in BONE_OF else sheet.live
        gone = sum(1 for i in where if not there[i])
        scar = self._scars[of] = min(gone, self._scars.get(of, 0))
        return gone - scar

    # --- mended (papa.mending) ------------------------------------------------------------
    def mend(self, share):
        """So much of his harm goes, but for what is broken or missing."""
        left = 1.0 - share
        self.stun, self.concussion, self.winded = (v * left for v in (self.stun, self.concussion, self.winded))
        for table in (self._hurt, self._blows, self._burns):
            for bone in table:
                table[bone] *= left
        for bone in self.actor.body.bones:
            if self.actor.body.connected(bone):
                bone.damage *= left
        self.organs.mend(share)
        self.breathing.mend(share)
        self.circulation.mend(share)
        self.shock.mend(share)
        self.pain.mend(share)

    def set_bones(self):
        """What was broken, wrenched or torn inside him is whole again; what is missing now he has got over."""
        body = self.actor.body
        self.ribs, self.spine, self.neck, self.nose = 0, False, False, False
        self._broken, self._slack, self._out = (
            {b for b in bones if not body.connected(b)} for bones in (self._broken, self._slack, self._out))
        self._strain, self._spared, self.halved = {}, set(), None
        sheet = body.flesh.sheet(damage.HEAD_BONE)
        for of, where in _inner(sheet.map, body.view).items():
            self._scars[of] = len(where)
            self._gone(sheet, of, where)
        self.pain.stale()

    def wrenched(self):
        """The bones of his whose joint was loosened."""
        return [b for b in self.actor.body.bones if b in self._slack and self.actor.body.connected(b)]

    @property
    def broken_inside(self):
        """There is something for set_bones to do."""
        return bool(self.ribs or self.spine or self.neck or self.nose or self.halved is not None
                    or any(self.actor.body.connected(b) for b in self._broken | self._slack | self._out))

    def can_live(self):
        """Whether his body, as it is now, would live if his soul were in it."""
        body = self.actor.body
        return (body.has_head() and self.halved is None and not self.neck
                and self.organs.death() is None and min(self.organs.cap(), self.shock.cap()) >= LIVES_CLEAR and self.blood >= CLEAR_BLOOD
                and self.burnt < BURNT and self.actor.brain.total_damage < BREAK_DAMAGE)

    def reckon(self):
        """He can die again: of what he only outlived because he could not."""
        self._spared = set()
        body, brain = self.actor.body, self.actor.brain
        if self.neck or not body.has_head():
            self.die("neck")
        elif self.burnt >= BURNT and not brain.frail:
            self.die("burns")

    def revive(self):
        self.cause = None
        self._alive = True

    def _scatter(self, bits, mist, bones, ends):
        """What a hit tore off him, from where it was: bits, and what burst to mist. bones, ends: his before anything came off."""
        body, effects = self.actor.body, self.arena.effects
        now = {**flex.joints_of(body.flesh.spec, body), **ends}

        def spot(went):
            sheet, i = body.flesh.sheet(went.name), went.cell
            bone = (body.flesh.bone_at(sheet, i, went.piece, bones) or body.flesh.bone_at(sheet, i, went.piece, body.bones)
                    or body.bone(went.name))
            return body.flesh.room(bone, i % sheet.w + 0.5, i // sheet.w + 0.5, now.get(bone) or NO_ENDS)

        for n, went in enumerate(bits):
            name, i, _piece, force = went
            faster = min(BITS_FASTER, 0.75 + 0.25 * force)
            x, y = spot(went)
            vx, vy = self._flies(x, y)
            effects.bit(x, y, vx * faster, vy * faster, body.flesh.sheet(name).stuff(i, n % 5 < 2))
        for went in mist[::max(1, int(len(mist) / min(FLUNG_MOST, len(mist) * FLUNG + 1.0)))]:
            x, y = spot(went)
            vx, vy = self._flies(x, y)
            faster = min(BITS_FASTER, 0.75 + 0.25 * went.over)
            effects.fling(x, y, vx * faster, vy * faster)
        clouds = {}
        for went in mist:
            clouds.setdefault((went.name, went.piece), []).append(went)
        for (name, _piece), cells in clouds.items():
            few = cells[::max(1, len(cells) // MIST_LOOKS)]
            sheet = body.flesh.sheet(name)
            spots = [spot(w) for w in few]
            effects.burst(spots, len(cells), sum(w.over for w in few) / len(few), *self._flies(*spots[len(spots) // 2]),
                          [sheet.stuff(w.cell, n % 2) for n, w in enumerate(few)])

    def _share_marks(self, bone, far, s):
        """far is now what bone was beyond fraction s: so are the wounds there, and how hurt it is."""
        for table in (self._hurt, self._blows, self._burns):
            if bone in table:
                table[far] = table[bone]
        if self._crash is not None and bone in self._crash.done:
            self._crash.done[far] = self._crash.done[bone]

    # --- broken bones -------------------------------------------------------------------
    def _fracture(self, bone, t, amount):
        """bone broke at fraction t. A long one bends there from now on, where the level shows it."""
        self._broken.add(bone)
        self.pain.stale()
        self.organs.seep(BREAK_BLOOD[damage.part(bone.name)])
        self._emit_fracture(bone, t, amount)
        if damage.part(bone.name) not in damage.LONG_PARTS or self.arena.level == "minimal":
            return
        far = cutting.loosen(self.actor.body, bone, t)
        if far is not None:
            self._broken.add(far)
            self._slack.update((bone, far))         # its joints are strained no more: the break gives first
            self._share_marks(bone, far, bone.stick.length / (bone.stick.length + far.stick.length))

    def _slacken(self, bone):
        """Its joint bends where no whole one would. Once: a joint that is out stays as slack
        when the bone breaks too."""
        if bone in self._slack:
            return
        self._slack.add(bone)
        for j in bone.joints:
            j.loosen(FRACTURE_SLACK)

    def _emit_fracture(self, bone, t, amount):
        a, b = bone.a, bone.b
        self.arena.emit("fracture", a.x + (b.x - a.x) * t, a.y + (b.y - a.y) * t, amount)

    # --- per frame ------------------------------------------------------------------------
    def before_frame(self, dt):
        """Once per frame, before the physics steps."""
        self._alive = self.actor.brain.state != "broken"
        self.stun = max(0.0, self.stun - dt)
        for bone, hurt in list(self._hurt.items()):
            if hurt > RECOVERY * dt:
                self._hurt[bone] = hurt - RECOVERY * dt
            else:
                del self._hurt[bone]
        self.concussion = max(0.0, self.concussion - dt / CONCUSSION_FADE)
        self.winded = max(0.0, self.winded - dt)
        self.actor.body.flesh.update(dt)
        for bone, t in self.tearing.update(dt, self.arena.level, [s for s in self.arena.world.solvers if isinstance(s, Drag)]):
            self._emit_fracture(bone, t, BEND_STRENGTH)         # it cracks before it comes off
        self.come_off()
        self.organs.update(dt)
        self.breathing.update(dt)
        self._bleed(dt)
        self.pain.update(dt)
        self.shock.update(dt)
        if self.shock.fatal() and not self.actor.brain.frail:
            self.die("burns")
        self._weaken_mind()

    def before_step(self):
        """Before every physics step: how far each joint is forced past its range."""
        body = self.actor.body
        pulls = self._pulls()
        for bone in body.bones:
            if bone in self._slack:
                continue
            for j in bone.joints:
                # a limp hip or shoulder has play, which closes behind it as he wakes
                lo, hi = min(j.range[0], j.lo), max(j.range[1], j.hi)
                rel = j.near(rel_angle(j.a, j.b, j.c))
                past = 0.0
                if not lo <= rel <= hi:
                    past = min(abs(wrap(lo - rel)), abs(wrap(hi - rel)))
                if bone in pulls:
                    x, y, fx, fy = pulls[bone]
                    torque = (x - j.b.x) * fy - (y - j.b.y) * fx
                    end = hi if torque > 0.0 else lo
                    if past or abs(wrap(end - rel)) < AT_END:
                        past = max(past, abs(torque) * STRETCH)
                if past or j in self._strain:
                    self._bend(bone, j, past)

    def _pulls(self):
        """{bone: (x, y, fx, fy)}: the player's pull (mass x px/s^2) on him and where it acts,
        for the bones it goes through on its way to the trunk. (Not the trunk itself: a whole
        leg would be a lever on it, and every swing by a foot would break his back.)"""
        pulls = {}
        for s in self.arena.world.solvers:
            if not isinstance(s, Drag):
                continue
            bone = next((b for b in self.actor.body.bones if b.a is s.a and b.b is s.b), None)
            x, y = s.spot()
            dx, dy = s.x - x, s.y - y
            force = s.mass * min(s.STIFFNESS * math.hypot(dx, dy), s.MAX_PULL * GRAVITY)
            n = math.hypot(dx, dy) or 1.0
            while bone is not None and bone.name not in TORSO:
                pulls[bone] = (x, y, dx / n * force, dy / n * force)
                bone = bone.parent
        return pulls

    def _bend(self, bone, joint, past):
        """This step the joint is `past` rad beyond its range."""
        limit = BENDS[damage.part(bone.name)]
        strain = self._strain.get(joint, 0.0)
        if past > limit.give:
            strain += (min(past, WORST_ANGLE) - limit.give) * STEP
        else:
            strain *= STRAIN_FADE
        if strain < MIN_STRAIN:
            self._strain.pop(joint, None)
            return
        self._strain[joint] = strain
        if strain < limit.strain or not self.actor.body.connected(bone):
            return
        del self._strain[joint]
        if bone.name == damage.HEAD_BONE:
            self._break_neck(bone, BEND_STRENGTH)
        elif bone.name in TORSO:
            self.spine = True
            self._slacken(bone)
            self._emit_fracture(bone, 0.0, BEND_STRENGTH)
        elif past >= SNAP_ANGLE:
            self._fracture(bone, 0.0, BEND_STRENGTH)
        else:
            self._out.add(bone)
            self._slacken(bone)
            self._emit_fracture(bone, 0.0, BEND_STRENGTH)

    def after_frame(self, dt):
        """Once per frame, after the physics steps: what he ran into."""
        if self.arena.world.impacts:
            self._impacts()

    def _bleed(self, dt):
        flow, level = self.circulation, self.arena.level
        new = flow.opened()
        spray = [d for leak, cells in new for d in flow.splash(leak, cells, self._flies, level)]
        seeping = self.organs.seeping
        flow.drain(seeping * dt)
        self.heart.update(dt)
        flow.update(dt, self.internal - seeping, self.heart.beating)
        for drop in spray:
            self.arena.effects.blood(*drop, STICKS)
        for drop in flow.shed(dt, level):
            self.arena.effects.blood(*drop)
        if not self._blasts:
            self._kick, self._centre = (0.0, 0.0), None     # what tears next has its own way, or none

    def _weaken_mind(self):
        """His wounds hurt; concussion and lost breath weigh on him; blood loss, shock and failing organs cloud him, then
        knock him out, then break him."""
        brain = self.actor.brain
        self._set_frail()
        brain.fog = min(1.0, self.concussion)
        brain.ache = self.pain.level
        brain.breath = self.breathing.able * min(1.0, self.organs.air / SHORT_AIR)
        undying = self.actor.serums.on("immortal")
        if undying:
            brain.breath = max(UNDYING, brain.breath)
        halved = self.halved is not None
        closes = self.actor.serums.on("regen")           # over what was cut in two too
        dead = self.blood <= 0.0 or (halved and not closes and self.arena.now - self.halved >= HALVED)
        cause = self.organs.death() or ("blood" if dead else None)
        if cause == "air" and self.breathing.water > 0.0:
            cause = "water"
        if cause is not None:
            self.die(cause)
        if brain.state == "broken":
            return
        self._clear = max(0.0, min(self.organs.cap(), self.shock.cap(), (self.blood - OUT_BLOOD) / (CLEAR_BLOOD - OUT_BLOOD)))
        if undying:
            self._clear = max(UNDYING, self._clear)
        elif halved:
            self._clear = 0.0
        cap = brain.clearest = 100.0 * self._clear
        if brain.consciousness > cap:
            brain.consciousness = cap
            if cap <= 0.0:
                brain.state = "ko"

    def _bones_at(self):
        """{point: [bones still on him that it is part of]}."""
        body = self.actor.body
        at = {}
        for bone in body.bones:
            if body.connected(bone):
                at.setdefault(bone.a, []).append(bone)
                at.setdefault(bone.b, []).append(bone)
        torso = [body.bone(n) for n in TORSO]
        for p in body.torso_points:     # shoulders and hips are the torso too
            bone = min(torso, key=lambda b: seg_dist(p.x, p.y, b.a.x, b.a.y, b.b.x, b.b.y)[0])
            if bone not in at.setdefault(p, []):
                at[p].append(bone)
        return at

    def _impacts(self):
        """Turn this frame's impacts of his points on the room into one crash's worth of hits.
        (What a moving thing does to him comes through Arena.blow.)"""
        at = self._bones_at()
        hits = {}               # Bone -> (damage, impact), its hardest point
        for impact in self.arena.world.impacts:
            if impact.surface not in ROOM:
                continue
            for bone in at.get(impact.point, ()):
                loaded = [bone]
                if (PASSES_ON.get(damage.part(bone.name))
                        and self._stacked((bone.parent, bone.parent.parent), impact.nx, impact.ny)):
                    loaded.append(bone.parent)
                for b in loaded:
                    hurt = landing(b, impact.speed)
                    if hurt > 0.0 and (b not in hits or hurt > hits[b][0]):
                        hits[b] = (hurt, impact)
        if not hits:
            return
        arena = self.arena
        crash = self._crash
        fresh = crash is None or arena.now - crash.start > CRASH_WINDOW
        if fresh:
            crash = self._crash = _Crash(arena.now)

        def score(bone):        # how near a single blow comes to breaking it
            return hits[bone][0] / PARTS[damage.part(bone.name)].blow

        hardest = max(hits, key=score)
        if crash.worst is None or score(hardest) > crash.worst[0]:
            crash.worst = (score(hardest), hardest)
        worst = crash.worst[1]
        unmarked = not crash.done
        for bone, (hurt, impact) in hits.items():
            want = hurt if bone is worst else hurt * OTHERS_DAMAGE
            add = want - crash.done.get(bone, 0.0)
            if add >= MIN_ADD:
                crash.done[bone] = want
                speed = impact.speed
                if bone.name == damage.HEAD_BONE:
                    crash.zone = damage.head_zone(self.actor.body, bone, 1.0, impact.nx, impact.ny)
                arena.hit(bone, 0.0 if impact.point is bone.a else 1.0, impact.nx * speed,
                          impact.ny * speed, add, "impact", event=False, feel=False, push=False)
        self._feel_crash(crash, worst)
        if unmarked and crash.done:
            impact = hits[hardest][1]
            arena.emit("impact", impact.point.x, impact.point.y, impact.speed)

    def _feel_crash(self, crash, worst):
        """He feels a crash as one blow: its worst trauma plus a share of the rest."""
        felt = {b.name: amount * damage.VITAL[damage.part(b.name)] * damage.TRAUMA["impact"] * self.actor.serums.lets_in("impact")
                for b, amount in crash.done.items()}
        if not felt:
            return
        top = max(felt, key=felt.get)
        share = {n: v if n == top else v * OTHERS_TRAUMA for n, v in felt.items()}
        total, head = sum(share.values()), share.get(damage.HEAD_BONE, 0.0)
        add = total - crash.felt
        if add < 1.0:
            return
        head_add = min(add, max(0.0, head - crash.head))
        crash.felt, crash.head = total, head
        arena, body, brain = self.arena, self.actor.body, self.actor.brain
        before = brain.total_damage
        damage.feel_hit(body, brain, arena.effects, worst, 0.5, 0.0, 0.0, crash.done.get(worst, 0.0),
                        "impact", arena.now, felt=add, head=(head_add, crash.zone))
        arena.total_damage += brain.total_damage - before


def landing(bone, speed):
    """Damage of this bone's landing on the room at speed (px/s)."""
    part = PARTS[damage.part(bone.name)]
    return max(0.0, (speed / damage.METRE) ** 2 - part.lands_at ** 2) * part.lands_per


_INNER = {}


def _inner(fixed, view):
    """{letter of a bone, or name of an organ: its cells} of the sheet of head and trunk."""
    if fixed not in _INNER:
        found = {}
        for i, code in enumerate(fixed.tissue):
            if code:
                letter = LETTERS[code]
                names = INSIDE.get(letter, (letter,))
                if letter == "l" and view == "front":       # his right is on screen left
                    names = names[:1] if i % fixed.w >= fixed.w / 2.0 else names[1:]
                for name in names:
                    found.setdefault(name, []).append(i)
        _INNER[fixed] = found
    return _INNER[fixed]
