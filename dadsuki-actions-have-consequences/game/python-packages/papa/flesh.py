"""His flesh as a map of small cells: what every hit really does to him, where it was done.

Pure simulation (no Ren'Py). Body.flesh is one Flesh, new with every body. His body in its resting pose is
covered by five sheets of cells (head and trunk, two arms, two legs); a cell is CELL room px, about 1 cm on
him. The maps are made from the part pictures by tools/make_flesh_maps.py.

    locate(bone, x, y)    where a spot of the room is in that bone's sheet, bent skin undone
    room(bone, cx, cy)    and back
    press(...)            a blunt blow: bruises, cracks, breaks bones and caves him in where it lands
    left(name, t)         how much flesh and bone is left at a spot of a limb
    floors(sheet, level)  what this level lets each cell lose
    update(dt)            bruises come up
What takes flesh away is papa.wounds, what comes off then papa.sever; parts(sheet, piece) says what hangs together.

For drawing: Flesh.sheets, and of each Sheet `pixels()` and `version` (rises with every change).

Tolerances and costs, the balance of all damage, are the tables below. docs/superpowers/specs/
2026-12-22-flesh-map-design.md section 8 says what must come out of them.
"""
import collections
import itertools
import math
import operator
import random
import re

from papa import flex
from papa.physics import seg_dist

CELL = 2.0

# --- what he is made of ---------------------------------------------------------------------------------
# letter in the map file -> tissue
TISSUES = {"h": "hair", "s": "skin", "f": "flesh", "b": "limb bone", "k": "skull", "j": "face bone", "r": "ribs",
           "v": "spine", "p": "pelvis", "m": "small bones", "n": "brain", "l": "lung", "e": "heart", "g": "gut"}
COVERS = {"c": "shirt", "t": "trousers", "o": "shoe"}
NONE = 0
CODES = {letter: i + 1 for i, letter in enumerate(TISSUES)}         # letter -> the number kept per cell
LETTERS = {i: letter for letter, i in CODES.items()}
BONY = frozenset(CODES[c] for c in "bkjrvpm")
HAIR = CODES["h"]

# --- what a cell can lose --------------------------------------------------------------------------------
OPEN_AT = 0.4               # of its thickness left: under that the inside shows
GONE = 0.05                 # less than this left is nothing
WET_FULL, OPEN = 127, 128   # how sheets tell the drawing that a cell is wet, and that it is open ...
CHARS, ACID = 127, 128      # ... how much it is charred, and that acid is eating it
# --- how it comes back (papa.mending, papa.regrow) ----------------------------------------------------------
GROWN, GROWN_WET = 0.2, 0.45        # of a new cell's thickness, and how wet it is
SHUTS_AT, SKINS_OVER = 0.7, 0.96    # of its thickness, from which skin comes over a cell from beside it, and by itself
PATCH = 40                  # new cells from which his outline is looked at again at once; fewer wait for the next look at his skin
SETTLES = 0.004             # of it that comes back in a step however little is left to mend
FAINT = {"dent_x": 0.25, "dent_y": 0.25}    # less of these (else 0.02) is gone
# What a level leaves of a cell, whatever hits it. Minimal: all. Standard: only what lies nearer his skin than OUTER of the way
# to his middle can go, so nothing comes off him; his skull, spine and pelvis open but stay. Max: all but the spine of his chest
# and his pelvis, which hold the rest.
CORE_KEPT, SKULL_KEPT, SPINE_KEPT = 0.5, 0.2, 0.15
OUTER = 0.4

# --- the balance of blunt blows -------------------------------------------------------------------------
# A shell (skull, ribs, face, pelvis, spine) gives by pressure: points of damage.blow_damage per px of width that
# touches him. Under half of this nothing lasts; from half on it cracks: weaker there for good.
SHELL = {"k": 3.2, "j": 2.6, "r": 1.7, "v": 4.5, "p": 3.6}
CAVE = {"k": 1.3, "j": 1.6, "r": 1.7, "v": 0.5, "p": 0.8}       # px it caves in per point per px beyond that
# A limb bone gives by all of the load, whichever part of it is touched: points.
ROD = {"upper_arm": 37.0, "forearm": 32.0, "hand": 31.0, "thigh": 45.0, "shin": 36.0, "foot": 31.0}
# A bone is one piece: what breaks it goes on through it and into the bones that touch it, less by 2/3 every so many cells. There
# too it breaks what cannot take it, cracks what can only just, and what gave or cracked sinks in with the rest.
CARRIES = 9.0               # cells, on the head and the trunk
CARRIES_ROD = 4.5           # along a limb
BESIDE = 24                 # cells beside a blow that are looked at
# Bone needs something to stand on. Broken bone stands out over what caved in beside it by so many cells for each cell away;
# sound bone stands free, but breaks the more, the further out it is, all of it from so many cells beyond that.
STANDS, OVERHANGS = 0.5, 14.0
FOLLOWS = 0.88              # of that, for each cell further on where there is no bone: hair, the edge of his belly
ROD_CAVE, ROD_CAVE_MOST = 1.6, 0.22     # px a limb is bent in for each time over; at most this share of its width
CUSHION = 0.985             # what each cell of flesh over a bone leaves of the pressure
GIVES = 2.0                 # cells a hard flat thing sinks into round flesh before that stops it
WHOLE = 64.0                # px: as wide as the floor or a wall is to him
RIB_WIDTH, RIB_DENT = 16.0, 5.0     # a broken rib for so many px of the cage that gave, and one more for so many it caved in
UNDER_SKIN = 16.0           # px under his skin that a blow may be told to land: the middle of what touches him, or his own bone on the floor
COMES = 16.0                # cells outside his outline that a blow may be told to come from
TURNS = 12.0                # cells his skin may lie nearer or further beside where he was met, and still be met
INSIDE = "inside"
DEEP = 12                   # cells under the skin where a bone still feels the blow
SPRINGS = (4.0, 9.0)        # cells of flesh over a broken bone: up to so many it stays caved in, from so many it springs back
# level -> px on the head, elsewhere. A skull is stiff: a blow that would push it in further breaks it open (papa.wounds.opens).
DENT_LIMIT = {"minimal": (0.0, 0.0), "standard": (6.0, 8.0), "max": (9.0, 31.0)}
SKULL = "kj"                # what is that stiff: skull and face, not his neck
UNSEEN = 0.25               # px of a dent that cannot be seen
DENT_STEPS = 4              # per px, as the drawing gets them: a dent must stay under 128 of these
BRUISE_FROM, BRUISE_FULL = 0.25, 1.6        # points per px: no bruise yet, a full one
SPLITS, SPLIT_CELLS = 2.6, 3                # points per px at which skin right over bone splits; cells to each side at most
PULPS = 0.12                # of a cell that a point per px takes where the bone under it is broken already
BRUISE_CELLS = 7            # cells deep it shows
BRUISE_FADES = 3.0          # cells beside what hit him in which 2/3 of it is gone
BRUISE_TIME = 20.0          # s to its full colour
BRUISE_TICK = 0.5           # s between two steps of that
BRUISE_CLOTH, BRUISE_HAIR = 0.25, 0.3       # how much of one shows through these (a full tint turned the shirt purple)
# what shows where he is open: under the skin, further in, deep in; and the tissues that are not red
FAT, RAW, DEEP_RED = (176, 74, 62), (150, 32, 34), (112, 18, 24)
INSIDE_LOOK = dict.fromkeys("bkjrvpm", (222, 208, 184))
INSIDE_LOOK.update(n=(206, 146, 146), l=(170, 82, 88), e=(126, 14, 24), g=(178, 104, 92))
ONE_BLOW = 0.1              # s: what meets the same spot of him this close together is one blow, felt at its hardest

