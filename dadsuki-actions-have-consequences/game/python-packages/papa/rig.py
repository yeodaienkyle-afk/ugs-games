"""The dad's body as data: load and check rig.json, build a Body from it, find part images.

rig.json (mod/game/mod_assets/dad/rig.json), world px, pelvis centre = (0, 0), +y down,
front view (L = his left = screen right):
- "points": {name: [x, y, mass, radius]}
- "rigid": [[a, b], ...]                  rigid sticks between points (the torso blocks)
- "bones": [{"name", "a", "b", "width", "image", "parent", "layer", "anchors"?}]
     a = the joint the bone hangs from (cut there by Body.detach), b = its far end.
     parent = bone it hangs from (null for the one root). layer: draw order, low first.
     anchors (optional) = [[ax, ay], [bx, by]]: pixel positions of points a and b in the
     image; see bone_anchors() for the default.
     width = the part's drawn width across the bone (tools/cut_art.py measures it from the
     art): its default hit width, and its thickness against walls and floor (the bone's
     stick gets half_width = width / 2, physics rule 6).
     hit_width (optional, > 0, default width) and hit_extend (optional: px >= 0, or
     [past a, past b], default body.HIT_EXTEND): the box bullets look for the bone in. What
     touches him and the player's clicks go by his flesh instead (papa.skin).
- "joints": [{"bone", "a", "b", "c", "lo", "hi"}]   angle limits (deg), owned by "bone"
- "soft": [{"bone", "a", "b", "stiffness"}]          soft sticks, owned by "bone"
- "view" (optional): "front" (default) or "side"; a side rig is drawn facing right, and its two
  arms and legs may share images. A bone's "shade" (0..1, default 0) darkens the far ones.
- "torso": [point names]                 averaged by Body.torso_centre()
- "stand_hip_gap": pelvis height above the floor when standing (muscle target)
- "art_scale": art px per world px (the owner's ~800 px art for a ~325 px tall body)
Keys starting with "_" are comments. Owned joints and soft sticks are removed when their
bone is cut off.
"""
import collections
import json

from papa import flesh, skin
from papa.body import Body, Bone

ART_DIR = "mod_assets/dad/art"
PH_DIR = "mod_assets/dad/ph"
VIEWS = ("side", "front")
VIEW_FILES = {"front": ("rig.json", "flesh.json"), "side": ("rig_side.json", "flesh_side.json")}    # in mod_assets/dad
# view -> folders searched for a part image, best first; the last one has every part
VIEW_DIRS = {"front": (ART_DIR, PH_DIR), "side": ("mod_assets/dad/side",)}
OVERLAP = 12  # art px: default distance from an image end to its joint centre

BoneSpec = collections.namedtuple("BoneSpec", "name a b width image parent layer anchors hit_width hit_extend shade",
                                  defaults=(None, None, 0.0))
JointSpec = collections.namedtuple("JointSpec", "bone a b c lo hi")
SoftSpec = collections.namedtuple("SoftSpec", "bone a b stiffness")

_KEYS = ("points", "rigid", "bones", "joints", "soft", "torso", "stand_hip_gap", "art_scale")
_BONE_KEYS = ("name", "a", "b", "width", "image", "parent", "layer", "anchors", "hit_width", "hit_extend",
              "shade")


class RigSpec(object):
    flesh = None                      # papa.flesh.FleshMap, once load_view has read it

    def __init__(self, points, rigid, bones, joints, soft, torso, stand_hip_gap, art_scale, view="front"):
        self.points = points          # name -> (x, y, mass, radius)
        self.rigid = rigid            # [(a, b)]
        self.bones = bones            # [BoneSpec], parents before children
        self.joints = joints          # [JointSpec]
        self.soft = soft              # [SoftSpec]
        self.torso = torso            # [point name]
        self.stand_hip_gap = stand_hip_gap
        self.art_scale = art_scale
        self.view = view              # "front" or "side" (drawn facing right)
        self._by_name = {b.name: b for b in bones}

    def bone(self, name):
        return self._by_name[name]


def _num(v, where, positive=False):
    if isinstance(v, bool) or not isinstance(v, (int, float)) or v != v:
        raise ValueError("%s: expected a number, got %r" % (where, v))
    if positive and v <= 0:
        raise ValueError("%s: must be > 0, got %r" % (where, v))
    return float(v)


def _pair(v, where):
    if not isinstance(v, (list, tuple)) or len(v) != 2:
        raise ValueError("%s: expected [x, y], got %r" % (where, v))
    return (_num(v[0], where), _num(v[1], where))


