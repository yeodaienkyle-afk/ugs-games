"""What he lost grows back: his flesh cell by cell from the edge of what is left, and the bones in it as they are covered.

Pure simulation (no Ren'Py). Each actor has one Regrowth, which papa.serums runs while regen is in him. In every sheet of
papa.flesh a layer of cells is added again and again to what is his. A bone that was cut gets longer behind the last whole
row of its cells; one that is missing starts as a bud at the end of the bone it hangs from, once that one is whole. When a
bone has all its length again it gets back what the rig gives it (points, sticks, joints), so he is built as before.

A part that came off goes on lying about meanwhile. It has the same cells in the same sheet, so what he grows is taken
from it: it withers from its cut end, at the pace he grows.
"""
import math

from papa import cutting, flex
from papa.body import TORSO_BONES, Bone
from papa.flesh import CELL
from papa.physics import rel_angle
from papa.wounds import NOISE

BUD = 8.0                   # px a new bone starts with (no less than papa.sever.LEAST)
SPEED = (3.5, 22.0)         # what is missing, px of it: s = SPEED[0] + px / SPEED[1]. A hand takes 5 s, half a body 14
SLOWEST = 6.0               # px/s, however little is missing
RAGGED, SKIPS = 3.0, 0.25   # cells the edge that grows is uneven by; share of the cells that miss their turn in a layer
WHOLE_ROW = 0.6             # share of a row of cells that is there again before the bone reaches it
BONE_FASTER = 1.6           # x the pace of his flesh: at most, as the bone follows it
FILLS_OUT = 40.0            # px/s a new part's thickness and the size of its joints grow
GAINS = 1.5                 # s in which 2/3 of the weight it lacks is back
LIGHT = 0.12                # least share of its weight that the end of a bud has