Touch = collections.namedtuple("Touch", "x y width before sinks crush way mass grinds cuts",
                               defaults=(4.0, 0.0, 4.0, 1.0, None, None, False, None))
Touch.__doc__ = """Where in the room something met him and how wide it is there (px). before: points of this same
blow that he has taken already (it bounced on him: papa.injury.fresh_blow). sinks: px that it and his flesh give
before it stops: how much of a flat thing touches round flesh. crush: a heavy thing presses on: its points times this.
way: the unit vector it goes in by, if that is not the way it pushes him. mass: behind it, or None. Of a blade, width 0 says
that it is its point; grinds: it is a running chain, which wears down what it cannot cut through; cuts: papa.blades.Cuts, of a
blade that is in him: just that is cut."""
Pressed = collections.namedtuple("Pressed", "gave tissue ribs dent ratio over past", defaults=(0.0, 0.0))
Pressed.__doc__ = """What a blow did: gave: a bone broke; tissue: the letter of the bone it reached, or None; ribs: how
many broke; dent: px he caved in; ratio: its load against what the bone takes (from .5 it cracked);
over: against what the bone took when it was whole; past: px that it would have gone further into his skull, were that not stiff."""

SheetMap = collections.namedtuple("SheetMap", "name bones x0 y0 w h owner tissue cloth artery")
SheetMap.__doc__ = """The fixed part of a sheet. Cell i = row * w + col is centred on the resting spot
(x0 + (col + .5) * CELL, y0 + (row + .5) * CELL), his pelvis = (0, 0). owner[i]: 1 + the index in `bones` of the
bone it belongs to, 0: no cell; tissue[i]: a number of CODES; cloth[i], artery[i]: the letter's code, 0 for none
(cloth c shirt, t trousers, o shoe; artery A great, a small)."""
FleshMap = collections.namedtuple("FleshMap", "sheets stamp")


def load_map(data, spec):
    """Check a map (parsed from flesh.json) against its rig and return a FleshMap; ValueError says what is
    wrong with it."""
    if data.get("cell") != CELL:
        raise ValueError("flesh map: cell %r, expected %r" % (data.get("cell"), CELL))
    sheets, seen = [], []
    for s in data["sheets"]:
        where, bones = "flesh map %r" % s["name"], tuple(s["bones"])
        h, w = len(s["owner"]), len(s["owner"][0])
        for layer in ("owner", "tissue", "cloth", "artery"):
            if len(s[layer]) != h or any(len(row) != w for row in s[layer]):
                raise ValueError("%s: %s is not %d x %d cells" % (where, layer, w, h))
        owner = bytes(0 if c == "." else int(c) for row in s["owner"] for c in row)
        if max(owner) > len(bones):
            raise ValueError("%s: a cell of bone %d, there are %d" % (where, max(owner), len(bones)))
        letters = "".join(s["tissue"])
        unknown = set(letters) - set(CODES) - {"."}
        if unknown:
            raise ValueError("%s: unknown tissue %r" % (where, sorted(unknown)[0]))
        tissue = bytes(CODES.get(c, NONE) for c in letters)
        if any(bool(o) != bool(t) for o, t in zip(owner, tissue)):
            raise ValueError("%s: a cell with a bone but no tissue, or the other way round" % where)
        cloth, artery = (bytes(0 if c == "." else ord(c) for row in s[k] for c in row) for k in ("cloth", "artery"))
        sheets.append(SheetMap(s["name"], bones, float(s["x0"]), float(s["y0"]), w, h, owner, tissue, cloth, artery))
        seen += bones
    if sorted(seen) != sorted(b.name for b in spec.bones):
        raise ValueError("flesh map: its bones are not those of the rig")
    return FleshMap(tuple(sheets), data.get("stamp"))