def load_rig(data):
    """Check rig data (a dict parsed from rig.json) and return a RigSpec.
    Raises ValueError naming the bad key or name."""
    if not isinstance(data, dict):
        raise ValueError("rig: expected a JSON object")
    for k in _KEYS:
        if k not in data:
            raise ValueError("rig: missing key %r" % k)
    for k in data:
        if k not in _KEYS and k != "view" and not k.startswith("_"):
            raise ValueError("rig: unknown key %r" % k)

    view = data.get("view", "front")
    if view not in VIEWS:
        raise ValueError("view: expected one of %r, got %r" % (VIEWS, view))

    points = {}
    for name, v in data["points"].items():
        where = "points[%r]" % name
        if not isinstance(v, (list, tuple)) or len(v) != 4:
            raise ValueError("%s: expected [x, y, mass, radius]" % where)
        points[name] = (_num(v[0], where), _num(v[1], where),
                        _num(v[2], where + " mass", True), _num(v[3], where + " radius", True))

    def point(name, where):
        if name not in points:
            raise ValueError("%s: unknown point %r" % (where, name))
        return name

    rigid = []
    for i, ab in enumerate(data["rigid"]):
        where = "rigid[%d]" % i
        if not isinstance(ab, (list, tuple)) or len(ab) != 2:
            raise ValueError("%s: expected [a, b]" % where)
        rigid.append((point(ab[0], where), point(ab[1], where)))

    raw = {}
    for i, b in enumerate(data["bones"]):
        where = "bones[%d] %r" % (i, b.get("name"))
        for k in ("name", "a", "b", "width", "image", "parent", "layer"):
            if k not in b:
                raise ValueError("%s: missing key %r" % (where, k))
        for k in b:
            if k not in _BONE_KEYS and not k.startswith("_"):
                raise ValueError("%s: unknown key %r" % (where, k))
        if b["name"] in raw:
            raise ValueError("%s: duplicate bone name %r" % (where, b["name"]))
        if not isinstance(b["image"], str) or not b["image"]:
            raise ValueError("%s: bad image %r" % (where, b["image"]))
        anchors = b.get("anchors")
        if anchors is not None:
            if not isinstance(anchors, (list, tuple)) or len(anchors) != 2:
                raise ValueError("%s: anchors must be [[ax, ay], [bx, by]]" % where)
            anchors = (_pair(anchors[0], where + " anchors"), _pair(anchors[1], where + " anchors"))
        hit_width = b.get("hit_width")
        if hit_width is not None:
            hit_width = _num(hit_width, where + " hit_width", True)
        hit_extend = b.get("hit_extend")
        if hit_extend is not None:
            ext = hit_extend if isinstance(hit_extend, (list, tuple)) else [hit_extend, hit_extend]
            hit_extend = _pair(ext, where + " hit_extend")
            if min(hit_extend) < 0:
                raise ValueError("%s hit_extend: must be >= 0, got %r" % (where, b["hit_extend"]))
        shade = _num(b.get("shade", 0.0), where + " shade")
        if not 0.0 <= shade <= 1.0:
            raise ValueError("%s shade: must be 0..1, got %r" % (where, b["shade"]))
        raw[b["name"]] = BoneSpec(b["name"], point(b["a"], where + " 'a'"), point(b["b"], where + " 'b'"),
                                  _num(b["width"], where + " width", True), b["image"], b["parent"],
                                  _num(b["layer"], where + " layer"), anchors, hit_width, hit_extend,
                                  shade)
    roots = [b for b in raw.values() if b.parent is None]
    if len(roots) != 1:
        raise ValueError("bones: need exactly one root (parent null), found %d" % len(roots))
    for b in raw.values():
        if b.parent is not None and b.parent not in raw:
            raise ValueError("bones %r: unknown parent bone %r" % (b.name, b.parent))
    # parents before children (the order Body relies on); a cycle never reaches the root
    order = [b["name"] for b in data["bones"]]
    bones, done = [], set()
    while len(bones) < len(raw):
        ready = [raw[n] for n in order
                 if n not in done and (raw[n].parent is None or raw[n].parent in done)]
        if not ready:
            raise ValueError("bones: parent cycle among %s" % sorted(set(raw) - done))
        for b in ready:
            bones.append(b)
            done.add(b.name)

    def bone(name, where):
        if name not in raw:
            raise ValueError("%s: unknown bone %r" % (where, name))
        return name

    joints = []
    for i, j in enumerate(data["joints"]):
        where = "joints[%d]" % i
        lo, hi = _num(j.get("lo"), where + " lo"), _num(j.get("hi"), where + " hi")
        if lo > hi:
            raise ValueError("%s: lo %r > hi %r" % (where, lo, hi))
        joints.append(JointSpec(bone(j.get("bone"), where), point(j.get("a"), where + " 'a'"),
                                point(j.get("b"), where + " 'b'"), point(j.get("c"), where + " 'c'"),
                                lo, hi))

    soft = []
    for i, s in enumerate(data["soft"]):
        where = "soft[%d]" % i
        st = _num(s.get("stiffness"), where + " stiffness", True)
        if st > 1:
            raise ValueError("%s: stiffness must be <= 1, got %r" % (where, st))
        soft.append(SoftSpec(bone(s.get("bone"), where), point(s.get("a"), where + " 'a'"),
                             point(s.get("b"), where + " 'b'"), st))

    if not data["torso"]:
        raise ValueError("torso: needs at least one point")
    torso = [point(n, "torso") for n in data["torso"]]

    return RigSpec(points, rigid, bones, joints, soft, torso,
                   _num(data["stand_hip_gap"], "stand_hip_gap", True),
                   _num(data["art_scale"], "art_scale", True), view)


