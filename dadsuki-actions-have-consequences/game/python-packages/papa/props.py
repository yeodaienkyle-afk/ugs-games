"""The things lying about in the room, and the ropes and pins.

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks); what the things
are is papa.items, their physics papa.collide (registered as a World solver), and the hand that
holds one papa.hand.

Whatever strikes him, thrown, swung or fallen on, does so with its momentum at that spot: the
solver reports the contact to on_body_hit, which passes it on as arena.blow. Events: "prop_hit" (a
knock too weak to wound; strength = px/s, source = item id), "prop_break" (source = item id),
"stick" and "pull_out" (a blade stays in him, comes out; strength = px deep, source = item id).
"""
import math

from papa import blades, collide, damage, flesh, organs
from papa.body import Body
from papa.items import BOULDER_R, ITEMS, Blast, box, light, weight
from papa.physics import STEP, seg_dist

MAX_PROPS = 40              # the oldest goes when another is made
WORN_MOST = 5               # so many of one thing that came off him lie about at most
TUMBLE = 0.06               # rad/s it turns for each px/s it flies off sideways
MAX_LINKS = 20              # ropes and pins together; the oldest goes
TAUT = 3.0                  # px less than its length at which a rope is taut
PIN_PICK = 16.0             # px: a click this close to a pin removes it
ANCHOR_REACH = 14.0         # px from a bone's surface or a prop a rope end still catches it
ROPE_MIN = 20.0             # px: a shorter drag ties nothing
PUSH_MASS = 4.0             # a hit moves a prop this heavy or lighter at full speed
HIT_EVENT_GAP = 0.15        # s between two "prop_hit" events of one prop
BLOW_GAP = 0.15             # s between two blows of one prop on one of his bones
RESTING_HARD = 0.35         # how hard a thing is that he runs into, x what it is when it hits him
HARDER = 1.25               # x as hard as the blow just counted: the same blow, but this is the brunt of it
SPREAD = 0.35               # of a blow is left at least for each further part of him it touches
BREAK_PER_SPEED = 1.0 / 20.0    # damage per px/s of an arrival faster than break_speed
PIN_MASS = 20.0             # this much lying on him and his muscles give up
MAX_SHARDS = 80
SHARD_LIFE = 4.0            # s

CUT_SPEED = 380.0           # px/s from which an edge that nothing holds up to him cuts, and one that only bruises goes through him
FELT_EVERY = 0.12           # s in which what a blade does to him is felt as one ...
HEARD_EVERY = 0.5           # ... and heard as one
CUT_DRAG = 0.8              # of its speed a saw, or a blade that only bruises, keeps for each part it goes
                            # through; the rest is his (one that goes into him: papa.blades)

FACE_DEPTH = 4.0            # px: flesh gives this much before all of a thing is in contact
PRESSES = 10.0              # rig units: a heavier thing does not stop on him, its weight comes after: that counts too
FACE_LEAST = 3.0            # px: no blunt corner is keener than this