class Sheet(object):
    """One sheet of him, as he is now. All per cell, in the order of its SheetMap."""
    __slots__ = ("map", "w", "h", "owner", "flesh", "bone", "live", "open", "char", "acid", "dent_x", "dent_y", "bruise", "shown",
                 "rising", "torn", "lost", "sees", "wounded", "version", "shape", "wet", "force", "_soaked", "_picture", "_sound",
                 "_at_rest", "_grown")
    NOT_IN_SCENE = ("_soaked", "_picture")      # made from the rest

    def __init__(self, fixed):
        self.map, self.w, self.h = fixed, fixed.w, fixed.h
        n = fixed.w * fixed.h
        self.owner = fixed.owner
        self.flesh = [1.0 if o else 0.0 for o in fixed.owner]       # 1 whole .. 0 a hole
        self.bone = [1.0 if t in BONY else 0.0 for t in fixed.tissue]
        self.live = bytearray(1 if o else 0 for o in fixed.owner)   # 0 no flesh here, else 1 + the piece it hangs on
        self.open = bytearray(n)    # 1: the skin on our side is gone
        self.char = [0.0] * n       # 0..1 burnt
        self.acid = bytearray(n)    # 1: acid is eating it
        self.torn = False           # it lost cells or bone since papa.sever last looked
        self.lost = []              # (cell, piece it was of): what went since then
        self.sees = 1               # the piece that at() finds (Flesh.look), as in live
        self.wounded = 0            # rises when flesh or bone went
        self.dent_x, self.dent_y = [0.0] * n, [0.0] * n     # px its surface was pushed: what shows here was that far back
        self.bruise = [0.0] * n     # 0..1, and what shows of it so far
        self.shown = [0.0] * n
        self.rising = set()         # cells whose bruise is still coming up
        self.wet = bytearray(n)     # 0..WET_FULL: blood on it
        self.version = 0
        self.shape = 0              # rises when his outline may be another: a cell went, came back, changed piece or was pushed in
        self.force = {}             # cell of `lost` -> how many times over it was destroyed, if that was more than once
        self._soaked = set()        # cells that got wet since the picture was made
        self._picture = None        # (the version it shows, its bytes)
        self._grown = 0             # cells that came back since `shape` last rose
        self._at_rest = -1          # `version` when there was last nothing in here to mend
        self._sound = 0             # `wounded` when all of him in here was last seen to be whole

    def at(self, cx, cy):
        """The cell that lies at (cx, cy) now, where he is dented: a number, or -1 for none (outside him, a hole)."""
        i = self.spot(cx, cy)
        if i < 0:
            return -1
        dx, dy = self.dent_x[i], self.dent_y[i]
        if dx or dy:
            i = self.spot(cx - dx / CELL, cy - dy / CELL)
        return i if i >= 0 and self.live[i] == self.sees else -1

    def edge(self, i):
        """Whether cell i has nothing beside it on some side."""
        w, live = self.w, self.live
        col = i % w
        return (col == 0 or col == w - 1 or i < w or i >= len(live) - w
                or not (live[i - 1] and live[i + 1] and live[i - w] and live[i + w]))

    def outermost(self, i):
        """Whether cell i is at the outside of him as he was whole."""
        w, owner = self.w, self.owner
        col = i % w
        return (col == 0 or col == w - 1 or i < w or i >= len(owner) - w
                or not (owner[i - 1] and owner[i + 1] and owner[i - w] and owner[i + w]))

    def take(self, i, share, floors, force=1.0):
        """Take `share` of the thickness of cell i, as far as floors[i] lets it go. What is beside a hole is open. force: how
        many times what it takes to destroy the cell reached it."""
        was = self.flesh[i]
        now = max(floors[i], was - share)
        if now < GONE:
            now = 0.0
        if now >= was:
            return
        self.flesh[i] = now
        if now:
            if now < OPEN_AT:
                self.open[i] = 1
            return
        self.bone[i] = 0.0
        self.lost.append((i, self.live[i] - 1))
        self.live[i] = 0
        self.shape += 1
        if force > 1.0:
            self.force[i] = force
        for k in (i - 1, i + 1, i - self.w, i + self.w):
            if 0 <= k < len(self.live) and self.live[k] and floors[k] < 1.0:
                self.open[k] = 1

    @property
    def missing(self):
        """How many of its cells are not his: gone, or of a part that came off."""
        return len(self.owner) - self.owner.count(0) - self.live.count(1)

    def wash(self):
        """No acid eats at him any more."""
        if any(self.acid):
            self.acid = bytearray(len(self.acid))
            self.version += 1

    def grow(self, i):
        """Cell i is his again: raw, thin and new, whoever had it."""
        bony = self.map.tissue[i] in BONY
        self.live[i], self.open[i] = 1, 1
        self.flesh[i], self.bone[i] = GROWN, GROWN if bony else 0.0
        self.char[i] = self.dent_x[i] = self.dent_y[i] = self.bruise[i] = self.shown[i] = 0.0
        self.acid[i] = 0
        self.rising.discard(i)
        self.wet[i] = int(GROWN_WET * WET_FULL)
        self._grown += 1
        if self._grown >= PATCH:
            self.show_grown()

    def show_grown(self):
        """His outline takes in the last of what grew."""
        if self._grown:
            self._grown = 0
            self.shape += 1

    def _deepest(self):
        """px that he is dented at most, along the sheet or across it."""
        return max(max(self.dent_x), -min(self.dent_x), max(self.dent_y), -min(self.dent_y))

    def mend(self, share, all_shut):
        """What is there of him mends, so much of the way (1: whole); what is missing stays so. A wound shuts from its edges
        inward, a cell a call; beside a hole only if all_shut. Returns whether there was anything to mend."""
        self.show_grown()
        if self._at_rest == self.version:
            return False
        left, live, w, n = 1.0 - share, self.live, self.w, len(self.live)
        found, deep = False, self._deepest()
        for name in ("char", "dent_x", "dent_y", "bruise", "shown"):
            values = getattr(self, name)
            if any(values):
                faint = FAINT.get(name, 0.02)
                now = [v if k != 1 else v * left if abs(v * left) > faint else 0.0 for v, k in zip(values, live)]
                if now != values:
                    values[:] = now
                    found = True
        if int(deep) != int(self._deepest()):       # by whole px: his outline need not follow each bit of it
            self.shape += 1
        if self.rising:
            self.rising = {i for i in self.rising if live[i] != 1}
        for name in ("acid", "wet"):
            values = getattr(self, name)
            if any(values):
                now = bytearray(v if k != 1 else int(v * left) for v, k in zip(values, live))
                if now != values:
                    setattr(self, name, now)
                    found = True
        if self._sound != self.wounded:
            hurt = False
            for i, k in enumerate(live):
                if k != 1:
                    continue
                if self.flesh[i] < 1.0:
                    more = self.flesh[i] + (1.0 - self.flesh[i]) * share + SETTLES
                    self.flesh[i], hurt = min(1.0, more), True
                if self.bone[i] < 1.0 and self.map.tissue[i] in BONY:
                    more = self.bone[i] + (1.0 - self.bone[i]) * share + SETTLES
                    self.bone[i], hurt = min(1.0, more), True
            shut = []
            for i in itertools.compress(range(n), self.open):
                if live[i] != 1:
                    continue
                hurt = True
                beside = [k for k in (i - 1, i + 1, i - w, i + w) if 0 <= k < n and self.owner[k]]
                if self.flesh[i] < SHUTS_AT or not all_shut and any(live[k] != 1 for k in beside):
                    continue
                if share >= 1.0 or self.flesh[i] >= SKINS_OVER or any(live[k] == 1 and not self.open[k] for k in beside):
                    shut.append(i)
            for i in shut:
                self.open[i] = 0
            self.wounded += 1           # what is worked out from it is worked out again
            if not hurt:
                self._sound = self.wounded
            found = found or hurt
        if found:
            self.version += 1
        else:
            self._at_rest = self.version
        return found

    def stuff(self, i, outside):
        """What a bit of cell i looks like: of its outside, or of what is under that."""
        tissue = self.map.tissue[i]
        if outside:
            cloth = COVERS.get(chr(self.map.cloth[i]))
            return cloth or ("hair" if tissue == HAIR else "skin")
        return "bone" if tissue in BONY else "brain" if tissue == CODES["n"] else "flesh"

    def soak(self, i, much):
        """Blood on cell i: at least so much of all it can hold, 0..1."""
        much = int(much * WET_FULL)
        if much > self.wet[i]:
            self.wet[i] = much
            self._soaked.add(i)

    def pixels(self):
        """What the shader of pg_flex.rpy reads, RGBA per cell, three pictures one below the other: what is there (the piece
        as in live; how wet, 0..WET_FULL, and OPEN more where he is open; char, 0..CHARS, and ACID more where acid eats him), dent x, dent y (128 + px * DENT_STEPS) and the bruise that shows, and the
        colour of his inside. What his picture shows beside the cells goes with the nearest cell."""
        look = _look(self.map)
        if self._picture is not None and self._picture[0] == self.version:
            out = self._picture[1]
            if self._soaked:        # often, so only that is painted again
                for i in self._soaked:
                    for k in look.shows(i):
                        out[4 * k + 1] = self.wet[i] + (OPEN if self.open[i] else 0)
                self._soaked.clear()
            return bytes(out)
        n = self.w * self.h
        self._soaked.clear()
        out = bytearray(b"\xff") * (12 * n)
        out[0:4 * n:4] = bytes(look.near(self.live))
        out[1:4 * n:4] = bytes(look.near(bytes(map(operator.add, self.wet, bytes(self.open).replace(b"\x01", bytes((OPEN,)))))))
        burnt = bytes(map(int, map(float(CHARS).__mul__, self.char))) if any(self.char) else bytes(n)
        if any(self.acid):
            burnt = bytes(map(operator.add, burnt, self.acid.replace(b"\x01", bytes((ACID,)))))
        out[2:4 * n:4] = bytes(look.near(burnt))
        for k, dents in enumerate((self.dent_x, self.dent_y)):
            out[4 * n + k:8 * n:4] = bytes(map(int, map((128.5).__add__, map(float(DENT_STEPS).__mul__, dents)))) if any(dents) else b"\x80" * n
        out[4 * n + 2:8 * n:4] = bytes(map(int, map(operator.mul, self.shown, look.bruise))) if any(self.shown) else bytes(n)
        out[8 * n:] = look.inside
        self._picture = self.version, out
        return bytes(out)

    @property
    def picture(self):
        """Changes when pixels() does."""
        return self.version, bool(self._soaked)

    def spot(self, cx, cy):
        """The number of the place (cx, cy), whatever is there; -1 outside the sheet."""
        if 0.0 <= cx < self.w and 0.0 <= cy < self.h:
            return int(cy) * self.w + int(cx)
        return -1


    def meets(self, cx, cy, dx, dy):
        """The steps along (dx, dy) from (cx, cy) to the first of him that is still there, or None. The middle of a wide
        thing can lie over a dent or a hole: there it goes on as deep as that is, as long as it is where he was."""
        s = out = 0.0
        while out <= COMES:
            x, y = cx + dx * s, cy + dy * s
            if self.at(x, y) >= 0:
                return s
            i = self.spot(x, y)
            out = 0.0 if i >= 0 and self.owner[i] else out + 0.5
            s += 0.5
        return None