class Regrowth(object):
    def __init__(self, arena, actor):
        self.arena, self.actor = arena, actor
        self._reset()

    def stop(self):
        for sheet in self.actor.body.flesh.sheets:
            sheet.show_grown()
        self._reset()

    def _reset(self):
        self.front = {}             # bone name -> px from its joint that its flesh may have reached
        self.pace = 0.0             # px/s, set by the most that was missing
        self._most = 0.0            # px that were missing when it began
        self._owed = 0.0            # px grown and not laid down yet
        self._layer = 0             # layers so far, for the roughness of each
        self._waiting = []          # numbers of the sheets that have not had this layer yet

    # --- how much there is to do ----------------------------------------------------------------
    def missing(self):
        """px of him that are missing, along the longest way from what is left."""
        body, spec = self.actor.body, self.arena.rig_spec
        most, below = 0.0, {}
        for bs in spec.bones:                       # parents before children
            whole = body.flesh.spec_length(bs.name)
            tip = self._tip(bs.name)
            here = whole if tip is None else whole * (1.0 - tip.span[1])
            below[bs.name] = here + (below.get(bs.parent, 0.0) if tip is None else 0.0)
            most = max(most, below[bs.name])
        return most

    def _tip(self, name):
        """The end of his bone of this name (the far half, if it is broken), or None if he has none."""
        body = self.actor.body
        bone = body.bone(name)
        if not body.connected(bone):
            return None
        return cutting.far_half(body, bone) or bone

    def update(self, dt):
        """Once per frame."""
        if dt <= 0.0:
            return
        body = self.actor.body
        self._fill_out(dt)
        holes = sum(s.missing for s in body.flesh.sheets)
        if not holes and self._whole():
            self.stop()
            return
        most = max(self.missing(), CELL * math.sqrt(holes))
        if most > self._most:
            self._most = most
            self.pace = max(SLOWEST, most / (SPEED[0] + most / SPEED[1]))
        self._bud()
        self._owed += self.pace * dt
        sheets = body.flesh.sheets
        for _ in range(math.ceil(len(sheets) * self.pace * dt / CELL)):     # a layer is spread over the frames until the next
            if not self._waiting and self._owed >= CELL:
                self._owed -= CELL
                self._layer += 1
                self._waiting = list(range(len(sheets)))
            if self._waiting:
                self._add_layer(sheets[self._waiting.pop()])
        self._lengthen(dt)

    def _whole(self):
        """Every bone is there, with all its length."""
        return all(tip is not None and tip.span[1] >= 1.0 for tip in (self._tip(b.name) for b in self.arena.rig_spec.bones))

    # --- flesh ------------------------------------------------------------------------------------
    def _add_layer(self, sheet):
        """What touches him in this sheet and is missing is his again, as far as the front of its bone."""
        if not sheet.missing:
            return
        flesh, live = self.actor.body.flesh, sheet.live
        grown = []
        for name in sheet.map.bones:
            tip = self._tip(name)
            if tip is None:
                continue
            far, rough = None, 0.0
            if tip.span[1] < 1.0:
                whole = flesh.spec_length(name)
                far = self.front[name] = self.front.get(name, tip.span[1] * whole) + CELL
                far, rough = far / whole, RAGGED * CELL / whole
            for t, cells, _bony in flesh.bands(name):
                if far is not None and t > far:
                    break
                for i in cells:
                    if (live[i] != 1 and (far is None or t <= far - rough * NOISE[i % 4099])
                            and NOISE[(i + 131 * self._layer) % 4099] >= SKIPS and self._touches(sheet, i)):
                        grown.append(i)
        self._lay(sheet, grown)

    @staticmethod
    def _touches(sheet, i):
        """Something of him is beside cell i."""
        live, w, n = sheet.live, sheet.w, len(sheet.live)
        return bool(i % w and live[i - 1] == 1 or i % w < w - 1 and live[i + 1] == 1
                    or i >= w and live[i - w] == 1 or i + w < n and live[i + w] == 1)

    def _lay(self, sheet, cells):
        """These cells are his, whoever had them."""
        if not cells:
            return
        robbed = any(sheet.live[i] > 1 for i in cells)
        for i in cells:
            sheet.grow(i)
        self.actor.injury.circulation.known(sheet, cells)
        sheet.wounded += 1
        sheet.version += 1
        sheet.torn = sheet.torn or robbed           # the old part has to be looked at (papa.sever)

    def _covered(self, bone):
        """How much of the whole bone has flesh round it again, from where this piece of it ends."""
        sheet, reach = self.actor.body.flesh.sheet(bone.name), bone.span[1]
        for t, cells, _bony in self.actor.body.flesh.bands(bone.name):
            if t <= bone.span[1]:
                continue
            if t >= 1.0:
                break
            if sum(1 for i in cells if sheet.live[i] == 1) < WHOLE_ROW * len(cells):
                return reach
            reach = t
        return 1.0

    # --- bones ------------------------------------------------------------------------------------
    def _bud(self):
        """A bone that is missing starts, where its parent is whole."""
        body = self.actor.body
        for bs in self.arena.rig_spec.bones:
            if bs.parent is None or self._tip(bs.name) is not None:
                continue
            parent = self._tip(bs.parent)
            joint = body.P.get(bs.a)
            if parent is None or parent.span[1] < 1.0 or joint not in body.mine():
                continue
            sheet, most = body.flesh.sheet(bs.name), BUD / body.flesh.spec_length(bs.name)
            first = [i for t, cells, _bony in body.flesh.bands(bs.name) if t <= most for i in cells]
            if sheet is body.flesh.sheet(bs.parent) and not any(self._touches(sheet, i) for i in first):
                continue                            # there is a hole where it would hold on to him
            self._start(bs, parent, joint)
            self._lay(sheet, [i for i in first if sheet.live[i] != 1])      # it holds on to him before anybody looks

    def _start(self, bs, parent, joint):
        body, spec, world = self.actor.body, self.arena.rig_spec, self.actor.body.world
        whole, flip = body.flesh.spec_length(bs.name), body.facing < 0
        angle = flex.rest_angle(spec, bs.name, flip) + flex.turn_of(spec, parent)
        size = min(BUD, whole * 0.5)
        end = world.add_point(bs.b + "_bud", joint.x + size * math.cos(angle), joint.y + size * math.sin(angle),
                              spec.points[bs.b][2] * LIGHT, min(joint.r, spec.points[bs.b][3]))
        end.px, end.py = end.x - (joint.x - joint.px), end.y - (joint.y - joint.py)
        name = end.name
        while name in body.P:
            name += "_"
        body.P[name] = end
        bone = Bone(bs.name, joint, end, bs.width, bs.image, parent, bs.layer, hit_width=bs.hit_width,
                    hit_extend=(Bone.reach(bs.hit_extend)[0], 0.0))
        bone.body, bone.flip, bone.anchors, bone.span = body, flip, bs.anchors, (0.0, size / whole)
        bone.stick = world.add_stick(joint, end, 1.0, size, 1.0)
        body.sticks.append(bone.stick)
        body.bones.append(bone)
        body.adopt(bone)
        for js in spec.joints:
            if js.bone == bs.name:
                self._joint(bone, js)
        self.front[bs.name] = size
        self.actor.injury.stumps.add(bone)

    def _joint(self, bone, js):
        """The joint js of the rig, for this new bone of his."""
        body, points = self.actor.body, self.arena.rig_spec.points
        a = body.P[js.a]
        if bone.parent.span[0] > 0.0 and a is body.bone(bone.parent.name).a:
            a = bone.parent.a                       # its parent is broken: the half it hangs on
        j = body.world.add_joint(a, bone.a, bone.b, js.lo, js.hi)
        j.rest = rel_angle(*(_Place(*points[n][:2]) for n in (js.a, js.b, js.c)))
        if body.facing < 0:
            j.mirror()
        body.joints.append(j)
        bone.joints.append(j)
        body.limit(bone, j)

    def _lengthen(self, dt):
        """The bones follow the flesh that has grown round them."""
        body, spec = self.actor.body, self.arena.rig_spec
        for bs in spec.bones:
            bone = self._tip(bs.name)
            if bone is None or bone.span[1] >= 1.0:
                continue
            whole = body.flesh.spec_length(bs.name)
            more = min(self.pace * BONE_FASTER * dt / whole, self._covered(bone) - bone.span[1])
            if more <= 0.0:
                continue
            a, b = bone.a, bone.b
            n = math.hypot(b.x - a.x, b.y - a.y) or 1.0
            step = more * whole
            for at, was, u in (("x", "px", (b.x - a.x) / n), ("y", "py", (b.y - a.y) / n)):
                setattr(b, at, getattr(b, at) + u * step)       # it moves, and gets no speed by it
                setattr(b, was, getattr(b, was) + u * step)
            end = bone.span[1] + more
            bone.span = (bone.span[0], 1.0 if end > 1.0 - 1e-6 else end)
            bone.stick.length += step
            self._stretch(bs, bone)
            if bone.span[1] >= 1.0:
                self._finish(bs, bone)

    def _stretch(self, bs, bone):
        """The muscles that hold on to its end grow with it: left at the length a blade cut them to, they break his neck."""
        points, names = self.arena.rig_spec.points, {p: n for n, p in self.actor.body.P.items()}
        (ax, ay), (bx, by), t = points[bs.a][:2], points[bs.b][:2], bone.span[1]
        for s in bone.soft:
            other = points.get(names.get(s.b if s.a is bone.b else s.a))
            if bone.b in (s.a, s.b) and other is not None:
                s.length = math.hypot(ax + (bx - ax) * t - other[0], ay + (by - ay) * t - other[1])

    def _finish(self, bs, bone):
        """It has all its length again: what the rig hangs on its end is there, and it is a bone like any other."""
        body, spec, injury = self.actor.body, self.arena.rig_spec, self.actor.injury
        body.rename(bone.b, bs.b)
        bone.hit_extend = (bone.hit_extend[0], Bone.reach(bs.hit_extend)[1])
        injury.stumps.discard(body.bone(bs.name))
        injury.stumps.discard(bone)
        self.front.pop(bs.name, None)
        if bs.name in TORSO_BONES:
            self._corners(bs, bone)
        for ss in spec.soft:                        # the muscles of his neck and back
            owner = body.bone(ss.bone)
            a, b = body.P.get(ss.a), body.P.get(ss.b)
            his = body.mine()
            if a in his and b in his and body.connected(owner) and not any({s.a, s.b} == {a, b} for s in owner.soft):
                (ax, ay), (bx, by) = spec.points[ss.a][:2], spec.points[ss.b][:2]
                s = body.world.add_stick(a, b, ss.stiffness, math.hypot(bx - ax, by - ay))
                body.sticks.append(s)
                owner.soft.append(s)
                body.tone(s, owner)
        body.refit()
        if not body.halved:
            injury.halved = None

    def _corners(self, bs, bone):
        """His hips: the points of the trunk that are no bone's end, where they lie beside this one, and what holds them."""
        body, spec = self.actor.body, self.arena.rig_spec
        his, flip = body.mine(), body.facing < 0
        turn = flex.turn_of(spec, bone)
        c, s = math.cos(turn), math.sin(turn)
        ox, oy = spec.points[bs.b][:2]
        new = set()
        for name in spec.torso:
            if body.P.get(name) in his:
                continue
            x, y, mass, r = spec.points[name]
            dx, dy = (ox - x if flip else x - ox), y - oy
            p = body.world.add_point(name, bone.b.x + dx * c - dy * s, bone.b.y + dx * s + dy * c, mass * LIGHT, r * 0.5)
            p.px, p.py = p.x - (bone.b.x - bone.b.px), p.y - (bone.b.y - bone.b.py)
            body.rename(p, name)
            new.add(p)
        body.torso_points = [body.P[n] for n in spec.torso]
        ends = {bs.a, bs.b}
        for a, b in spec.rigid:
            pa, pb = body.P[a], body.P[b]
            if {a, b} != ends and (pa in new or pb in new or bone.b in (pa, pb)) and not body.tied(pa, pb):
                (ax, ay), (bx, by) = spec.points[a][:2], spec.points[b][:2]
                body.sticks.append(body.world.add_stick(pa, pb, 1.0, math.hypot(bx - ax, by - ay)))

    # --- size and weight --------------------------------------------------------------------------
    def _fill_out(self, dt):
        """Every point and bone of his comes back to the weight and thickness that the rig gives it, or its share of that."""
        body, spec = self.actor.body, self.arena.rig_spec
        k, step = 1.0 - math.exp(-dt / GAINS), FILLS_OUT * dt
        want = {body.P[n]: spec.points[n][2:] for n in spec.points if n in body.P}
        his = body.mine()
        for bone in body.bones:
            if not body.connected(bone):
                continue
            bs = spec.bone(bone.name)
            if bone.span[1] < 1.0:
                (_x, _y, ma, ra), (_x, _y, mb, rb) = spec.points[bs.a], spec.points[bs.b]
                if cutting.far_half(body, bone) is None:
                    want[bone.b] = (max(LIGHT, bone.span[1]) * mb, ra + (rb - ra) * bone.span[1])
            thick = body.thick[bone.name]
            bone.stick.half_width += max(-step, min(step, thick - bone.stick.half_width))
        for p, (mass, r) in want.items():
            if p in his and p.inv_mass:
                now = 1.0 / p.inv_mass
                if abs(now - mass) > 1e-3 * mass:
                    p.inv_mass = 1.0 / (now + (mass - now) * k)
                if p.r != r:
                    p.r += max(-step, min(step, r - p.r))


class _Place(object):
    __slots__ = ("x", "y")

    def __init__(self, x, y):
        self.x, self.y = x, y
