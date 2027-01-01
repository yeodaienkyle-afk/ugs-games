"""What hurts him, and how much: worked out from his wounds as they are now, so it lasts as long as they do.

Pure simulation (no Ren'Py). Injury.pain is one Pain, new with every body. Nothing here is a store of pain that runs
out: a sore is there while its wound is, and what mends the wound takes the pain with it. What passes by itself is only
the first shock of a hit (papa.behaviour), down to what the wounds go on giving, and the worst of a sore: over a minute
or two it settles to a floor (STAYS), and there it is until the wound is mended. What is missing hurts until it is healed
over (mend), not until it is there again.

    sores()     [Sore], the worst first: what is wrong with him, before adrenaline
    level       0..100, all of them together
"""
import collections
import math
import operator

from papa import cutting, damage, organs

KINDS = ("shot", "cut", "stuck", "break", "burn", "blunt", "torn")      # torn: something came off there

Sore = collections.namedtuple("Sore", "bone t level kind")
Sore.__doc__ = """bone: the Bone it is on, still his; t: where along it, 0 (a) .. 1 (b); level: 0..100; kind: of KINDS."""

# kind of hit, as it is at this level -> the kind of sore of the hole it makes
OPENS = {"bullet": "shot", "sharp": "cut", "blast": "torn", "burn": "burn"}

# How much a broken bone hurts, by part; a joint that is out; a nose; the first broken rib, and each one more
BREAKS = {"head": 60.0, "torso_lower": 85.0, "upper_arm": 75.0, "forearm": 70.0, "hand": 55.0, "thigh": 88.0,
          "shin": 82.0, "foot": 60.0}
OUT, NOSE, BACK, RIB, MORE_RIBS = 68.0, 40.0, 70.0, 45.0, 10.0
STUMP = 92.0
# An open wound, by the cells of flesh gone there (a stab 5, a pistol bullet 15, a rifle's 30, shot from near 60)
OPEN, OPEN_POWER, OPEN_MOST = 24.0, 0.35, 88.0
BRUISE, BRUISE_MOST = 3.3, 40.0     # x the root of the bruised cells (a fist 30, a bat 100)
STUCK, STUCK_PER, STUCK_MOST = 45.0, 0.8, 80.0      # a blade still in him, and per px of it
# A burn, by its depth (0..1 of papa.injury's CHARRED): the skin alone hurts most of it. Burnt deeper the nerves there
# are gone, but not those around it.
BURN, BURN_POWER, BURN_FULL = 95.0, 0.5, 0.12
ACID, ACID_POWER = 90.0, 0.3        # acid at work on a bone's flesh, by the share of its cells it is on
INNER = 15.0                # an organ: x its own pain (organs.Organ) x the root of its harm
SKULL_ACHE, SKULL_PRESSURE = 35.0, 50.0     # a full concussion, and a skull full of blood
WINDED = 45.0               # while he has no breath

AMONG = 0.5                 # the worst sore counts whole, each further one this much less than the one before
SETTLES = 60.0              # s in which 2/3 of what a sore loses by itself is gone
# what it is -> the share of it that stays for good. What is not here stays whole.
STAYS = {"bruise": 0.35, "nose": 0.75, "open": 0.75, "organ": 0.85, "bone": 0.9, "out": 0.9, "stump": 0.9}
EVERY = 0.25                # s between two looks at him, if nothing hit him


