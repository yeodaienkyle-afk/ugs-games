"""Who lies limp and still among things stays where he lies.

A thing wedged between his own limbs is pushed from all sides, more than the solver's few passes can even out. What is
left over shakes the heap and, summed up, carries it along the floor for ever, a dead man too. In life the floor holds
such a heap as one. So: a limp body, or a part that came off one, that kept its shape and its height for SETTLES while it
went slower than CREEPS has come to rest. From then on it is held there, and its shaking dies down, until it is moved for
real: a blow, a fall, a hand, a wind, something that goes its own way against it. One that shakes too hard for that, on
the spot for RESTLESS, is calmed all the same, until it lies still enough.

Pure simulation (no Ren'Py). papa.collide.Solver calls keep() at the end of every physics step.
"""
from papa.body import Body
from papa.physics import STEP

SETTLES = 0.5               # s
CREEPS = 30.0               # px/s: slower than this he only creeps
SHAKES = 10.0               # px a point may be off its place in the heap: what shakes is still at rest
SHOVED = 100.0              # px/s that all of him gets in one step: that moves him for real
RESTLESS = 2.0              # s
CALMS = 0.1                 # share of their speed that his points lose per step


class _Heap(object):
    """One piece of a body as it lay when it was first looked at."""

    def __init__(self, x, y, points):
        self.x, self.y = x, y
        self.shape = {p: (p.x - x, p.y - y) for p in points}
        self.steps = 0
        self.held = False
        self.restless = 0           # steps that it shook on the spot before

    def same(self, x, y, points):
        return (abs(y - self.y) < SHAKES and len(points) == len(self.shape)
                and all(p in self.shape and abs(p.x - x - self.shape[p][0]) < SHAKES
                        and abs(p.y - y - self.shape[p][1]) < SHAKES for p in points))


class Repose(object):
    def __init__(self, arena):
        self.arena = arena
        self._heaps = {}            # topmost bone of a piece -> _Heap

    def keep(self, moved):
        """moved: the bones that something which goes its own way is at."""
        was, self._heaps = self._heaps, {}
        if self.arena.world.gravity <= 0.0:
            return
        for actor in self.arena.actors:
            limp = actor.brain.effort <= 0.0 and not self.arena.props.hangs(actor)
            pieces = {}
            for bone in actor.body.bones:
                pieces.setdefault(Body.top_of(bone), []).append(bone)
            for top, bones in pieces.items():
                whole = top.parent is None
                if whole and not limp or any(b in moved for b in bones):
                    continue
                points = {p for b in bones for p in (b.a, b.b)}
                if whole:
                    points.update(actor.body.torso_points)
                if any(p.driven or p.pinned or not p.inv_mass for p in points):
                    continue
                self._heaps[top] = self._look(was.get(top), points)

    @staticmethod
    def _look(heap, points):
        mass = sum(1.0 / p.inv_mass for p in points)
        x, y = sum(p.x / p.inv_mass for p in points) / mass, sum(p.y / p.inv_mass for p in points) / mass
        if heap is None:
            return _Heap(x, y, points)
        off = x - heap.x
        heap.steps += 1
        slow = abs(off) <= (SHOVED * STEP if heap.held else max(0.3 * SHAKES, CREEPS * STEP * heap.steps))
        if not slow or not heap.same(x, y, points):
            new = _Heap(x, y, points)
            new.restless = heap.restless + heap.steps if slow and abs(y - heap.y) < SHAKES else 0
            return new
        if heap.held:
            for p in points:
                p.x -= off
        elif heap.steps * STEP >= SETTLES:
            heap.x, heap.held = x, True
        if heap.held or (heap.restless + heap.steps) * STEP >= RESTLESS:
            for p in points:
                p.px += CALMS * (p.x - p.px)
                p.py += CALMS * (p.y - p.py)
        return heap