def load_view(view, read):
    """The RigSpec of a view with its flesh map. read(name) -> the text of a file in mod_assets/dad."""
    rig_file, flesh_file = VIEW_FILES[view]
    spec = load_rig(json.loads(read(rig_file)))
    spec.flesh = flesh.load_map(json.loads(read(flesh_file)), spec)
    return spec


def build_body(world, spec, x, floor_y):
    """Add the body to world, standing at x with its lowest point on floor_y."""
    lowest = max(y + r for (_, y, _, r) in spec.points.values())
    base_y = floor_y - lowest
    P = {n: world.add_point(n, x + px, base_y + py, m, r)
         for n, (px, py, m, r) in spec.points.items()}
    sticks, joints = [], []

    def stick(a, b, stiffness=1.0):
        s = world.add_stick(P[a], P[b], stiffness)
        sticks.append(s)
        return s

    for a, b in spec.rigid:
        stick(a, b)
    by_name = {}
    for bs in spec.bones:
        own = [s for s in sticks if s.stiffness == 1.0 and {s.a.name, s.b.name} == {bs.a, bs.b}]
        bone = Bone(bs.name, P[bs.a], P[bs.b], bs.width, bs.image,
                    by_name[bs.parent] if bs.parent else None, bs.layer,
                    hit_width=bs.hit_width, hit_extend=bs.hit_extend)
        bone.stick = own[0] if own else stick(bs.a, bs.b)
        bone.stick.half_width = bs.width / 2.0      # its drawn width stays out of walls (rule 6)
        bone.anchors = bs.anchors
        by_name[bs.name] = bone
    for js in spec.joints:
        j = world.add_joint(P[js.a], P[js.b], P[js.c], js.lo, js.hi)
        joints.append(j)
        by_name[js.bone].joints.append(j)
    for ss in spec.soft:
        by_name[ss.bone].soft.append(stick(ss.a, ss.b, ss.stiffness))
    body = Body(world, P, [by_name[b.name] for b in spec.bones], sticks, joints,
                [P[n] for n in spec.torso], spec.stand_hip_gap, spec.view)
    if spec.flesh is not None:
        body.flesh = flesh.Flesh(spec, body)
        body.skin = skin.Skin(body, body.flesh)
        body.skin.refresh()         # now, and not in the first step of a fight
    return body


def bone_anchors(bone, image_w, image_h):
    """Pixel positions of the bone's points a and b inside its image: ((ax, ay), (bx, by)).
    bone is a BoneSpec or Bone. Default (no anchors in rig.json): centred, a = top + 12 px,
    b = bottom - 12 px, i.e. a part drawn straight and pointing down as the art README asks.
    The renderer places, scales and rotates the image so these land on the bone's points."""
    if bone.anchors is not None:
        return bone.anchors
    cx = image_w / 2.0
    return (cx, float(OVERLAP)), (cx, float(image_h - OVERLAP))


def resolve_part_image(name, loadable, view="front"):
    """Ren'Py path (relative to game/) of a part image: the first of the view's
    folders that has it. loadable(rel_path) -> bool: renpy.loadable in game (it also
    sees archives), a file check against a game dir in tests."""
    dirs = VIEW_DIRS[view]
    for d in dirs[:-1]:
        path = "%s/%s.png" % (d, name)
        if loadable(path):
            return path
    return "%s/%s.png" % (dirs[-1], name)
