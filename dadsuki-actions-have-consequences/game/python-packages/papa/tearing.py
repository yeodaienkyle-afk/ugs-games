"""Torn by pulling: what a limb, his neck or his waist holds, and how it gives when it is pulled harder than that.

Pure simulation (no Ren'Py). The physics counts what every bone holds together (papa.physics.Stick.pull). Skin, flesh and
bone hold a pull of so many times his weight, less where they are shot or cut through; what is above that tears them from
the outside in, so the rest holds less and goes faster. The player's hand pulls with 16 times his weight
(physics.Drag.MAX_PULL): it takes him apart in a few seconds, and no throw lasts that long. What comes off is papa.sever's.
"""
import math

from papa import damage
from papa.flesh import CELL
from papa.physics import GRAVITY, STEP
from papa.wounds import NOISE

# x his weight that a joint holds, whole; by the bone it is the top end of
JOINTS = {"hand": 10.5, "forearm": 11.5, "upper_arm": 13.0, "foot": 11.5, "shin": 13.0, "thigh": 14.5, "head": 12.0,
          "torso_lower": 20.0}
SHAFT = 1.3                 # a bone holds so many times as much in its middle as at its weaker end
JOINT_PX = 26.0             # from the joint that far it is as weak as the joint
BONE_HOLDS = 0.35           # the share of this that the bone does; skin and flesh do the rest
NOTCHED = 1.5               # what is left of a part holds less than its share: a pull gathers at the end of a cut
RATE = 0.7                  # of its thickness that tears in a second where he is pulled twice as hard as it holds
EVENS = 0.3                 # s over which a pull counts: a jerk does not tear
ENDS = 9.0                  # px from its ends that it tears at the nearest: what is closer is the joint itself
AT_JOINT = 15.0             # px from its joint that a jerk tears him at the farthest
STRETCH = 9.0               # px that he gives before a jerk has torn him: what it takes is what he holds, over so far
LEFT_HOLDS = 0.96           # his left side, of his right: what is pulled from both ends gives at one
RAGGED = 0.55               # beside the tear, the share of the cells that stay


def _joint(name):
    return JOINTS.get(name.rsplit("_", 1)[0] if name[-2:] in ("_L", "_R") else name)


def _places(body, bone, level):
    """[(x his weight it holds there, t)] along what there is of a bone."""
    flesh = body.flesh
    sheet, bands = flesh.sheet(bone.name), flesh.bands(bone.name)
    floors = flesh.floors(sheet, level)
    top = _joint(bone.name)
    length = flesh.spec_length(bone.name)
    under = [_joint(b.name) for b in body.bones if b.parent is bone and b.attached and _joint(b.name)]
    bottom = min(under) if under and bone.name not in ("torso_upper", "torso_lower") else None
    middle = SHAFT * max(top, bottom or top)
    # up to a joint, not into it; where the bone is broken, or cut off, right to the end
    low = bone.span[0] * length + (ENDS if bone.span[0] <= 0.0 else -CELL)
    high = bone.span[1] * length - (ENDS if bone.span[1] >= 1.0 else -CELL)
    out = []
    for t, cells, bony in bands:
        if not low <= t * length <= high or any(floors[i] for i in cells):
            continue
        near = min(1.0, t * length / JOINT_PX)
        holds = top + (middle - top) * near
        if bottom is not None:
            holds = min(holds, bottom + (middle - bottom) * min(1.0, (1.0 - t) * length / JOINT_PX))
        there = sum(sheet.flesh[i] for i in cells if sheet.live[i] == bone.piece + 1) / len(cells)
        if not there:                           # past a ragged end of it
            continue
        if bony:
            there += BONE_HOLDS * (sum(sheet.bone[i] for i in bony) / len(bony) - there)
        out.append((holds * there ** NOTCHED * (LEFT_HOLDS if bone.name.endswith("_L") else 1.0), t))
    return out


def strength(body, bone, level):
    """(how many times his weight it holds, t): where this bone, or his flesh around it, gives first; None if it cannot
    tear."""
    if _joint(bone.name) is None:
        return None
    places = _places(body, bone, level)
    return min(places) if places else None