class Prop(collide.Rigid):
    """One item in the room. art: the sprite's middle, in the prop's own coordinates (from its
    centre of mass); flip: turned over, so its sprite is drawn upside down."""

    def __init__(self, world, kind, x, y):
        spec = ITEMS[kind]
        w, h = spec.w, spec.h
        if kind == "boulder":
            shape = {"radius": BOULDER_R}
        else:
            shape = {"parts": [[(fx * w, fy * h) for fx, fy in part] for part in spec.parts or (box(0, 0, 1, 1),)],
                     "weights": spec.weights}
        collide.Rigid.__init__(self, world, kind, x, y, weight(spec), spec.friction, spec.bounce, **shape)
        self.id = kind
        self.spec = spec
        self.light = light(spec)
        self.heft = spec.mass / self.mass       # x what stands behind a spot of it: what its blow there counts for
        self.hp = spec.hp
        self.broken = False         # to be removed at the end of the frame
        self.fuse = None            # the arena.Explosive it has become, once lit
        self.running = False        # its trigger is held: the chain runs, the flame burns
        self.through = {}           # his Body -> while this blade goes through it: does it cut (True), or
                                    # has it been drawn out and is only leaving (False)
        self.stuck = None           # the blades.Stuck that holds it in him
        self.pressed = 0.0          # how hard its point or edge has been pushed against him lately
        self.hit_at = -1e9
        self.struck = {}            # his Bone -> clock of this prop's last blow on it ...
        self.bitten = {}            # ... and at which its blade last came out of it
        self.force = {}             # his Bone -> speed x mass of its last blow on it

    def face(self, part, nx, ny):
        """How wide it meets him, px, when `part` of it pushes him along (nx, ny): what lies within FACE_DEPTH of
        its foremost edge there."""
        if self.spec.face is not None:
            return self.spec.face[0]
        if not self.parts:
            return 2.0 * math.sqrt(max(1.0, (2.0 * self.radius - FACE_DEPTH) * FACE_DEPTH))
        shapes = [corners for corners, _normals in self.geometry()]
        front = max(x * nx + y * ny for x, y in shapes[part]) - FACE_DEPTH
        low = high = None
        for corners in [shapes[part]] + shapes[:part] + shapes[part + 1:]:
            beside, last = [], corners[-1]
            for x, y in corners:
                d, was = x * nx + y * ny - front, last[0] * nx + last[1] * ny - front
                if d >= 0.0:
                    beside.append(y * nx - x * ny)
                if d * was < 0.0:           # that edge goes through the line FACE_DEPTH back
                    k = was / (was - d)
                    beside.append((last[1] + (y - last[1]) * k) * nx - (last[0] + (x - last[0]) * k) * ny)
                last = (x, y)
            if beside and (low is None or (min(beside) <= high + 1.0 and max(beside) >= low - 1.0)):
                low = min(beside) if low is None else min(low, *beside)
                high = max(beside) if high is None else max(high, *beside)
        return max(FACE_LEAST, high - low)

    def at(self, fx, fy):
        """The spot at fractions (fx, fy) of the sprite, in the prop's own coordinates."""
        if not self.parts:
            return (fx - 0.5) * self.spec.w, (fy - 0.5) * self.spec.h
        x, y = fx * self.spec.w - self.origin[0], fy * self.spec.h - self.origin[1]
        return x, -y if self.flip else y

    @property
    def art(self):
        return self.at(0.5, 0.5)

    @property
    def muzzle(self):
        """(x, y) in the room where it shoots from; it shoots toward its angle."""
        return self.to_room(*self.at(*self.spec.muzzle))

    def keen(self, part):
        """How sharp this part of it is, 0..1."""
        edge = self.spec.edge
        return edge[1] if edge is not None and part >= edge[0] else 0.0

    def met_at(self, x, y):
        """The spot (x, y) of a contact in its own coordinates: contacts are found at the pose of a step ago."""
        c, s = math.cos(self.pa), math.sin(self.pa)
        dx, dy = x - self.px, y - self.py
        return dx * c + dy * s, dy * c - dx * s

    def spot_speed(self, lx, ly):
        """(vx, vy) px/s of the spot (lx, ly) of it."""
        x, y = self.to_room(lx, ly)
        vx, vy, spin = self.velocity()
        return vx - spin * (y - self.y), vy + spin * (x - self.x)


class Shard(object):
    """A flying splinter of a broken prop: looks only, hits nothing."""
    __slots__ = ("kind", "x", "y", "vx", "vy", "angle", "spin", "life")

    def __init__(self, kind, x, y, vx, vy, spin):
        self.kind, self.x, self.y, self.vx, self.vy = kind, x, y, vx, vy
        self.angle, self.spin, self.life = 0.0, spin, SHARD_LIFE


