"""His blood: what he has left, how hard it is pumped (papa.heart beats), where it leaves him and where it goes.

Pure simulation (no Ren'Py). Circulation is one body's: papa.injury runs it once a frame. Every cell of papa.flesh that
was opened bleeds, as hard as the pressure; the pressure falls with what he lost, so it slows by itself and runs out.
Stains is the room's: one picture of small cells, that never fills up and costs the same however much is in it.

How much he loses follows from the wounds alone, never from luck, and is the same at both gory levels; luck only says where a
drop starts and how it flies.
"""
import itertools
import math
import operator

from papa import flex
from papa.flesh import BONY, CELL

# --- what he has ------------------------------------------------------------------------------------------
# Rates here and in papa.organs are shares of the blood of a whole body on a scale where CAN_LOSE kills him; in life half does.
CAN_LOSE, REAL = 0.8, 0.5
# of his real blood lost -> pressure (ATLS classes of blood loss; the design's section 5)
PRESSURE = ((0.0, 1.0), (0.15, 1.0), (0.30, 0.9), (0.40, 0.6), (0.50, 0.35))
STOPS = 0.7                 # s in which 2/3 of the pressure is gone once his heart stands still

# --- wounds -----------------------------------------------------------------------------------------------
OOZE = 0.0017               # blood per s of a wound of one open cell; of n cells: x the root of n, as flesh bleeds at its edges
BONE_OOZES = 0.4            # of that, a cell of bone
CLOTS = (10.0, 40.0)        # s in which a scratch, and a wound of CLOT_CELLS and more, loses 2/3 of its flow
CLOT_CELLS = 20.0
ONE_WOUND = 2.0             # s: what opens within this time on the same bone is one wound
DRY = 0.0003                # blood per s: less than this has stopped
# Cut off there, what its artery loses per s. A small one pulls back and shuts; a great one only stops when he is empty.
ARTERY = {"hand": 0.008, "forearm": 0.011, "foot": 0.008, "shin": 0.012, "upper_arm": 0.011, "thigh": 0.013,
          "head": 0.05, "torso_lower": 0.05}
SHUTS = 29.0                # s in which a small one loses 2/3 of its flow (half in 20 s)
SMALL = ("hand", "forearm", "foot", "shin")
STUMP_PX = 10.0             # px from the cut in which it pours out
DRAINS = 0.12               # of the full pressure: what is left in the dead runs out by its weight ...
DRAINED = 20.0              # ... less by 2/3 every so many s
OUTSIDE = 0.6               # of what his organs lose, what leaves through a hole in his trunk
PIECE = 4.0                 # s in which 2/3 of what was in a part that came off is out

# --- what is seen of it -----------------------------------------------------------------------------------
DROPS = {"standard": 500.0, "max": 1500.0}      # drops for CAN_LOSE / 0.8 of blood
MOST_DROPS = 14             # in one frame
SPURTS = (150.0, 450.0)     # px/s an artery throws it, empty and full
WELLS = 45.0                # px/s other wounds do
TRICKLE = 0.4               # of the drops of a wound that is no artery, those that stay on him and run down
THROWN = 0.8                # drops thrown per cell that a hit opened (at Standard a third of them), at most ...
THROWN_MOST, THROWN_FASTEST = 45, 650.0     # ... so many, and px/s
TRICKLES = 40               # at once
RUN = 1.0 / 15.0            # s a trickle takes for one cell
THINS = 0.985               # of a trickle that is left after a cell
WET_LEAST = 0.2             # a trickle ends when it wets less than this


def _speed(bone):
    (ax, ay), (bx, by) = bone.a.velocity(), bone.b.velocity()
    return (ax + bx) / 2.0, (ay + by) / 2.0


def along(table, x):
    """What a table of (x, value ...) rows gives at x, between its rows; beyond them, its first or last."""
    for (x0, *low), (x1, *high) in zip(table, table[1:]):
        if x <= x1:
            k = max(0.0, (x - x0) / (x1 - x0))
            return [a + (b - a) * k for a, b in zip(low, high)]
    return list(table[-1][1:])