class Tearing:
    """How hard every part of one body is pulled, and what that does."""

    def __init__(self, body):
        self.body = body
        self.weight = sum(1.0 / p.inv_mass for p in body.P.values()) * GRAVITY      # whole: a man with one leg is no weaker
        self.pulls = {}             # Bone -> x his weight
        self._least = {}            # Bone -> (state of its flesh it was measured in, strength(...))
        self._torn = {}             # Bone -> cells torn, not whole yet

    def forget(self):
        """What had begun to tear is whole again."""
        self._torn = {}

    def update(self, dt, level, drags=()):
        """Once per frame, with what the physics did since the last one: tears what is pulled too hard. drags: the
        physics.Drags of the room. Returns [(bone, t)] of what begins to tear."""
        began = []
        if dt <= 0.0:
            return began
        share, unit = 1.0 - math.exp(-dt / EVENS), 1.0 / (dt * STEP * self.weight)
        for drag in drags:
            for bone in self.body.bones:
                if bone.a is drag.a and bone.b is drag.b:
                    dx, dy = drag.pull()
                    bone.stick.tug(drag.t, dx * dt / STEP, dy * dt / STEP)
        pulls = {}
        for bone in self.body.bones:
            stick = bone.stick
            for tone in bone.soft:                  # the muscles of his neck hold his head as well
                stick.pull += max(0.0, tone.pull)
                tone.pull = 0.0
            pull = self.pulls.get(bone, 0.0)
            pulls[bone] = pull = pull + (stick.pull * unit - pull) * share
            stick.pull = 0.0
            if pull <= 0.0 or _joint(bone.name) is None:
                continue
            state = (self.body.flesh.sheet(bone.name).wounded, level, bone.span)
            if self._least.get(bone, (None,))[0] != state:
                self._least[bone] = (state, strength(self.body, bone, level))
            least = self._least[bone][1]
            if least is None or pull <= least[0]:
                continue
            if bone not in self._torn:
                self._torn[bone] = 0.0
                began.append((bone, least[1]))
            self._tear(bone, least[1], RATE * (pull / max(0.01, least[0]) - 1.0) * dt, level)
        self.pulls = pulls
        return began

    def jerk(self, bone, energy, nx, ny, level):
        """Something that crushed this limb or his head goes on along (nx, ny) with `energy` (mass x px^2 / s^2), and takes it
        along if his joint cannot hold it. Pushed toward its own joint it pulls at nothing. Returns whether it tore."""
        if damage.part(bone.name) in ("torso_upper", "torso_lower") or not bone.attached:
            return False
        length = self.body.flesh.spec_length(bone.name)
        least = min([p for p in _places(self.body, bone, level) if (p[1] - bone.span[0]) * length <= AT_JOINT], default=None)
        dx, dy = bone.b.x - bone.a.x, bone.b.y - bone.a.y
        away = 1.0 + min(0.0, (dx * nx + dy * ny) / (math.hypot(dx, dy) or 1.0))
        if least is None or energy * away <= least[0] * self.weight * STRETCH:
            return False
        self._tear(bone, least[1], 1.0, level)
        return True

    def _tear(self, bone, t, share, level):
        """`share` of the width of a bone at t goes, from the outside in."""
        flesh = self.body.flesh
        bands = flesh.bands(bone.name)
        k = min(range(len(bands)), key=lambda n: abs(bands[n][0] - t))
        cells = bands[k][1]
        todo = self._torn.get(bone, 0.0) + min(1.0, share) * len(cells)
        self._torn[bone] = todo % 1.0
        if todo < 1.0:
            return
        torn = False
        sheet = flesh.look(bone)
        floors, w = flesh.floors(sheet, level), sheet.w
        n = len(cells)
        there = [i for _d, i in sorted((min(j, n - 1 - j), i) for j, i in enumerate(cells) if sheet.live[i] == sheet.sees)]
        beside = set(bands[k - 1][1] if k else ()) | set(bands[k + 1][1] if k + 1 < len(bands) else ())
        for i in there[:int(todo)]:
            for c in (i, i - 1, i + 1, i - w, i + w):
                if c == i or c in beside and NOISE[c % 4099] > RAGGED and sheet.live[c] == sheet.sees:
                    sheet.bone[c] = 0.0
                    sheet.take(c, 1.0, floors)
                    torn = True
        if torn:
            flesh.changed(sheet)