class Pain(object):
    def __init__(self, injury):
        self.injury = injury
        self.body = injury.actor.body
        self._found, self._level = [], 0.0
        self._stale, self._age = True, 0.0
        self._opened = {}           # bone name -> the kind of the last thing that opened him there
        self._met = {}              # bone name -> where along the bone (as it was then) he was last hit
        self._scars = {}            # bone name -> how much of the flesh gone there has healed over
        self._shut = set()          # what of the stumps has
        self._mended = 0.0          # 0..1: how much of the rest will have at the next look
        self._worn = {}             # (bone name, what) -> [how bad it is, the share of that he still feels]
        self._sums = {}             # bone name -> (its Sheet, the version of it that they are of, _sum())

    def sores(self):
        self._look()
        return self._found

    @property
    def level(self):
        self._look()
        return self._level

    def struck(self, bone, t, kind):
        """A hit of this kind (as it is at this level) at fraction t of a bone."""
        self._met[bone.name] = t
        if kind in OPENS:
            self._opened[bone.name] = OPENS[kind]
        self._stale = True

    def cut(self, bone):
        """It ends in a cut, a fresh one: also where an older one had healed."""
        self._shut = {k for k in self._shut if k[0] != bone.name}
        self._stale = True

    def mend(self, share):
        """So much of what is missing heals over (papa.mending)."""
        self._mended = 1.0 - (1.0 - self._mended) * (1.0 - share)
        self._stale = self._stale or share >= 1.0

    def stale(self):
        """His wounds changed: look again before the next answer."""
        self._stale = True

    def update(self, dt):
        """Once per frame."""
        self._age += dt
        if self._age >= EVERY:
            self._stale = True

    # --- the sum of it --------------------------------------------------------------------
    def _look(self):
        if not self._stale:
            return
        keep = math.exp(-self._age / SETTLES)
        self._stale, self._age = False, 0.0
        found, worn, wounds = [], {}, self._wounds()
        self._shut &= {(bone.name, what) for what, bone, *_ in wounds}     # what grew back can be lost again
        for what, bone, t, bad, kind in wounds:
            bad = min(100.0, bad)
            key, sort = (bone.name, what), what.split(".")[0]
            stays = STAYS.get(sort, 1.0)
            if sort == "stump" and self._mended >= 1.0:
                self._shut.add(key)
            if key in self._shut:
                continue
            was, share = self._worn.get(key, (0.0, 1.0))
            share = stays + (share - stays) * keep
            if bad > was:                   # what is new about it he feels whole
                share = (was * share + bad - was) / bad
            worn[key] = (bad, share)
            found.append(Sore(bone, min(1.0, max(0.0, t)), bad * share, kind))
        self._mended = 0.0
        found.sort(key=lambda s: -s.level)
        self._found, self._worn = found, worn
        spared, weight = 1.0, 1.0
        for sore in found:
            spared *= 1.0 - weight * sore.level / 100.0
            weight *= AMONG
        self._level = 100.0 * (1.0 - spared)

    def _wounds(self):
        """[(what, Bone, t, how bad, kind)] of all that is wrong with him now, as far as he has nerves there."""
        body = self.body
        return [w for w in self._bones() + self._skin() + self._inside() + self._blades()
                if body.connected(w[1]) and w[3] >= 1.0
                and not (self.injury.spine and damage.part(w[1].name) in ("thigh", "shin", "foot"))]

    # --- what there is ----------------------------------------------------------------------
    def _bones(self):
        """Broken, out of joint, off. A bone that knits (papa.mending) hurts less and less."""
        injury, body, out = self.injury, self.body, []
        still = 1.0 - injury.actor.serums.mending.knitted
        head = body.bone(damage.HEAD_BONE)
        for bone in body.bones:
            part = damage.part(bone.name)
            if part in BREAKS and bone is body.bone(bone.name) and injury.fractured(bone.name):
                far = any(b.name == bone.name and b is not bone and b.piece == bone.piece for b in body.bones)
                out.append(("bone", bone, 1.0 if far else self._met.get(bone.name, 0.5), BREAKS[part] * still, "break"))
            elif injury.dislocated(bone.name):
                out.append(("out", bone, 0.0, OUT * still, "break"))
            if bone in injury.stumps:
                out.append(("stump", bone, 1.0, STUMP, "torn"))
        if injury.ribs:
            out.append(("bone.ribs", body.bone("torso_upper"), self._met.get("torso_upper", 0.5),
                        (RIB + MORE_RIBS * (injury.ribs - 1)) * still, "break"))
        if injury.spine:
            out.append(("bone.back", body.bone("torso_lower"), 0.5, BACK * still, "break"))
        if injury.nose:
            out.append(("nose", head, 0.6, NOSE * still, "break"))
        for spec in body.flesh.spec.bones if any(not b.attached and b.parent for b in body.bones + body.gone) else ():
            at = spec.parent and body.bone(spec.parent)
            if at and at not in injury.stumps and not body.connected(body.bone(spec.name)):    # off at its joint
                out.append(("stump." + spec.name, at, cutting.hangs_at(body, at, body.bone(spec.name)), STUMP, "torn"))
        return out

    def _skin(self):
        """Open, bruised, burnt."""
        injury, body, flesh, out = self.injury, self.body, self.body.flesh, []
        for spec in flesh.spec.bones:
            name, bone, sheet = spec.name, body.bone(spec.name), flesh.sheet(spec.name)
            at = self._met.get(name, 0.5)
            burnt = injury.burn_of(name)
            n, eaten, left, bruised = self._sum(flesh, bone, sheet)
            if sheet.wounded:
                gone = n - left
                scar = min(gone, self._scars.get(name, 0.0))
                scar = self._scars[name] = scar + (gone - scar) * self._mended
                gone -= scar
                if gone > 0.05:
                    out.append(("open", bone, at, min(OPEN_MOST, OPEN * gone ** OPEN_POWER),
                                self._opened.get(name, "torn")))
            if bruised > 0.1:
                out.append(("bruise", bone, at, min(BRUISE_MOST, BRUISE * math.sqrt(bruised)), "blunt"))
            if burnt:
                out.append(("burn", bone, at, BURN * min(1.0, burnt / BURN_FULL) ** BURN_POWER, "burn"))
            if eaten:
                out.append(("acid", bone, at, ACID * eaten ** ACID_POWER, "burn"))
        return out

    def _sum(self, flesh, bone, sheet):
        """(cells of this bone, the share that acid eats, what is left of its flesh, how bruised it is), added up again only when they changed."""
        kept = self._sums.get(bone.name)
        if kept is None or kept[0] is not sheet or kept[1] != sheet.version:
            pick, n = _cells(flesh, bone)
            kept = self._sums[bone.name] = sheet, sheet.version, (n, sum(pick(sheet.acid)) / float(n), sum(pick(sheet.flesh)), sum(pick(sheet.bruise)))
        return kept[2]

    def _inside(self):
        """His organs, his skull, his breath."""
        injury, body, out = self.injury, self.body, []
        harm = injury.organs.harm
        if any(harm.values()):
            for place in sorted(organs.PLACES[body.view], key=lambda p: p.bone not in self._met):   # where he was hit
                for name in place.names:
                    bad = INNER * organs.ORGANS[name].pain * math.sqrt(harm[name])
                    if bad and not any(w[0] == "organ." + name for w in out):
                        out.append(("organ." + name, body.bone(place.bone), place.t, bad,
                                    self._opened.get(place.bone, "blunt")))
        ache = SKULL_ACHE * min(1.0, injury.concussion) + SKULL_PRESSURE * injury.organs.pressure
        out.append(("skull", body.bone(damage.HEAD_BONE), 0.9, ache, "blunt"))
        out.append(("breath", body.bone("torso_lower"), 0.2, WINDED * min(1.0, injury.winded), "blunt"))
        return out

    def _blades(self):
        return [("stuck.%d" % i, s.bone, s.along / (s.bone.stick.length or 1.0),
                 min(STUCK_MOST, STUCK + STUCK_PER * s.depth), "stuck")
                for i, s in enumerate(s for s in self.injury.arena.props.stuck if s.body is self.body)]


_PICKS = {}


def _cells(flesh, bone):
    """(what takes the values of this bone's cells out of a layer of its sheet, how many cells it has)."""
    key = (flesh.sheet(bone.name).map, bone.name)
    if key not in _PICKS:
        cells = flesh.cells(bone)
        _PICKS[key] = operator.itemgetter(*cells), len(cells)
    return _PICKS[key]