class Leak(object):
    """A wound that bleeds: cells of one sheet, all on the bone it was opened on. flow: blood per s at full pressure, less by
    2/3 every clot s (None: never); artery: it spurts."""
    __slots__ = ("sheet", "cells", "bone", "flow", "clot", "born", "owed", "artery")

    def __init__(self, sheet, cells, bone, flow, clot, born, artery=False):
        self.sheet, self.cells, self.bone, self.flow, self.clot = sheet, cells, bone, flow, clot
        self.born, self.artery = born, artery
        self.owed = 0.0             # part of a drop


class Circulation(object):
    def __init__(self, body, rng, heart):
        """rng: for the eye only (Effects.frng); heart: papa.heart.Heart, whose beat the arteries spurt with."""
        self.body, self.rng, self.heart = body, rng, heart
        self.blood = 1.0            # 1 .. 0, where he dies
        self.pressure = 1.0
        self.leaks = []
        self.inside = 0.0           # blood per s his organs lose now
        self.now = 0.0
        self._stopped = None        # clock at which his heart stopped
        self._seen = {s: (s.wounded, bytearray(s.w * s.h)) for s in body.flesh.sheets}      # what bled already
        self._trickles = []         # [sheet, x, y (in cells), how wet]
        self._tick = 0.0

    # --- losing it ----------------------------------------------------------------------------------------
    def drain(self, share):
        self.blood = max(0.0, self.blood - share / CAN_LOSE)

    def _flow(self, cells, sheet):
        """Blood per s of a wound of these cells: what is burnt shut bleeds less."""
        tissue = sheet.map.tissue
        n = sum((BONE_OOZES if tissue[i] in BONY else 1.0) * (1.0 - sheet.char[i]) for i in cells)
        return OOZE * math.sqrt(max(0.0, n))

    def opened(self):
        """Once a frame: every cell that is open and was not bleeds from now on. Returns the new or grown leaks as
        [(Leak, [its new cells])]."""
        out = []
        for sheet in self.body.flesh.sheets:
            wounded, seen = self._seen[sheet]
            if wounded == sheet.wounded:
                continue
            new = list(itertools.compress(range(len(seen)), map(operator.gt, sheet.open, seen)))
            seen[:] = sheet.open
            self._seen[sheet] = sheet.wounded, seen
            for leak in self.leaks:
                if leak.sheet is sheet:
                    leak.cells = [i for i in leak.cells if sheet.live[i]]
            by_bone = {}
            for i in new:
                if sheet.live[i]:
                    by_bone.setdefault((sheet.owner[i], sheet.live[i]), []).append(i)
            for (owner, _piece), cells in sorted(by_bone.items()):
                out.append((self._leak(sheet, sheet.map.bones[owner - 1], cells), cells))
        self.leaks = [k for k in self.leaks if k.cells]
        return out

    def known(self, sheet, cells):
        """These cells are open and do not bleed: they grew like that, or were eaten shut."""
        seen, cells = self._seen[sheet][1], set(cells)
        for i in cells:
            seen[i] = 1
        for leak in self.leaks:
            if leak.sheet is sheet and not cells.isdisjoint(leak.cells):
                leak.cells = [i for i in leak.cells if i not in cells]

    def mend(self, share):
        """His wounds shut, so much of the way, and what he lost comes back (papa.mending)."""
        for leak in self.leaks:
            if self._his(leak):
                leak.flow *= 1.0 - share
        self.blood += (1.0 - self.blood) * share
        self._stopped = None
        if share >= 1.0:
            self.leaks = [k for k in self.leaks if not self._his(k)]
            self._trickles = []

    def _leak(self, sheet, name, cells):
        old = next((k for k in self.leaks if k.sheet is sheet and k.bone == name and not k.artery
                    and k.cells and sheet.live[k.cells[0]] == sheet.live[cells[0]] and self.now - k.born < ONE_WOUND), None)
        if old is None:
            old = Leak(sheet, [], name, 0.0, CLOTS[0], self.now)
            self.leaks.append(old)
        old.cells = old.cells + cells
        old.flow = max(old.flow, self._flow(old.cells, sheet))
        old.clot = CLOTS[0] + (CLOTS[1] - CLOTS[0]) * min(1.0, len(old.cells) / CLOT_CELLS)
        for i in cells:
            self._wet(sheet, i, 1.0)
        return old

    def _near(self, bone, x, y, r, most):
        """The cells of flesh of this bone's piece within r px of the spot (x, y) of the room, or else the nearest."""
        sheet = self.body.flesh.sheet(bone.name)
        cx, cy = self.body.flesh.locate(bone, x, y)
        w, tissue = sheet.w, sheet.map.tissue
        near = sorted((math.hypot(i % w + 0.5 - cx, i // w + 0.5 - cy), i) for i, n in enumerate(sheet.live)
                      if n == bone.piece + 1 and tissue[i] not in BONY)
        return sheet, [i for far, i in near if far <= max(r / CELL, near[0][0] + 1.5)][:most]

    def severed(self, stump, x, y, part):
        """`part` (a key of ARTERY) was cut through at (x, y) of the room; the bone `stump` is what is left there."""
        sheet, cells = self._near(stump, x, y, STUMP_PX, 24)
        if cells:
            self.leaks.append(Leak(sheet, cells, stump.name, ARTERY[part], SHUTS if part in SMALL else None, self.now, True))

    def weep(self, bone, x, y, flow, clot):
        """He bleeds at (x, y) of the room though no cell is open: a broken nose."""
        sheet, cells = self._near(bone, x, y, 3.0, 3)
        if cells:
            self.leaks.append(Leak(sheet, cells, bone.name, flow, clot, self.now))

    def splash(self, leak, cells, kick, level):
        """[(x, y, vx, vy)]: what flies off him as these cells are opened. kick(x, y): px/s, the way things fly from there."""
        rng, flesh = self.rng, self.body.flesh
        n = min(THROWN_MOST, int(len(cells) * THROWN * DROPS.get(level, 0.0) / DROPS["max"] + 0.5))
        ends, out = flex.joints_of(flesh.spec, self.body) if n else None, []
        for _ in range(n):
            i = cells[int(rng.random() * len(cells))]
            bone = flesh.bone_at(leak.sheet, i)
            if bone is not None:
                x, y = flesh.room(bone, i % leak.sheet.w + 0.5, i // leak.sheet.w + 0.5, ends[bone])
                kx, ky = kick(x, y)
                go = min(1.0, THROWN_FASTEST / (math.hypot(kx, ky) or 1.0)) * rng.uniform(0.05, 1.0)
                out.append((x, y, kx * go + rng.uniform(-90.0, 90.0), ky * go + rng.uniform(-130.0, 60.0)))
        return out

    # --- per frame ----------------------------------------------------------------------------------------
    def update(self, dt, inside, beats):
        """inside: blood per s that his organs lose at full pressure; beats: his heart does."""
        self.now += dt
        if beats:
            self.pressure = along(PRESSURE, (1.0 - self.blood) * REAL)[0]
            self.inside = inside * self.pressure
        else:
            if self._stopped is None:
                self._stopped = self.now
            self.pressure *= math.exp(-dt / STOPS)
            self.inside = inside * self.pressure
        self.drain(self.inside * dt)
        for leak in self.leaks:
            if self._his(leak):
                self.drain(leak.flow * self._push(leak) * dt)
            else:
                leak.flow *= math.exp(-dt / PIECE)
            if leak.clot is not None:
                leak.flow *= math.exp(-dt / leak.clot)
        self.leaks = [k for k in self.leaks if k.flow >= DRY]

    def _his(self, leak):
        """Whether the wound is on him, and not on a part that came off."""
        bone = self.body.flesh.bone_at(leak.sheet, leak.cells[0]) if leak.cells else None
        return bone is not None and self.body.connected(bone)

    def _push(self, leak):
        """The pressure at a wound of his. In the dead it is what their blood weighs: only what lies low drains."""
        if self._stopped is None:
            return self.pressure
        bone = self.body.flesh.bone_at(leak.sheet, leak.cells[0])
        ys = [p.y for p in self.body.P.values()]
        low = ((bone.a.y + bone.b.y) / 2.0 - min(ys)) / ((max(ys) - min(ys)) or 1.0)
        return max(self.pressure, DRAINS * low * math.exp((self._stopped - self.now) / DRAINED))

    # --- what is seen -------------------------------------------------------------------------------------
    def shed(self, dt, level):
        """[(x, y, vx, vy)]: the drops that leave him in this frame."""
        per = DROPS.get(level)
        if per is None:
            return []
        out, ends = [], None
        holes = [k for k in self.leaks if k.bone in ("torso_upper", "torso_lower") and not k.artery and self._his(k)]
        widest = max(holes, key=lambda k: len(k.cells)) if holes and self.inside else None
        rate = self.heart.rate
        pulse = max(0.0, math.sin(math.tau * self.heart.beat)) ** 2 * 4.0   # 1 over the whole beat
        for leak in self.leaks:
            if self._his(leak):
                flow = leak.flow * self._push(leak) + (self.inside * OUTSIDE if leak is widest else 0.0)
            else:
                flow = leak.flow
            leak.owed += flow * per * dt * (pulse if leak.artery and rate else 1.0)
            n = min(int(leak.owed), MOST_DROPS - len(out))
            if n <= 0:
                leak.owed = min(leak.owed, 2.0)
                continue
            leak.owed -= n
            if ends is None:
                ends = flex.joints_of(self.body.flesh.spec, self.body)
            out += self._drops(leak, n, ends)
        return out + self._run(dt, ends)

    def _drops(self, leak, n, ends):
        flesh, rng, w = self.body.flesh, self.rng, leak.sheet.w
        out = []
        for _ in range(n):
            i = leak.cells[int(rng.random() * len(leak.cells))]
            bone = flesh.bone_at(leak.sheet, i)
            if bone is None:
                continue
            if not leak.artery and rng.random() < TRICKLE and len(self._trickles) < TRICKLES:
                self._trickles.append([leak.sheet, i % w + 0.5, i // w + 0.5, 1.0])
                continue
            x, y = flesh.room(bone, i % w + 0.5, i // w + 0.5, ends[bone])
            vx, vy = _speed(bone)
            if leak.artery:
                ux, uy = self._out_of(leak, i, bone, ends)
                force = (SPURTS[0] + (SPURTS[1] - SPURTS[0]) * self.pressure) * rng.uniform(0.6, 1.0) if self.heart.rate else WELLS
                turn = rng.uniform(-0.25, 0.25)
                ux, uy = ux * math.cos(turn) - uy * math.sin(turn), ux * math.sin(turn) + uy * math.cos(turn)
                out.append((x, y, vx + ux * force, vy + uy * force - 0.2 * force))
            else:
                out.append((x, y, vx + rng.uniform(-WELLS, WELLS), vy + rng.uniform(-0.5, 1.0) * WELLS))
        return out

    def _out_of(self, leak, i, bone, ends):
        """The direction of the room away from his flesh at cell i."""
        w, live = leak.sheet.w, leak.sheet.live
        cx, cy, gx, gy = i % w, i // w, 0.0, 0.0
        for dy in range(-4, 5, 2):
            for dx in range(-4, 5, 2):
                x, y = cx + dx, cy + dy
                if 0 <= x < w and 0 <= y < leak.sheet.h and live[y * w + x] == live[i]:
                    gx, gy = gx - dx, gy - dy
        n = math.hypot(gx, gy)
        if n < 0.5:
            return 0.0, -1.0
        flesh = self.body.flesh
        x0, y0 = flesh.room(bone, cx + 0.5, cy + 0.5, ends[bone])
        x1, y1 = flesh.room(bone, cx + 0.5 + 4.0 * gx / n, cy + 0.5 + 4.0 * gy / n, ends[bone])
        n = math.hypot(x1 - x0, y1 - y0) or 1.0
        return (x1 - x0) / n, (y1 - y0) / n

    # --- wet skin -----------------------------------------------------------------------------------------
    @staticmethod
    def _wet(sheet, i, much):
        """Cell i is wet, and what is beside it a little."""
        sheet.soak(i, much)
        w = sheet.w
        for k in (i - 1, i + 1, i - w, i + w):
            if 0 <= k < len(sheet.live) and sheet.live[k]:
                sheet.soak(k, much * 0.55)

    def _run(self, dt, ends):
        """The trickles go down him, a cell at a time; [(x, y, vx, vy)] of those that fall off."""
        self._tick += dt
        if self._tick < RUN or not self._trickles:
            self._tick = min(self._tick, RUN)
            return []
        self._tick -= RUN
        flesh, rng = self.body.flesh, self.rng
        if ends is None:
            ends = flex.joints_of(flesh.spec, self.body)
        down, out, still = {}, [], []
        for run in self._trickles:
            sheet, x, y, much = run
            i = sheet.spot(x, y)
            bone = flesh.bone_at(sheet, i) if i >= 0 else None
            if bone is None:
                continue
            if bone not in down:
                down[bone] = flesh.way(bone, (bone.a.x + bone.b.x) / 2.0, (bone.a.y + bone.b.y) / 2.0, 0.0, 1.0, ends[bone])[2:]
            dx, dy = down[bone]
            side = rng.uniform(-0.6, 0.6)
            for turn in (side, 1.0, -1.0):          # straight on if it can, else along his edge
                nx, ny = x + dx - dy * turn, y + dy + dx * turn
                k = sheet.spot(nx, ny)
                if k >= 0 and sheet.live[k] == sheet.live[i]:
                    break
            else:
                fx, fy = flesh.room(bone, x, y, ends[bone])
                vx, vy = _speed(bone)
                out.append((fx, fy, vx, vy + 10.0))
                continue
            much *= THINS
            self._wet(sheet, k, much)
            if much >= WET_LEAST:
                still.append([sheet, nx, ny, much])
        self._trickles = still
        return out


# --- the room ---------------------------------------------------------------------------------------------
GRAIN = 3.0                 # px of a cell of the stains
REDS = ((126, 12, 18), (150, 16, 24), (174, 24, 32), (104, 8, 14))
SLOPE = 0.55                # how much more a column of a pool may hold than the one beside it, before it runs over
DEEP = 8                    # rows of cells a pool shows at most, toward us and away
WIDENS = 1.7                # rows for the root of what a column holds
LONE = 0.6                  # a column with less than this shows only the drops themselves
POOL_AT = 12.0              # px under the floor line, where the middle of a pool is
LEVELS = 1.0 / 30.0         # s between two steps of a pool that spreads
# Blood on a wall. An amount of 1 is a drop of 3 px. A spot holds so much; the rest runs down, leaves a share of itself on
# every cell it passes, less where it is wet, and stops when it is used up. So a little stops soon and much gets to the floor.
HOLDS = 1.3
LEAVES, LEAVES_OF = 0.035, 0.017    # what a cell takes of a run, and of each 1 in it
WET_TAKES = 0.4             # of that, where it is wet already
RUN_SPEED, RUN_FASTER = 14.0, 16.0  # px/s, and more for the root of what is in it
RUN_LEAST = 0.08            # less than this stays where it is
WANDERS = 0.16              # odds per cell that it goes down beside, to where it is wet if it is
RUNS_MOST = 160             # at once: beyond that a drop stays where it lands
FAINT = ((2.5, 235), (1.2, 190), (0.5, 140), (0.0, 90))     # a run with more than this in it leaves so opaque a trail
FRONT = (96, 6, 12)         # the drop that runs is darker than its trail
NOISES = 997
TILE = 64                   # cells: the picture of the stains is made of squares of so many a side


class Run(object):
    """Blood that goes down a wall: `much` of it, now at cell (x, y)."""
    __slots__ = ("x", "y", "much", "colour", "owed", "under")

    def __init__(self, x, y, much, colour):
        self.x, self.y, self.much, self.colour = x, y, much, colour
        self.owed = 0.0             # cells it still has to go
        self.under = None           # what was where its front is: its 4 bytes

    def front(self, stains):
        self.under = stains.cell(self.x, self.y)
        stains.put(self.x, self.y, bytes(FRONT) + b"\xff")

    def trail(self, stains, opaque):
        """Its front goes on: what it leaves there."""
        if self.under is None:
            return
        stains.put(self.x, self.y, self.under)
        self.under = None
        stains._dot(self.x, self.y, self.colour, opaque)
        if self.much > 3.0:                                 # a broad one
            stains._dot(self.x + 1, self.y, self.colour, opaque)


class Stains(object):
    """The blood on the floor and the walls of a room, as a picture of GRAIN px cells, w x h, in a few steps of opacity.
    It is made of tiles, only where there is blood: tiles[column, row] is the rgba of TILE x TILE cells, and versions[column,
    row] rises with every change of it."""

    def __init__(self, width, floor_y, rng):
        self.w, self.h = int(math.ceil(width / GRAIN)), int(math.ceil((floor_y + 27.0) / GRAIN))
        self.floor = int((floor_y + POOL_AT) / GRAIN)
        self.floor_y, self.rng = floor_y, rng
        self._noise = [rng.random() for _ in range(NOISES)]
        self.version = 0            # rises with every change of the picture
        self.clear()

    def clear(self):
        self.tiles, self.versions = {}, {}
        self.pool = [0.0] * self.w              # drops that each column of the floor holds
        self._shown = [0] * self.w              # rows it shows
        self._full = set()                      # columns that may run over
        self._held = {}                         # cell of a wall -> what it holds
        self._runs = []                         # Run: what goes down a wall
        self._tick = 0.0
        self.drops = 0                          # taken so far
        self.version += 1

    @property
    def moving(self):
        return bool(self._full or self._runs)

    def cell(self, x, y):
        """The 4 bytes of cell (x, y)."""
        tile = self.tiles.get((x // TILE, y // TILE))
        at = 4 * (y % TILE * TILE + x % TILE)
        return bytes(tile[at:at + 4]) if tile is not None else bytes(4)

    def put(self, x, y, rgba):
        key = x // TILE, y // TILE
        tile = self.tiles.get(key)
        if tile is None:
            tile = self.tiles[key] = bytearray(4 * TILE * TILE)
        at = 4 * (y % TILE * TILE + x % TILE)
        tile[at:at + 4] = rgba
        self.versions[key] = self.versions.get(key, 0) + 1

    def _dot(self, x, y, colour, opaque=255):
        """Cell (x, y) is stained: never fainter than it was."""
        if 0 <= x < self.w and 0 <= y < self.h:
            if opaque >= self.cell(x, y)[3]:
                self.put(x, y, bytes(colour) + bytes((opaque,)))

    def land(self, x, size):
        """A drop of `size` px reached the floor at x."""
        c = min(self.w - 1, max(0, int(x / GRAIN)))
        self.pool[c] += size * size / 9.0
        self.drops += 1
        self._full.add(c)
        far = self.floor + int(self.rng.uniform(-0.5, 0.5) * DEEP)      # nearer to us or further away
        for k in range(c, c + (2 if size > 2 else 1)):
            self._dot(k, far, REDS[int(self.rng.random() * 3.999)])
        self.version += 1

    def _paint(self, c):
        """Column c of the floor, as deep as it holds."""
        rows = min(DEEP, int(WIDENS * math.sqrt(max(0.0, self.pool[c] - LONE)) + self._noise[c * 7 % NOISES] * 0.9))
        if rows <= self._shown[c]:
            return
        self._shown[c] = rows
        for k in range(-(rows // 2), (rows + 1) // 2):
            grain = self._noise[(c * 13 + k * 31) % NOISES]
            self._dot(c, self.floor + k, REDS[3 if grain < 0.2 else 0 if grain < 0.75 else 1])
        self.version += 1

    def splat(self, x, y, size):
        """A drop of `size` px hit a wall at (x, y)."""
        r = self.rng
        colour = REDS[int(r.random() * 3.999)]
        cx, cy = int(x / GRAIN), int(y / GRAIN)
        self._dot(cx, cy, colour)
        for dx, dy in ((1, 0), (0, 1), (-1, 0), (0, -1)):
            if r.random() < (size - 1.5) / 4.0:
                self._dot(cx + dx, cy + dy, colour)
        self._feed(cx, cy, size * size / 9.0, colour)
        self.drops += 1
        self.version += 1

    def _feed(self, x, y, much, colour):
        """So much more blood at cell (x, y) of a wall: what is too much for it there runs."""
        x, y = min(self.w - 1, max(0, x)), max(0, y)        # it may have flown into a corner
        for run in self._runs:
            if abs(run.x - x) <= 1 and abs(run.y - y) <= 2:
                run.much += much
                return
        held = self._held.get((x, y), 0.0) + much
        if held > HOLDS and len(self._runs) < RUNS_MOST and y * GRAIN < self.floor_y:
            self._held[x, y] = HOLDS
            self._runs.append(Run(x, y, held - HOLDS, colour))
        else:
            self._held[x, y] = min(held, HOLDS)

    def _run(self, run):
        """A run goes one cell down. Returns whether it goes on."""
        r = self.rng
        left = next(opaque for most, opaque in FAINT if run.much > most)
        run.trail(self, left)
        x, y = run.x, run.y + 1
        if r.random() < WANDERS:
            wet = [k for k in (x - 1, x + 1) if 0 <= k < self.w and 0 <= y < self.h and self.cell(k, y)[3]]
            x = wet[0] if len(wet) == 1 else min(self.w - 1, max(0, x + (1 if r.random() < 0.5 else -1)))
        if y * GRAIN >= self.floor_y:
            self.pool[x] += run.much
            self._full.add(x)
            return False
        wet = self.cell(x, y)[3]
        run.much -= (LEAVES + LEAVES_OF * run.much) * (WET_TAKES if wet else 1.0)
        run.x, run.y = x, y
        if run.much < RUN_LEAST:
            self._dot(x, y, run.colour, FAINT[-1][1])
            return False
        run.front(self)
        return True

    def update(self, dt):
        if self._runs:
            still, at = [], {}
            for run in self._runs:
                run.owed += (RUN_SPEED + RUN_FASTER * math.sqrt(run.much)) * dt / GRAIN
                goes = True
                while goes and run.owed >= 1.0:
                    run.owed -= 1.0
                    goes = self._run(run)
                    self.version += 1
                if not goes:
                    continue
                met = next((at[k] for k in ((x, y) for x in (run.x, run.x - 1, run.x + 1) for y in (run.y, run.y - 1, run.y + 1))
                            if k in at), None)
                if met is not None:             # they join, and are faster together
                    met.much += run.much
                    run.trail(self, FAINT[-1][1])
                    continue
                at[run.x, run.y] = run
                still.append(run)
            self._runs = still
        self._tick += dt
        if self._full and self._tick >= LEVELS:
            self._tick = 0.0
            self._level()

    def _level(self):
        pool, again = self.pool, set()
        for c in sorted(self._full):
            for k in ((c - 1, c + 1) if c % 2 else (c + 1, c - 1)):
                if 0 <= k < self.w:
                    over = pool[c] - pool[k] - SLOPE
                    if over > 0.02:
                        pool[c] -= over * 0.45
                        pool[k] += over * 0.45
                        again.update((c, k))
            self._paint(c)
        for c in again:
            self._paint(c)
        self._full = again