class Props(object):
    NOT_IN_SCENE = ("rope_from",)       # the player has the rope in hand

    def __init__(self, arena):
        self.arena = arena
        self.items = []             # oldest first
        self.links = []             # ropes and pins (collide.Link); slack=False is a pin
        self.stuck = []             # blades.Stuck: the blades in him
        self.shards = []
        self.solver = collide.Solver(arena, self)
        arena.world.solvers.append(self.solver)
        self.rope_from = None       # the first end of a rope being laid (rope_point): a collide end

    # --- making and removing --------------------------------------------------------------
    def spawn(self, kind, x, y):
        """A new prop with its centre of mass at (x, y), moved inside the room, at rest. Past
        MAX_PROPS the oldest one goes."""
        while len(self.items) >= MAX_PROPS:
            self.remove(self.items[0])
        prop = Prop(self.arena.world, kind, x, y)
        prop.keep_inside()
        prop.write()
        self.items.append(prop)
        return prop

    def shed(self, kind, head, t, vx, vy):
        """What he wore at fraction t of his head comes off, before his face, the way he looks. Returns the prop."""
        mine = [p for p in self.items if p.id == kind]
        for prop in mine[:max(0, len(mine) + 1 - WORN_MOST)]:
            self.remove(prop)
        dx, dy, facing = head.b.x - head.a.x, head.b.y - head.a.y, head.body.facing
        length = math.hypot(dx, dy) or 1.0
        out = facing * (head.width + ITEMS[kind].w) * 0.5
        prop = self.spawn(kind, head.a.x + dx * t - dy / length * out, head.a.y + dy * t + dx / length * out)
        prop.a = math.atan2(dy, dx) + math.pi / 2.0
        if facing < 0:
            prop.mirror(0.0, 0.0)
            prop.a += math.pi
        prop.pa = prop.a
        prop.keep_inside()
        prop.write()
        prop.set_velocity(vx, vy, TUMBLE * vx)
        return prop

    def remove(self, prop):
        if prop not in self.items:
            return
        self.arena.hand.forget(prop)
        self.arena.snuff(prop)
        self.items.remove(prop)
        self._free(prop)
        gone = set(prop.points)
        world = self.arena.world
        world.points = [p for p in world.points if p not in gone]
        self.links = [ln for ln in self.links if ln.a.prop is not prop and ln.b.prop is not prop]
        if self.rope_from is not None and self.rope_from.prop is prop:
            self.rope_from = None
        self.solver.wake_all()      # whatever rested on it

    def clear(self):
        for prop in list(self.items):
            self.remove(prop)
        self.links = []
        self.shards = []
        self.rope_from = None

    # --- finding, hitting, breaking -------------------------------------------------------
    def prop_at(self, x, y, slop=0.0, past=None):
        """The newest prop at (x, y), or None. past: one that does not count."""
        for prop in reversed(self.items):
            if prop is not past and prop.contains(x, y, slop):
                return prop
        return None

    def strike(self, prop, x, y, vx, vy, amount):
        """A tool hit on prop at (x, y): pushed with (vx, vy) px/s (less when heavy) and
        damaged."""
        k = min(prop.mass, PUSH_MASS)
        self.shot(prop, x, y, vx * k, vy * k, amount)

    def shot(self, prop, x, y, jx, jy, amount):
        """A bullet met prop at (x, y): pushed by the momentum (jx, jy), mass x px/s, and damaged."""
        prop.push(x, y, jx / prop.mass, jy / prop.mass)
        self.arena.effects.sparks(x, y, 3)
        self.damage(prop, amount)

    def damage(self, prop, amount):
        if prop.hp is None or prop.broken or amount <= 0.0:
            return
        prop.hp -= amount
        if prop.hp <= 0.0:
            prop.broken = True

    def _break(self, prop):
        """Remove a broken prop: a blast if it is a bomb, else splinters."""
        arena = self.arena
        x, y = prop.x, prop.y
        if isinstance(prop.spec.use, Blast):
            arena.detonate(prop.id, prop.spec.use, x, y)
        else:
            vx, vy, _ = prop.velocity()
            rng = arena.rng
            for _ in range(10):
                self.shards.append(Shard(prop.spec.shards or "wood", x + rng.uniform(-0.3, 0.3) * prop.spec.w,
                                         y + rng.uniform(-0.3, 0.3) * prop.spec.h,
                                         vx * 0.4 + rng.uniform(-260.0, 260.0),
                                         vy * 0.4 + rng.uniform(-420.0, 60.0), rng.uniform(-12.0, 12.0)))
            del self.shards[:-MAX_SHARDS]
            arena.effects.sparks(x, y, 10)
        arena.emit("prop_break", x, y, prop.spec.mass, prop.id)
        self.remove(prop)

    # --- the solver's reports -------------------------------------------------------------
    def on_contact(self, prop, speed):
        """prop hit the room or another prop at speed px/s."""
        if prop.hp is not None and speed > prop.spec.break_speed:
            self.damage(prop, (speed - prop.spec.break_speed) * BREAK_PER_SPEED)

    def on_body_hit(self, prop, bone, t, part, speed, mass, nx, ny, x, y):
        """`part` of prop met bone (at fraction t) at speed px/s with `mass` behind it; (nx, ny)
        points from the prop to him. True: it is a blade and goes in."""
        if bone in bone.body.gone:          # another spot of it, or another thing, destroyed that in this very step
            return True
        arena = self.arena
        keen = prop.keen(part)
        inside = bone.body in prop.through
        cuts = keen > 0.0 and (speed >= CUT_SPEED or prop.running)
        if blades.may_stick(prop, arena.level):
            lx, ly = prop.met_at(x, y)
            way = blades.way(prop, *self._closing(prop, bone, t, x, y), lx=lx)
            speeds = prop.spot_speed(lx, ly)
            if way is not None and (way.point or keen and self._set(prop, math.hypot(*speeds))) \
                    and self._bite(prop, bone, way, x, y, inside, energy=mass * speed * speed / 2.0, speed=speed):
                return True
            if inside:
                return True
            cuts = False                    # its flat or its back, or too weak: it knocks
        fresh = arena.now - max(prop.struck.get(bone, -1e9), arena.cut_at.get(bone, -1e9)) >= BLOW_GAP
        # it grazed him first and hits him now: papa.injury.fresh_blow counts what is more
        if fresh or not cuts and bone in prop.force and speed * mass > HARDER * prop.force[bone]:
            # another part of him has taken some of it already
            took = max([prop.force.get(b, 0.0) for b, at in prop.struck.items()
                        if b is not bone and b.body is bone.body and arena.now - at < BLOW_GAP] or [0.0])
            share = max(SPREAD, 1.0 - took / (speed * mass))
            prop.struck[bone], prop.force[bone] = arena.now, speed * mass
            vx, vy = prop.spot_speed(*prop.to_local(x, y))
            its = min(1.0, max(0.0, (vx * nx + vy * ny) / speed))       # its share of the speed they met at
            r = arena.blow(bone, t, nx, ny, speed, mass, "sharp" if cuts else "blunt", source=prop.id,
                           hard=prop.spec.hard * (RESTING_HARD + (1.0 - RESTING_HARD) * its),
                           sharp=keen if cuts else 0.0, share=share,
                           touch=flesh.Touch(x, y, prop.face(part, nx, ny), sinks=prop.spec.face[1] if prop.spec.face else FACE_DEPTH,
                                             crush=max(1.0, (prop.spec.mass / PRESSES) ** 2), mass=mass))
            if r is None and arena.now - prop.hit_at >= HIT_EVENT_GAP:
                prop.hit_at = arena.now
                arena.emit("prop_hit", x, y, speed, prop.id)
            if cuts:
                shove = speed * (1.0 - CUT_DRAG) * mass / (prop.heft * prop.light)
                for p, share in ((bone.a, 1.0 - t), (bone.b, t)):
                    p.add_velocity(nx * shove * share * p.inv_mass, ny * shove * share * p.inv_mass)
                prop.vx, prop.vy, prop.w = prop.vx * CUT_DRAG, prop.vy * CUT_DRAG, prop.w * CUT_DRAG
        if cuts:
            prop.through[bone.body] = True
            return True
        self.on_contact(prop, speed)
        return False

    # --- blades in him --------------------------------------------------------------------
    @staticmethod
    def _closing(prop, bone, t, x, y):
        """(vx, vy) px/s of the spot (x, y) of prop against the bone there."""
        vx, vy = prop.spot_speed(*prop.met_at(x, y))
        (ax, ay), (bx, by) = bone.a.velocity(), bone.b.velocity()
        return vx - ax * (1.0 - t) - bx * t, vy - ay * (1.0 - t) - by * t

    def _set(self, prop, speed):
        """Whether something holds its edge up to him: the hand, a pin, a rope, or its own speed. A blade that lies about turns
        onto its flat under him."""
        return (self.arena.hand.prop is prop or speed >= CUT_SPEED
                or any(end.prop is prop for link in self.links for end in link.ends()))

    def _tough(self, body):
        """How many times the usual force a blade needs in him (papa.serums)."""
        actor = self.arena.actor_of(body)
        return 1.0 / actor.serums.lets_in("sharp") if actor is not None else 1.0

    def _bite(self, prop, bone, way, x, y, inside, energy=0.0, force=0.0, speed=0.0):
        """A blade is at bone with its edge or its point, along `way`, with so much behind it: it goes in, or it does not.
        Returns whether it does."""
        arena, body = self.arena, bone.body
        if arena.now - max(prop.bitten.get(bone, -1e9), arena.cut_at.get(bone, -1e9)) < BLOW_GAP:
            return inside
        _lx, _ly, sx, sy = blades.spot(prop, x, y, way)
        met = blades.meets([b for b in body.bones if b not in body.gone and arena.now
                            - max(prop.bitten.get(b, -1e9), arena.cut_at.get(b, -1e9)) >= BLOW_GAP], sx, sy, way, speed * STEP)
        if not met or not blades.goes_in(prop, met[1], way, energy, force, self._tough(body)):
            return False
        bone = met[0]
        prop.wake()
        prop.through.pop(bone.body, None)
        prop.pressed = 0.0
        prop.stuck = blades.Stuck(prop, bone, x, y, way, self._tough(body))
        self.stuck.append(prop.stuck)
        return True

    def on_press(self, prop, bone, t, nx, ny, x, y, force):
        """What is sharp of a blade rests or pushes on bone at (x, y) with this force, along (nx, ny)."""
        if prop.stuck is not None or bone.body in prop.through or bone in bone.body.gone or not blades.may_stick(prop, self.arena.level):
            return
        way = blades.way(prop, nx, ny, prop.met_at(x, y)[0])
        if way is not None and (way.point or self._set(prop, 0.0)):
            prop.pressed += (1.0 - blades.LEANS) * force
            if prop.pressed >= blades.SKIN:
                self._bite(prop, bone, way, x, y, False, force=prop.pressed)

    def _wound(self, stuck, cuts):
        """The blade in him has gone on: what that did. Returns whether it is still in him."""
        arena, prop = self.arena, stuck.prop
        bone = cuts.bone if cuts.bone in stuck.body.bones else stuck.bone       # in pieces since then
        x, y = cuts.x1, cuts.y1
        t = seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)[1]
        amount = cuts.px / organs.DEPTH_PER
        if amount <= 0.0:
            return True
        arena.hurt_by = prop.id
        arena.hit(bone, t, (x - cuts.x0) / STEP, (y - cuts.y0) / STEP, amount, "sharp", event=False, feel=False, push=False,
                  source=prop.id, touch=flesh.Touch(x, y, FACE_DEPTH if cuts.wide else 0.0, mass=prop.spec.mass, cuts=cuts))
        stuck.sore += amount
        return prop.stuck is stuck and stuck.follow()

    def _tell(self, stuck):
        """He feels what the blade in him has done since he last did, and it is heard."""
        arena, bone = self.arena, stuck.bone
        amount, stuck.sore, stuck.felt_at = stuck.sore, 0.0, arena.now
        actor = arena.actor_of(bone.body)
        if actor is None or not amount:
            return
        felt = actor.brain.total_damage
        x, y = stuck.prop.to_room(stuck.lx, stuck.ly)
        t = seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)[1]
        damage.feel_hit(actor.body, actor.brain, arena.effects, bone, t, 0.0, 0.0, amount, "sharp", arena.now)
        arena.total_damage += actor.brain.total_damage - felt
        stuck.unheard += amount
        if arena.now - stuck.said_at >= HEARD_EVERY:
            stuck.said_at = arena.now
            arena.emit("hit_sharp", x, y, stuck.unheard, stuck.prop.id)
            stuck.unheard = 0.0

    def _leave(self, stuck, through):
        """The blade is out of him: free, and it touches nothing of him until it is clear of him. through: on the other
        side, so what else of him it reaches it cuts too; None: it was never in, so it lies against him."""
        prop, now = stuck.prop, self.arena.now
        if stuck.sore:
            self._tell(stuck)
        self._free(prop)
        if through is not None:
            prop.through[stuck.body] = through
        limb = stuck.body.flesh.sheet(stuck.bone.name)
        for bone in stuck.body.bones:           # one swing does not cut an arm in three
            if stuck.body.flesh.sheet(bone.name) is limb:
                prop.bitten[bone] = now
        if stuck.told:
            self.arena.emit("pull_out", prop.x, prop.y, stuck.deepest, prop.id)

    def _free(self, prop):
        if prop.stuck is not None:
            self.stuck.remove(prop.stuck)
            prop.stuck = None

    def expel(self, actor, px):
        """His flesh pushes the blades in it out by so much; one that is out falls (after_passes)."""
        for stuck in self.stuck:
            if stuck.body is actor.body and stuck.body.connected(stuck.bone):
                stuck.expel(px)

    def untie(self, gone):
        """Nothing is left of these bones: what was tied to them or stuck in them is loose."""
        gone = set(gone)
        self.links = [ln for ln in self.links if getattr(ln.a, "bone", None) not in gone and getattr(ln.b, "bone", None) not in gone]
        if self.rope_from is not None and self.rope_from.bone in gone:
            self.rope_from = None
        for stuck in [s for s in self.stuck if not s.follow()]:
            self._free(stuck.prop)

    def holds(self, actor):
        """Whether the player has a blade in hand that is stuck in this body."""
        prop = self.arena.hand.prop
        return prop is not None and prop.stuck is not None and prop.stuck.body is actor.body

    def hangs(self, actor):
        """Whether he is fixed to the room, by a pin or by a rope that is taut."""
        for link in self.links:
            for end, other in (link.ends(), link.ends()[::-1]):
                if end.bone is None or type(other) is not collide.FixedEnd:
                    continue
                if end.bone.body is actor.body and actor.body.connected(end.bone):
                    (x, y), (ox, oy) = end.pos(), other.pos()
                    if not link.slack or math.hypot(x - ox, y - oy) > link.length - TAUT:
                        return True
        return False

    def after_passes(self):
        """Every physics step, after the solver's passes: the blades in him go on, stay or come out."""
        now = self.arena.now
        for stuck in list(self.stuck):
            cuts = stuck.slide()
            stuck.tough = self._tough(stuck.body)
            there = all([self._wound(stuck, c) for c in cuts if stuck.prop.stuck is stuck])
            if not there or stuck.through:
                self._leave(stuck, not stuck.point)
            elif stuck.out:
                self._leave(stuck, None if stuck.missed else False)
            elif stuck.sore and (not cuts or now - stuck.felt_at >= FELT_EVERY):
                self._tell(stuck)
            elif not cuts and not stuck.told and stuck.depth >= blades.SHALLOW:
                stuck.told = True
                self.arena.emit("stick", *stuck.prop.to_room(stuck.lx, stuck.ly), stuck.depth, stuck.prop.id)

    # --- ropes and pins -------------------------------------------------------------------
    def end_at(self, x, y, past=None):
        """What a rope tied at (x, y) catches: one of his bones, a prop, or else that very spot of
        the room. past: an end; what hangs together with it is not caught."""
        held = Body.top_of(past.bone) if past is not None and past.bone is not None else None
        near = [a.body.nearest_bone(x, y, [b for b in a.body.bones if Body.top_of(b) is not held])
                for a in self.arena.actors]
        bone, d, t = min(near, key=lambda r: r[1])
        if d <= ANCHOR_REACH:
            return collide.BoneEnd(bone, t)
        prop = self.prop_at(x, y, ANCHOR_REACH, past and past.prop)
        if prop is not None:
            return collide.PropEnd(prop, *prop.to_local(x, y))
        left, top, right, bottom = self.arena.world.bounds
        return collide.FixedEnd(min(max(x, left), right), min(max(y, top), bottom))

    def tie(self, x0, y0, x1, y1):
        """A rope from what is at (x0, y0) to what is at (x1, y1), as long as they are apart
        now. Returns the Link, or None (too short, or nothing loose to tie)."""
        a, b = self.end_at(x0, y0), self.end_at(x1, y1)
        return self._link(self._rope(a, b)) if self._misfit(a, b) is None else None

    @staticmethod
    def _misfit(a, b):
        """Why no rope goes from end a to end b: "short", "loose" (neither is on him or a prop), or None."""
        (ax, ay), (bx, by) = a.pos(), b.pos()
        if math.hypot(bx - ax, by - ay) < ROPE_MIN:
            return "short"
        return "loose" if type(a) is collide.FixedEnd and type(b) is collide.FixedEnd else None

    @staticmethod
    def _rope(a, b):
        (ax, ay), (bx, by) = a.pos(), b.pos()
        return collide.Link(a, b, math.hypot(bx - ax, by - ay))

    def rope_point(self, x, y):
        """The next end of a rope, at (x, y). The first is what lies there, past what the hand holds, for that is under
        the cursor all the time; the second is what the hand holds, or else what lies there. Returns "first",
        "tied", or why it is not tied yet ("short", "loose"): the first end stays."""
        held = self.arena.hand.end()
        if self.rope_from is None:
            self.rope_from = self.end_at(x, y, past=held)
            return "first"
        end = held or self.end_at(x, y)
        misfit = self._misfit(self.rope_from, end)
        if misfit is None:
            self._link(self._rope(self.rope_from, end))
            self.rope_from = None
        return misfit or "tied"

    def turn_over(self, grip):
        """Mirror the prop in the hand, and what is tied to it with it."""
        grip.turn_over()
        ends = [e for ln in self.links for e in ln.ends()] + [self.rope_from]
        for end in ends:
            if end is not None and end.prop is grip.prop:
                end.ly = -end.ly

    def pin(self, x, y):
        """Fix the spot of him or of a prop under (x, y) to the room; on a pin, remove it.
        Returns "pinned", "freed" or None (nothing there)."""
        end = self.end_at(x, y)
        return self._free_pin(x, y) or (None if type(end) is collide.FixedEnd else self._pin(end))

    def pin_end(self, end):
        """The same for this end, a spot of what the hand holds: a pin through something else there stays."""
        return self._free_pin(*end.pos(), of=end) or self._pin(end)

    def _free_pin(self, x, y, of=None):
        """Take out the pin at (x, y), if there is one; of: only one through the same thing as this end."""
        for link in self.links:
            px, py = link.b.pos()
            if (not link.slack and math.hypot(px - x, py - y) <= PIN_PICK
                    and (of is None or link.a.prop is of.prop and link.a.bone is of.bone)):
                self.links.remove(link)
                self.solver.wake_all()
                return "freed"
        return None

    def _pin(self, end):
        self._link(collide.Link(end, collide.FixedEnd(*end.pos()), 0.0, slack=False))
        return "pinned"

    def _link(self, link):
        for end in link.ends():
            if end.prop is not None:
                end.prop.wake()
        self.links.append(link)
        if len(self.links) > MAX_LINKS:
            self.links.pop(0)
        return link

    def _prune_links(self):
        """Drop ties to bodies that are gone (respawn, clear); what was stuck in one falls."""
        if not self.links and not self.stuck and self.rope_from is None:
            return
        bodies = [a.body for a in self.arena.actors]
        for stuck in [s for s in self.stuck if s.body not in bodies]:
            self._free(stuck.prop)
            stuck.prop.through.update((body, False) for body in bodies)     # it falls out of whoever stands there now
        self.links = [ln for ln in self.links
                      if all(e.bone is None or e.bone.body in bodies for e in ln.ends())]
        first = self.rope_from
        if first is not None and (first.bone is not None and first.bone.body not in bodies
                                  or first.prop is not None and first.prop not in self.items):
            self.rope_from = None

    # --- arena hooks ----------------------------------------------------------------------
    def on_new_body(self):
        """A body was added or replaced."""
        self._prune_links()

    def weight_on(self, actor, bones=None):
        """Mass of the props lying on his head, trunk or thighs, or only on the bones of these names."""
        loads = self.solver.loads.get(actor, {})
        return sum(prop.mass for prop, on in loads.items() if prop in self.items and (bones is None or on.intersection(bones)))

    def before_frame(self, dt):
        """Once per frame, before the physics steps: what lies on him saps his muscles (the
        brain sets the effort afresh every frame)."""
        self._prune_links()
        for actor in self.arena.actors:
            weight = self.weight_on(actor)
            if weight:
                actor.brain.effort *= max(0.0, 1.0 - weight / PIN_MASS)

    def before_step(self):
        """Before every physics step."""
        for prop in self.items:
            if prop.pressed:
                prop.pressed *= blades.LEANS

    def after_frame(self, dt):
        """Once per frame, after the physics steps: blasts about to go off, broken props,
        splinters."""
        arena = self.arena
        for prop in [p for p in self.items if p.broken]:
            self._break(prop)
        # the arena sets off due explosives right after this: props in reach must be awake to
        # be pushed, and take the blast's damage
        for e in arena.explosives:
            if arena.now < e.until:
                continue
            for prop in self.items:
                if prop is e.prop:
                    continue
                d = max(0.0, math.hypot(prop.x - e.x, prop.y - e.y) - prop.R * 0.5)
                if d < e.spec.radius:
                    prop.wake()
                    self.damage(prop, e.spec.at(d))
        self._update_shards(dt)

    def _update_shards(self, dt):
        if not self.shards:
            return
        g = self.arena.world.gravity * dt
        left, top, right, bottom = self.arena.world.bounds
        alive = []
        for s in self.shards:
            s.life -= dt
            if s.life <= 0.0:
                continue
            s.vy += g
            s.x += s.vx * dt
            s.y += s.vy * dt
            s.angle += s.spin * dt
            if s.y > bottom or s.y < top:
                s.y = min(max(s.y, top), bottom)
                s.vx *= 0.6
                s.vy *= -0.3
                s.spin *= 0.5
            if not left < s.x < right:
                s.x = min(max(s.x, left), right)
                s.vx *= -0.4
            alive.append(s)
        self.shards = alive