class Flesh(object):
    NOT_IN_SCENE = ("textures",)        # pg_flex.rpy keeps them here

    def __init__(self, spec, body):
        self.spec, self.body = spec, body
        self.sheets = [Sheet(m) for m in spec.flesh.sheets]
        self._sheet = {name: s for s in self.sheets for name in s.map.bones}
        self._muscle = {}           # bone name -> (Sheet.wounded, share left)
        self.struck = {}            # bone name -> how many times over bullets destroyed what they met there this frame
        self.load = {}              # Sheet -> {(x, y) of 2 x 2 cells: [points bullets left there this frame, their way]} (papa.wounds.swell)
        self._tick = 0.0
        self._now = 0.0
        self._recent = []           # (clock, sheet, x, y, cells to each side, pressure) of the last blows
        for b in body.bones:        # now, not in the middle of a fight; once for all bodies of a view
            self.bands(b.name)
            self.cells(b)
        for sheet in self.sheets:
            _look(sheet.map)
            for level in DENT_LIMIT:
                self.floors(sheet, level)

    def sheet(self, name):
        """The Sheet that the bone of this name is in."""
        return self._sheet[name]

    def look(self, bone):
        """The Sheet of a bone, which now finds the cells of the piece that this bone belongs to."""
        sheet = self._sheet[bone.name]
        sheet.sees = bone.piece + 1
        return sheet

    def bone_at(self, sheet, i, piece=None, bones=None):
        """The Bone that cell i of this sheet is on now, or None if nothing is there. piece, bones: of a cell that went, the
        piece it was of, and the bones there were."""
        live, owner = sheet.live[i], sheet.owner[i]
        if piece is None:
            piece = live - 1
        if piece < 0:
            return None
        name = sheet.map.bones[owner - 1]
        found = [b for b in (self.body.bones if bones is None else bones) if b.name == name and b.piece == piece]
        if len(found) > 1:                      # broken in the middle: the half that has it
            t = self.along(sheet, i)
            found.sort(key=lambda b: max(b.span[0] - t, t - b.span[1], 0.0))
        return found[0] if found else None

    def along(self, sheet, i):
        """How far along its whole bone cell i lies: 0 at the bone's a, 1 at b."""
        b = self.spec.bone(sheet.map.bones[sheet.owner[i] - 1])
        (ax, ay), (bx, by) = self.spec.points[b.a][:2], self.spec.points[b.b][:2]
        x = sheet.map.x0 + (i % sheet.w + 0.5) * CELL - ax
        y = sheet.map.y0 + (i // sheet.w + 0.5) * CELL - ay
        return (x * (bx - ax) + y * (by - ay)) / ((bx - ax) ** 2 + (by - ay) ** 2)

    def floors(self, sheet, level):
        """Per cell of a sheet: how much of it is left whatever hits it, at this level."""
        key = (sheet.map, level)
        if key not in _FLOORS:
            _FLOORS[key] = _floors(sheet.map, level, [cells for name in sheet.map.bones for _t, cells, _b in self.bands(name)])
        return _FLOORS[key]

    def cells(self, bone):
        """The cells of the whole bone, whatever is there now."""
        key = (self._sheet[bone.name].map, bone.name)
        if key not in _CELLS:
            mine = key[0].bones.index(bone.name) + 1
            _CELLS[key] = [i for i, o in enumerate(key[0].owner) if o == mine]
        return _CELLS[key]

    def near(self, bone, x, y):
        """px from the spot (x, y) of the room to the skin of a bone, about."""
        return max(0.0, seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)[0] - bone.width / 2.0)

    def changed(self, sheet):
        """Something took flesh or bone of this sheet away: papa.sever has to look at it, and the drawing too."""
        sheet.torn = True
        sheet.wounded += 1
        sheet.version += 1

    # --- from the room to a cell and back -------------------------------------------------------------
    def _frame(self, bone, ends):
        """What locate and room share: (sheet, resting spot of its a, joints as (origin, axis, Link, angle, child
        side), cos and sin of its turn). In the frame of the bone as it lies in him: mirrored when he looks left."""
        spec, flip = self.spec, bone.flip
        b = spec.bone(bone.name)
        (ax, ay), (bx, by) = spec.points[b.a][:2], spec.points[b.b][:2]
        t0, t1 = bone.span
        side = -1.0 if flip else 1.0
        far = ((bx - ax) * (t1 - t0) * side, (by - ay) * (t1 - t0))
        joints = []
        for end, origin, child in ((ends[0], (0.0, 0.0), True), (ends[1], far, False)):
            if end is not None:
                k, angle = end
                joints.append((origin, (k.axis[0] * side, k.axis[1]), k, angle, child))
        turn = flex.turn_of(spec, bone)
        return self._sheet[bone.name], ax + (bx - ax) * t0, ay + (by - ay) * t0, side, joints, math.cos(turn), math.sin(turn)

    def locate(self, bone, x, y, ends=None):
        """(cx, cy): where the spot (x, y) of the room, taken as part of this bone, is in its sheet, in cells.
        ends: papa.flex.joints_of(...)[bone], if the caller has it."""
        if ends is None:
            ends = flex.joints_of(self.spec, self.body)[bone]
        sheet, ax, ay, side, joints, c, s = self._frame(bone, ends)
        x, y = x - bone.a.x, y - bone.a.y
        x, y = x * c + y * s, y * c - x * s
        for (ox, oy), axis, k, angle, child in reversed(joints):
            x, y = flex.unbend(x - ox, y - oy, axis, k.parent, k.child, angle, child)
            x, y = x + ox, y + oy
        return (ax + x * side - sheet.map.x0) / CELL, (ay + y - sheet.map.y0) / CELL

    def room(self, bone, cx, cy, ends=None):
        """Where the place (cx, cy) of its sheet is in the room, as part of this bone."""
        if ends is None:
            ends = flex.joints_of(self.spec, self.body)[bone]
        sheet, ax, ay, side, joints, c, s = self._frame(bone, ends)
        x, y = (sheet.map.x0 + cx * CELL - ax) * side, sheet.map.y0 + cy * CELL - ay
        for (ox, oy), axis, k, angle, child in joints:
            x, y = flex.bend(x - ox, y - oy, axis, k.parent, k.child, angle, child)
            x, y = x + ox, y + oy
        return bone.a.x + x * c - y * s, bone.a.y + x * s + y * c

    def way(self, bone, x, y, ux, uy, ends=None):
        """(cx, cy, ux, uy): the spot (x, y) and the direction (ux, uy) of the room in its sheet."""
        if ends is None:
            ends = flex.joints_of(self.spec, self.body)[bone]
        cx, cy = self.locate(bone, x, y, ends)
        fx, fy = self.locate(bone, x + ux * CELL, y + uy * CELL, ends)
        dx, dy = fx - cx, fy - cy
        n = math.hypot(dx, dy) or 1.0
        return cx, cy, dx / n, dy / n

    # --- a blunt blow ---------------------------------------------------------------------------------
    def press(self, bone, t, ux, uy, points, touch=None, load=1.0, level="max"):
        """A blow of `points` at fraction t of bone pushes him along the unit vector (ux, uy). touch: Touch, or None
        for the floor, a wall or whatever else is wider than him. load: how much the way it came helps to break a
        limb bone (papa.injury._load). Returns Pressed."""
        sheet = self.look(bone)
        part = flex.part(bone.name)
        x, y = (touch.x, touch.y) if touch else (bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t)
        cx, cy, dx, dy = self.way(bone, x, y, ux, uy)
        half = (touch.width if touch else WHOLE) / CELL / 2.0
        deep = ((0.0 if touch else bone.width / 2.0) + UNDER_SKIN) / CELL
        beside = BESIDE if max(DENT_LIMIT[level]) else 0        # nothing sinks where nothing dents
        face = self.face(sheet, cx, cy, dx, dy, half, deep, beside)
        if face is INSIDE:          # it came along him, at the round end of a bone in the middle of him: from the side then
            px, py = self.locate(bone, bone.a.x, bone.a.y)
            qx, qy = self.locate(bone, bone.b.x, bone.b.y)
            n = math.hypot(qx - px, qy - py) or 1.0
            ox, oy = (py - qy) / n, (qx - px) / n
            side = 1.0 if (cx - px) * ox + (cy - py) * oy < 0.0 else -1.0
            dx, dy = ox * side, oy * side
            face = self.face(sheet, cx, cy, dx, dy, half, deep + bone.width / CELL, beside)
        if face is None or face is INSIDE:
            return Pressed(False, None, 0, 0.0, 0.0)
        cx, cy, first, columns = face
        sinks = touch.sinks / CELL if touch else GIVES
        met = [o for o, s in columns if abs(o) <= half + 0.01 and s - first <= sinks]
        width = max(1.0, len(met) / (2.0 * int(half + 0.01) + 1.0) * 2.0 * half) * CELL        # its own width, not whole cells of it
        before = touch.before if touch else 0.0
        whole = (points + before) * (touch.crush if touch else 1.0)
        pressure, before = whole / width, max(before * (touch.crush if touch else 1.0) / width, self._felt(sheet, cx, cy, half))
        self._recent.append((self._now, sheet, cx, cy, half, pressure))
        self._bruise(sheet, cx, cy, dx, dy, columns, first, half, pressure)
        self._split(sheet, cx, cy, dx, dy, columns, first, half, pressure, level)
        if part in ROD:
            return self._rod(sheet, bone, part, t, whole * load, (cx, cy, dx, dy), columns, first, half, level)
        return self._shell(sheet, part, (cx, cy, dx, dy), columns, first, half, pressure,
                           before, level)

    def _felt(self, sheet, cx, cy, half):
        """The pressure this spot has just taken from the same blow: a thing that meets two of his bones at once, or
        bounces, does not hit him twice."""
        self._recent = [r for r in self._recent if self._now - r[0] < ONE_BLOW]
        return max([p for _at, s, x, y, h, p in self._recent
                    if s is sheet and math.hypot(x - cx, y - cy) < h + half + GIVES] or [0.0])

    @staticmethod
    def face(sheet, cx, cy, dx, dy, half, deep=60.0, beside=0):
        """Where a thing `half` cells to each side meets him, coming along (dx, dy) at (cx, cy): (x, y of his skin
        there, the least depth, [(cells beside it, depth of his skin there)]: a little wider than the thing, and `beside` cells
        more), None if he is not there, INSIDE if his skin is more than `deep` cells back from (cx, cy)."""
        s, step = 0.0, 0.5
        if sheet.at(cx, cy) >= 0:           # in him: back out to his skin
            while s >= -deep and (sheet.at(cx + dx * s, cy + dy * s) >= 0 or sheet.at(cx + dx * (s - 1.0), cy + dy * (s - 1.0)) >= 0):
                s -= step
            if s < -deep:
                return INSIDE
            s += step
        else:
            s = sheet.meets(cx, cy, dx, dy)
            if s is None or s > TURNS:      # a hole there: a wider thing meets its rim first
                n = int(half)
                rim = [r for r in (sheet.meets(cx - dy * o, cy + dx * o, dx, dy) for o in range(-n, n + 1)) if r is not None]
                if not rim:
                    return None
                s = min(rim) if s is None or s > min(rim) + TURNS else s
        cx, cy = cx + dx * s, cy + dy * s
        columns = []
        n = max(1, int(half + 0.5)) + 2 + beside
        for o in range(-n, n + 1):
            x, y = cx - dy * o, cy + dx * o
            s = 0.0
            if sheet.at(x, y) >= 0:
                out = -TURNS if abs(o) <= half + 0.01 else -TURNS - beside        # beside a hole he stands out further
                while s > out and sheet.at(x + dx * (s - step), y + dy * (s - step)) >= 0:
                    s -= step
            else:
                while s <= TURNS and sheet.at(x + dx * s, y + dy * s) < 0:
                    s += step
                if s > TURNS:
                    continue
            columns.append((o, s))
        near = [s for o, s in columns if abs(o) <= half + 0.01]
        return (cx, cy, min(near), columns) if near else None

    def _bruise(self, sheet, cx, cy, dx, dy, columns, first, half, pressure):
        dark = min(1.0, (pressure - BRUISE_FROM) / (BRUISE_FULL - BRUISE_FROM))
        if dark <= 0.0:
            return
        for o, s in columns:
            out = max(0.0, abs(o) - half)
            if not out and s - first > 2.0 * GIVES:
                continue
            edge = math.exp(-out / BRUISE_FADES)
            for d in range(BRUISE_CELLS):
                i = sheet.at(cx - dy * o + dx * (s + d), cy + dx * o + dy * (s + d))
                if i >= 0:
                    more = dark * edge * (1.0 - d / float(BRUISE_CELLS))
                    if more > 0.02:
                        sheet.bruise[i] = min(1.0, sheet.bruise[i] + more)
                        sheet.rising.add(i)
        sheet.version += 1

    def _split(self, sheet, cx, cy, dx, dy, columns, first, half, pressure, level):
        """Skin right over bone splits under a hard blow. Where that bone is broken already, the blow goes in."""
        if pressure < SPLITS:
            return
        floors, opened = self.floors(sheet, level), False
        for o, s in columns:
            if abs(o) > min(half, SPLIT_CELLS) + 0.01 or s - first > GIVES:
                continue
            under = [sheet.at(cx - dy * o + dx * (s + d), cy + dx * o + dy * (s + d)) for d in range(5)]
            bone = [i for i in under if i >= 0 and sheet.map.tissue[i] in BONY]
            if under[0] < 0 or not bone:
                continue
            opened = True
            if any(sheet.bone[i] > 0.0 for i in bone):
                sheet.take(under[0], sheet.flesh[under[0]] - OPEN_AT + 0.01, floors)
            else:
                for i in under:
                    if i >= 0:
                        sheet.take(i, (pressure - SPLITS) * PULPS, floors)
        if opened:
            self.changed(sheet)

    def bands(self, name):
        """[(t, [all its cells], [those with bone])] of a bone, a cell apart along it, from its a to its b."""
        fixed = self._sheet[name].map
        if name not in _ROWS.setdefault(fixed, {}):
            b = self.spec.bone(name)
            (ax, ay), (bx, by) = self.spec.points[b.a][:2], self.spec.points[b.b][:2]
            length = math.hypot(bx - ax, by - ay)
            ux, uy = (bx - ax) / length, (by - ay) / length
            mine, rows = fixed.bones.index(name) + 1, {}
            for i, o in enumerate(fixed.owner):
                if o == mine:
                    x, y = fixed.x0 + (i % fixed.w + 0.5) * CELL - ax, fixed.y0 + (i // fixed.w + 0.5) * CELL - ay
                    rows.setdefault(int((x * ux + y * uy) // CELL), []).append(i)
            _ROWS[fixed][name] = [((k + 0.5) * CELL / length, rows[k], [i for i in rows[k] if fixed.tissue[i] in BONY])
                                  for k in sorted(rows)]
        return _ROWS[fixed][name]

    def rows(self, name):
        """[(t, [bone cells])] of a limb bone, likewise."""
        return [(t, bony) for t, _cells, bony in self.bands(name) if bony]

    def muscle(self, name):
        """0..1: the share of its flesh left where this bone has least, for how strong it is."""
        sheet = self._sheet[name]
        was = self._muscle.get(name)
        if was is None or was[0] != sheet.wounded:
            least = 1.0 if not sheet.wounded else min(
                sum(sheet.flesh[i] for i in cells) / len(cells) for t, cells, _b in self.bands(name) if 0.05 < t < 0.95)
            was = self._muscle[name] = (sheet.wounded, least)
        return was[1]

    def spec_length(self, name):
        """px from the a to the b of the whole bone, at rest."""
        return flex.rest_length(self.spec, name)

    @staticmethod
    def wears(sheet, i, load):
        """Bone cell i takes `load` times what it could when it was whole: it breaks, or from half of that on it cracks."""
        if sheet.bone[i] <= 0.0:
            return
        ratio = load / sheet.bone[i]
        sheet.bone[i] = 0.0 if ratio >= 1.0 else sheet.bone[i] * min(1.0, 1.5 - ratio)

    def _carry(self, sheet, way, first, over, half, pressure):
        """The bone under a face gave: how the blow goes on through what is around it. over: cells of flesh on the bone."""
        cx, cy, dx, dy = way
        far = CARRIES * math.log(max(1.0, 2.0 * pressure / min(SHELL.values())))
        r = int(half + far) + 1
        for j in range(max(0, int(cy) - r), min(sheet.h, int(cy) + r + 1)):
            for i in range(max(0, int(cx) - r), min(sheet.w, int(cx) + r + 1)):
                n = j * sheet.w + i
                takes = SHELL.get(LETTERS.get(sheet.map.tissue[n])) if sheet.bone[n] > 0.0 else None
                if takes:
                    x, y = i + 0.5 - cx, j + 0.5 - cy
                    beside, deep = max(0.0, abs(y * dx - x * dy) - half), abs(x * dx + y * dy - first - over)
                    self.wears(sheet, n, pressure / takes * math.exp(-math.hypot(beside, max(0.0, deep - 3.0)) / CARRIES))

    @staticmethod
    def _sinks(columns, half, dent, over, carries):
        """{cells beside the face: px} that what is around a bone sinks in, where it gave by `dent` under `over` times its load."""
        out = {}
        for o, _s in columns:
            left = over * math.exp(-max(0.0, abs(o) - half) / carries) - 0.5        # as far as it cracks
            if left > 0.0:
                out[o] = dent * min(1.0, left / (over - 0.5))
        return out

    @staticmethod
    def _slumps(sheet, way, columns, half, floor, sinks):
        """`sinks`, and what comes in after a hole `floor` cells deep because it has nothing to stand on beside it (STANDS)."""
        cx, cy, dx, dy = way
        gave = {}                   # side -> how much of what is there gave, as far as we came
        for o, s in sorted(columns, key=lambda c: abs(c[0])):
            out = floor - s - STANDS * (abs(o) - half)
            if abs(o) <= half or out <= 0.0:
                continue
            side = o > 0
            bone = []
            for d in range(2 * DEEP):
                i = sheet.at(cx - dy * o + dx * (s + d), cy + dx * o + dy * (s + d))
                if i >= 0 and LETTERS.get(sheet.map.tissue[i]) in SHELL:
                    sheet.bone[i] *= max(0.0, 1.0 - out / OVERHANGS)
                    bone.append(sheet.bone[i])
                    if len(bone) > 3:
                        break
            gave[side] = 1.0 - sum(bone) / len(bone) if bone else gave.get(side, 1.0) * FOLLOWS
            sinks[o] = max(sinks.get(o, 0.0), out * CELL * gave[side])
        return sinks

    def _rod(self, sheet, bone, part, t, load, way, columns, first, half, level):
        """All of a blow on a limb bone at fraction t of this piece of it."""
        t = bone.span[0] + (bone.span[1] - bone.span[0]) * t
        rows = self.rows(bone.name)
        near = sorted(rows, key=lambda r: abs(r[0] - t))[:5]
        left = min(sum(sheet.bone[i] for i in row) / len(row) for _t, row in near)
        ratio = load / (ROD[part] * left) if left > 0.0 else 0.0
        over = load / ROD[part]
        tissue = LETTERS[sheet.map.tissue[near[0][1][0]]]
        broken = left <= 0.0 and over > 0.5     # it holds nothing any more: all of the blow bends it further and spreads along it
        if ratio >= 1.0 or broken:
            for i in near[0][1]:
                sheet.bone[i] = 0.0
            cell = CELL / self.spec_length(bone.name)
            for u, row in rows:
                for i in row:
                    self.wears(sheet, i, over * math.exp(-abs(u - near[0][0]) / cell / CARRIES_ROD))
            dent = 0.0
            if over > 1.0 or broken:
                dent = min(ROD_CAVE_MOST * bone.width, ROD_CAVE * (over if broken else over - 1.0))
                dent = self._cave(sheet, way, columns, first, half, dent, part, level,
                                  self._sinks(columns, half, dent, over, CARRIES_ROD), ROD_CAVE_MOST * bone.width)[0]
            return Pressed(not broken, tissue, 0, dent, ratio, over)
        if ratio > 0.5:
            for _t, row in near:
                for i in row:
                    sheet.bone[i] *= 1.5 - ratio
        return Pressed(False, tissue, 0, 0.0, ratio, over)

    def _shell(self, sheet, part, way, columns, first, half, pressure, before, level):
        """A blow on the head or the trunk: whatever bone lies under it cracks or caves in."""
        cx, cy, dx, dy = way
        under = {}                  # letter -> [cells of that bone right under the face]
        flesh = {}                  # letter -> cells of flesh over it, summed over the columns
        for o, s in columns:
            if abs(o) > half + 0.01 or s - first > 2.0 * GIVES:
                continue
            letter, found = None, []
            for d in range(DEEP + 4):
                i = sheet.at(cx - dy * o + dx * (s + d), cy + dx * o + dy * (s + d))
                here = LETTERS[sheet.map.tissue[i]] if i >= 0 else None
                if letter is None:
                    if here not in SHELL:
                        if d >= DEEP:
                            break
                        continue
                    letter = here
                    flesh[letter] = flesh.get(letter, 0) + d
                if here != letter or len(found) > 3:
                    break
                found.append(i)
            if letter is not None:
                under.setdefault(letter, []).append(found)
        if not under:
            return Pressed(False, None, 0, 0.0, 0.0)
        letter = max(under, key=lambda k: (len(under[k]), k))
        found = under[letter]
        cells = [i for column in found for i in column]
        left = sum(sheet.bone[i] for i in cells) / len(cells)
        if before and left == 0.0:  # the same blow broke it: it is the bone as it was then that it must beat
            left = 1.0
        over = flesh[letter] / float(len(found))
        cushion = CUSHION ** over
        pressure, before = pressure * cushion, before * cushion
        if pressure <= before:
            return Pressed(False, letter, 0, 0.0, 0.0)
        takes = SHELL[letter] * left
        if pressure < takes:
            ratio = pressure / takes
            if ratio > 0.5:
                for i in cells:
                    sheet.bone[i] *= 1.5 - ratio
            return Pressed(False, letter, 0, 0.0, ratio)
        for i in cells:
            sheet.bone[i] = 0.0
        stays = min(1.0, max(0.0, (SPRINGS[1] - over) / (SPRINGS[1] - SPRINGS[0])))
        dent = CAVE[letter] * (pressure - max(before, takes)) * stays
        ribs = max(1, int(len(found) * CELL / RIB_WIDTH + dent / RIB_DENT + 0.5)) if letter == "r" else 0
        self._carry(sheet, way, first, over, half, pressure)
        whole = pressure / SHELL[letter]
        sinks = self._sinks(columns, half, dent, whole, CARRIES) if whole > 0.5 else {}
        if dent > 0.0:
            sinks = self._slumps(sheet, way, columns, half, first + dent / CELL, sinks)
        dent, past = self._cave(sheet, way, columns, first, half, dent, part, level, sinks)
        return Pressed(True, letter, ribs, dent, pressure / takes if takes else 9.0, pressure / SHELL[letter], past if letter in SKULL else 0.0)

    def _cave(self, sheet, way, columns, first, half, dent, part, level, sinks, most=DENT_LIMIT["max"][1]):
        """Push him in by `dent` px under the face, and beside it by `sinks` (_sinks), `most` px in all and as far as the level lets it. Returns the
        px it really was, and the px further that it would have gone."""
        cx, cy, dx, dy = way
        stiff = min(most, DENT_LIMIT[level][0])
        most = stiff if part == "head" else min(most, DENT_LIMIT[level][1])
        head = sheet.map.bones.index("head") + 1 if "head" in sheet.map.bones else 0
        depth, past = {}, 0.0               # cells beside it -> (depth of his skin, cells it goes in there)
        for o, s in columns:
            push = max((first + dent / CELL - s) * min(1.0, max(0.0, half + 2.0 - abs(o)) / 2.0),
                       sinks.get(o, 0.0) / CELL if abs(o) > half else 0.0)
            if push > UNSEEN / CELL:
                depth[o] = (s, min(push, most / CELL))
                past = max(past, push * CELL - most)
        if not depth or most <= 0.0:
            return 0.0, 0.0
        cut = past
        reach = max(s + 3.0 * push + 3.0 for s, push in depth.values()) + 1.0
        out = min(s for s, _push in depth.values()) - 1.0
        corners = [(cx + dx * into - dy * o, cy + dy * into + dx * o)
                   for into in (out, reach) for o in (min(depth) - 1.0, max(depth) + 1.0)]
        left, right = min(x for x, _y in corners), max(x for x, _y in corners)
        top, bottom = min(y for _x, y in corners), max(y for _x, y in corners)
        new = []
        for j in range(max(0, int(top)), min(sheet.h, int(bottom) + 2)):
            for i in range(max(0, int(left)), min(sheet.w, int(right) + 2)):
                px, py = i + 0.5 - cx, j + 0.5 - cy
                beside, into = py * dx - px * dy, px * dx + py * dy
                if not out <= into <= reach:
                    continue
                low = math.floor(beside)
                k = beside - low
                (s0, p0), (s1, p1) = depth.get(low, (None, 0.0)), depth.get(low + 1, (None, 0.0))
                push = p0 * (1.0 - k) + p1 * k
                if push <= 0.0:
                    continue
                s = s1 if s0 is None else s0 if s1 is None else s0 * (1.0 - k) + s1 * k
                deep = into - s
                end = 3.0 * push + 3.0
                if not -1.0 <= deep < end:
                    continue
                move = push * (end - max(0.0, deep)) / (end - push) * CELL
                n = j * sheet.w + i
                back = sheet.spot(i + 0.5 - dx * move / CELL, j + 0.5 - dy * move / CELL)
                ox, oy = (sheet.dent_x[back], sheet.dent_y[back]) if back >= 0 else (0.0, 0.0)
                nx, ny = dx * move + ox, dy * move + oy
                far = math.hypot(nx, ny)
                least = stiff if sheet.owner[n] == head else most       # also of a blow that met him beside it
                if far > least:
                    past = max(past, cut + far - least)
                    nx, ny = nx * least / far, ny * least / far
                new.append((n, nx, ny))
        was = max([math.hypot(sheet.dent_x[n], sheet.dent_y[n]) for n, _x, _y in new] or [0.0])
        for n, nx, ny in new:
            sheet.dent_x[n], sheet.dent_y[n] = nx, ny
        sheet.version += 1
        sheet.shape += 1
        now = max([math.hypot(nx, ny) for _n, nx, ny in new] or [0.0])
        return min(dent, max(0.0, now - was)), past

    # --- with time ------------------------------------------------------------------------------------
    def update(self, dt):
        """Once per frame: bruises come up."""
        self._now += dt
        self._tick += dt
        if self._tick < BRUISE_TICK:
            return
        share, self._tick = self._tick / BRUISE_TIME, 0.0
        for sheet in self.sheets:
            if not sheet.rising:
                continue
            for i in list(sheet.rising):
                shown = sheet.shown[i] + sheet.bruise[i] * share
                if shown >= sheet.bruise[i]:
                    shown = sheet.bruise[i]
                    sheet.rising.discard(i)
                sheet.shown[i] = shown
            sheet.version += 1


Part = collections.namedtuple("Part", "size runs")
Part.__doc__ = """Cells that hang together. runs: [(row, first column, column after the last)]."""


def parts(sheet, piece):
    """[Part] of the cells of one piece: those that touch each other side by side, largest first."""
    w, live = sheet.w, sheet.live
    find = _RUNS.setdefault(piece, re.compile(b"[" + re.escape(bytes([piece + 1])) + b"]+", re.S)).finditer
    runs, root, above = [], [], []
    for row in range(sheet.h):
        here = []
        for m in find(live, row * w, row * w + w):
            a, b = m.start() - row * w, m.end() - row * w
            k = len(runs)
            runs.append((row, a, b))
            root.append(k)
            here.append(k)
            for j in above:
                if runs[j][1] < b and a < runs[j][2]:
                    while root[j] != j:
                        j = root[j]
                    top = k
                    while root[top] != top:
                        top = root[top]
                    root[max(j, top)] = min(j, top)
        above = here
    found = {}
    for k, run in enumerate(runs):
        j = k
        while root[j] != j:
            j = root[j]
        found.setdefault(j, []).append(run)
    return sorted((Part(sum(b - a for _r, a, b in v), v) for v in found.values()), key=lambda p: -p.size)


def depths(fixed):
    """Per cell of a SheetMap: cells to the nearest nothing, 0 where he is not."""
    w, depth = fixed.w, [0] * len(fixed.owner)
    inside, d = {i for i, o in enumerate(fixed.owner) if o}, 0
    while inside:
        d += 1
        rim = [i for i in inside if i % w in (0, w - 1) or not {i - 1, i + 1, i - w, i + w} <= inside]
        for i in rim:
            depth[i] = d
        inside.difference_update(rim)
    return depth


def _floors(fixed, level, bands):
    """bands: his cells across each spot along his bones (Flesh.bands)."""
    n = len(fixed.owner)
    if level == "minimal":
        return [1.0] * n
    if level == "max":
        if "head" not in fixed.bones:
            return [0.0] * n
        keeps = {(CODES["v"], fixed.bones.index("torso_upper") + 1), (CODES["p"], fixed.bones.index("torso_lower") + 1)}
        neck = max(i for i, o in enumerate(fixed.owner) if o == fixed.bones.index("head") + 1)      # above its end it may part
        return [SPINE_KEPT if (t, o) in keeps and i > neck else 0.0 for i, (t, o) in enumerate(zip(fixed.tissue, fixed.owner))]
    depth = depths(fixed)
    out = [0.0] * n
    inner = {CODES["k"]: SKULL_KEPT, CODES["n"]: CORE_KEPT, CODES["v"]: SPINE_KEPT, CODES["p"]: SPINE_KEPT}
    for cells in bands:
        middle = max(depth[i] for i in cells)
        for i in cells:
            out[i] = CORE_KEPT if depth[i] >= middle * OUTER else inner.get(fixed.tissue[i], 0.0)
    return _one(out, fixed.w)


def _one(floors, w):
    """The largest group of cells that are never lost, alone: a crumb of them beside it would hold on to nothing for ever."""
    left, best = {i for i, f in enumerate(floors) if f}, []
    while left:
        group = [left.pop()]
        for i in group:                 # grows while it is walked
            for k in (i - w, i + w, i - 1 if i % w else -1, i + 1 if i % w < w - 1 else -1):
                if k in left:
                    left.remove(k)
                    group.append(k)
        best = max(best, group, key=len)
    best = set(best)
    return [f if i in best else 0.0 for i, f in enumerate(floors)]


_Look = collections.namedtuple("_Look", "near shows bruise inside")
_Look.__doc__ = """What the drawing of a SheetMap needs that never changes. near(values): the values with every place that is no cell
given that of the nearest cell; shows(i): the places that show cell i; bruise: per cell the byte a full bruise there is drawn with; inside: RGBA of what shows
where he is open."""


def _look(fixed):
    if fixed not in _LOOKS:
        n, w = len(fixed.owner), fixed.w
        near, todo = [i if o else -1 for i, o in enumerate(fixed.owner)], [i for i, o in enumerate(fixed.owner) if o]
        depth = [0] * n                     # cells under the skin
        for i in todo:                      # grows while it is walked: outward from him, ring by ring
            for k in (i - w, i + w, i - 1 if i % w else -1, i + 1 if i % w < w - 1 else -1):
                if 0 <= k < n and near[k] < 0:
                    near[k] = near[i]
                    todo.append(k)
        rim = [i for i, o in enumerate(fixed.owner) if o and any(
            not (0 <= k < n) or not fixed.owner[k] for k in (i - 1, i + 1, i - w, i + w))]
        for i in rim:
            depth[i] = 1
        for i in rim:
            for k in (i - 1, i + 1, i - w, i + w):
                if 0 <= k < n and fixed.owner[k] and not depth[k]:
                    depth[k] = depth[i] + 1
                    rim.append(k)
        rng, inside = random.Random(fixed.name), bytearray(b"\xff") * (4 * n)
        for i in range(n):
            letter = LETTERS.get(fixed.tissue[near[i]], "f")
            colour = INSIDE_LOOK.get(letter) or (FAT if depth[near[i]] <= 2 else RAW if depth[near[i]] <= 5 else DEEP_RED)
            k = rng.uniform(0.84, 1.08)
            inside[4 * i:4 * i + 3] = bytes([min(255, int(v * k)) for v in colour])
        shows = [[] for _ in range(n)]
        for k, i in enumerate(near):
            shows[i].append(k)
        _LOOKS[fixed] = _Look(operator.itemgetter(*near), shows.__getitem__, [
            255.0 * (BRUISE_CLOTH if c else BRUISE_HAIR if t == HAIR else 1.0) for c, t in zip(fixed.cloth, fixed.tissue)], bytes(inside))
    return _LOOKS[fixed]


_LOOKS = {}
_FLOORS = {}                # (SheetMap, level) -> floors
_CELLS = {}                 # (SheetMap, bone name) -> its cells
_RUNS = {}                  # piece -> what finds its cells in a row
_ROWS = {}                  # SheetMap -> {bone name: rows}: the same for every body of a view
