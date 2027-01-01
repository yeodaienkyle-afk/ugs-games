"""The playground's game state: one World holding the bodies and the items, the player's hand, the
effects pools, bleeding, the violence level and the game clock.

Each body is an Actor: a Body with its own brain, motion (muscles and balance), injury and
mind. arena.body, .brain, .motion, .injury and .mind are the current actor's (the one the
player chose: choose()). arena.props, .traps, .fire and .hand belong to the room. These parts ("systems") share four
optional hooks, called in this order (see update): before_frame(dt), before_step(),
after_frame(dt); on_new_body() runs when their actor's body was replaced (room: any body).

Pure simulation (no Ren'Py). The Ren'Py layer, once per rendered frame:
    arena.update(dt)                      # wall-clock frame time
    for ev in arena.drain_events(): ...   # play sounds, shake the screen
The mouse goes to arena.hand (papa.hand), the tray to papa.tools. Everything random uses arena.rng, so a seeded arena repeats exactly.

Events are Event(name, x, y, strength, source, radius): source is the id of the item, trap or
bare fist ("punch") that caused it, or None; radius is the px reach of an area event, else 0.
- "hit_<kind>": kind is what the hit really did at this level (damage.effective_kind: in
  minimal a knife or bullet is "hit_blunt"); strength = damage.
- "detach": a part of him came off (papa.injury); strength = px across him there.
- "shot": strength = the gun's total damage. "start": a trigger was pulled that goes on
  (a chain, a flame, a fuse).
- "explosion": strength = the damage he felt (counted once per blast, 0 out of reach);
  radius = the blast's radius (its size on screen, whatever he felt).
- "land": a part of him hit the floor at strength px/s or faster than LAND_SPEED.
- "respawn", "heal": strength 0. "serum": something he was given (papa.serums; source = its name) begins, strength 1, or
  ends, 0. "level": the violence level changed (a fresh body, but not
  a death: the respawn stat does not count it).

total_damage is the damage he has felt in this arena, across respawns (the lifetime stat
adds it up): each hit counts once, a blast counts once.
"""
import collections
import math
import random

from papa import ballistics, behaviour, damage, fire, hand, injury, mind, motion, props, rig, serums, soul, traps, water
from papa.body import TORSO_BONES, Body
from papa.effects import Effects
from papa.items import SPLINTER
from papa.memory import Memory
from papa.physics import Drag, World, seg_dist

MEANT = 40.0                # px off his skin a click still means him
MAX_BODIES = 10             # actors in the room at once
BODY_GAP = 220.0            # px between the standing places of several bodies
SLOWMO_SCALE = 0.3          # time scale while slow motion is on
THROW_MAX_SPEED = 4000.0    # px/s cap on a release (spike value)
THROW_SHARE = 0.75          # his whole body leaves with at least this much of the hand's speed
BLAST_LIFT = 235.0          # px/s extra upward kick at the centre of a blast
BLAST_SPARKS = 30           # sparks per explosion (spike value)
SET_DOWN_SPEED = 150.0      # px/s: let go slower than this, on his feet, he is set down
SET_DOWN_GAP = 20.0         # px above the floor that still counts as on it
NEW_MARGIN = 120.0          # px: a body that replaces another where it stands is at least this far from a wall
LAND_SPEED = 700.0          # px/s: a body point hitting the floor this fast makes a "land" event
LAND_GAP = 0.4              # s of game time between two "land" events (bounces of one fall)

Event = collections.namedtuple("Event", "name x y strength source radius", defaults=(None, 0.0))

Shooter = collections.namedtuple("Shooter", "id")      # what ballistics.fly needs of a gun that is no item


class Explosive(object):
    """Something about to blow up at arena.now == until: a lit item (prop), or a spot."""
    __slots__ = ("name", "spec", "until", "prop", "_at")

    def __init__(self, name, spec, until, prop=None, at=(0.0, 0.0)):
        self.name = name
        self.spec = spec            # items.Blast
        self.until = until
        self.prop = prop
        self._at = at

    @property
    def x(self):
        return self.prop.x if self.prop is not None else self._at[0]

    @property
    def y(self):
        return self.prop.y if self.prop is not None else self._at[1]


class Actor(object):
    """One dad: his body and everything that runs it. body and brain are replaced on respawn;
    the systems stay and hear of it through on_new_body()."""
    NOT_IN_SCENE = ("systems",)     # papa.scene: a scene from before there was one of them gets it too

    def __init__(self, arena, home):
        self.arena = arena
        self.home = home            # x where he spawns
        self.body = None
        self.brain = None
        self.motion = motion.Motion(arena, self)
        self.injury = injury.Injury(arena, self)
        self.mind = mind.Mind(arena, self)
        self.soul = soul.Soul(arena, self)
        self.serums = serums.Serums(arena, self)
        # what he was given, then injuries: the mind and the muscles read them in the same frame
        self.systems = (self.serums, self.injury, self.mind, self.motion, self.soul)


class Arena(object):
    # papa.scene: what he keeps for ever and what the player does now belong to no scene
    NOT_IN_SCENE = ("memory", "cursor", "cursor_v", "blind", "seen", "watch", "mode", "paused", "events", "rough")

    def __init__(self, width, height, rig_spec, level, seed=None, memory=None, pool=None):
        """pool: (width, depth) px of the tank of water in its right corner (papa.water), if it has one."""
        self._check_level(level)
        self.width, self.height = width, height
        self.rig_spec = rig_spec
        self.level = level
        self.rng = random.Random(seed)
        self.memory = memory or Memory()    # what he keeps from visit to visit (papa.memory)
        self.world = World(width, height)
        self.effects = Effects(self.world.bottom, width, rng=self.rng)
        self.now = 0.0
        self.time_scale = 1.0
        self.explosives = []
        self.events = []
        self.total_damage = 0.0     # felt, across respawns
        self.hurt_by = None         # the source of the last hit he felt (papa.mind dreads it)
        self.cut_at = {}            # Bone -> clock of the cut that made it (papa.injury)
        # what the player is doing now, for the systems (set by the Ren'Py layer)
        self.cursor = None          # (x, y) of the mouse in the room, or None when outside
        self.blind = None           # (x0, y0, x1, y1): a part of the room something on screen covers
        self.seen = None            # (left, top, right, bottom): the part of the room in view, or None: all of it
        self.watch = None           # (x, y) that he looks at in place of the cursor (papa.onlooker)
        self.cursor_v = (0.0, 0.0)  # its speed, px/s
        self.mode = None            # the id of the tool the cursor places things with, if any
        self.will = True            # he has a mind of his own; without, he only balances and gets up (set_will)
        self.paused = False         # no time passes (update does nothing)
        self.rough = True           # a soul is slammed into a new body, which hangs there for it; else it comes in softly
        self.props = props.Props(self)
        self.water = None
        self.traps = traps.Traps(self)
        self.fire = fire.Fire(self)
        self.hand = hand.Hand(self)
        self.actors = []
        self.actor = None           # the current one
        if pool is not None:
            self.water = self.effects.water = water.Water(self, *pool)
        self._held = None       # the joint nearest the player's grip on a body, or None
        self._drag = None       # the Drag pulling him by that grip, or None
        self._hold_brain = False   # the brain was told about this grab
        self._landed_at = -LAND_GAP     # clock of the last "land" event
        self.add_actor(width / 2.0)

    @property
    def tool_id(self):
        """What the player has in hand: an item's id, "punch" (a fist), a mode tool's id, else
        "grab"."""
        if self.hand.prop is not None:
            return self.hand.prop.id
        return "punch" if self.hand.fist else self.mode or "grab"

    @property
    def pressing(self):
        """The player is at it: holding something or making a fist."""
        return self.hand.fist or not self.hand.empty

    def around(self, x):
        """(left, right) of the stretch of floor that x is in: from wall to wall, or to the glass of the water tank."""
        return self.water.side(x) if self.water is not None else (self.world.bounds[0], self.world.bounds[2])

    def _room(self):
        """The systems that belong to the room, not to one of them."""
        return (self.hand, self.props, self.traps, self.fire) + ((self.water,) if self.water is not None else ())

    # --- the bodies -----------------------------------------------------------------------
    body = property(lambda self: self.actor.body)
    brain = property(lambda self: self.actor.brain)
    motion = property(lambda self: self.actor.motion)
    injury = property(lambda self: self.actor.injury)
    mind = property(lambda self: self.actor.mind)

    def add_actor(self, x):
        """One more dad standing at x; None at MAX_BODIES. The first one is the current one, and stays it."""
        if len(self.actors) >= MAX_BODIES:
            return None
        current = self.actor
        self.actor = a = Actor(self, x)
        self.actors.append(a)
        self._new_body(x)
        self.actor = current or a
        return a

    def actor_at(self, x, y):
        """The actor at (x, y) of the room, if he is near enough to be meant, or None."""
        bone, far, _t = self.nearest_bone(x, y)
        return self.actor_of(bone.body) if far <= MEANT and bone.body.connected(bone) else None

    def choose(self, actor):
        """The player wants this one: the card, the powers and the view are his until another is chosen."""
        self.actor = actor

    def free_place(self):
        """x of the first standing place with nobody near it: the middle, then by turns further to the right and left, never in the
        water. In a room too small for all of them, the one furthest from the others."""
        mid = self.width / 2.0
        left, right = self.around(mid)
        spots = [mid] + [x for i in range(1, int(mid / BODY_GAP) + 1) for x in (mid + BODY_GAP * i, mid - BODY_GAP * i)
                         if left + NEW_MARGIN <= x <= right - NEW_MARGIN]
        taken = [a.body.torso_centre()[0] for a in self.actors]
        return max(spots, key=lambda x: min([BODY_GAP * 0.8] + [abs(x - t) for t in taken]))

    def remove_actor(self, actor):
        """Take one body out of the room (never the last one)."""
        if len(self.actors) < 2:
            return
        actor.mind.note_death()
        self._drop_body(actor)
        actor.soul.forget()
        self.actors.remove(actor)
        current, self.actor = self.actor, actor
        for s in self._room():      # what the room had on him goes too
            s.on_new_body()
        self.actor = self.actors[0] if current is actor else current

    def actor_of(self, body):
        """The Actor a Body belongs to, or None (an old body)."""
        for a in self.actors:
            if a.body is body:
                return a
        return None

    def all_bones(self):
        """Every bone in the room, cut-off parts too."""
        return [b for a in self.actors for b in a.body.bones]

    def nearest_bone(self, x, y):
        """(bone, dist, t) over all bodies: Body.nearest_bone of the closest one."""
        return min((a.body.nearest_bone(x, y) for a in self.actors), key=lambda r: r[1])

    def set_rig(self, rig_spec):
        """Switch the view (another rig): every body is rebuilt, whole, where it stands. He is the same man, so what the
        player gave him stays."""
        self.rig_spec = rig_spec
        current = self.actor
        for a in self.actors:
            self.actor = a
            given = set(a.serums.active)
            self._new_body(self._clear_of_walls(a))
            a.serums.take_over(given)
        self.actor = current

    @staticmethod
    def _check_level(level):
        if level not in damage.VIOLENCE:
            raise ValueError("unknown violence level %r" % (level,))

    def _drop_body(self, actor):
        """Take the actor's body and any hold on it out of the room."""
        gone = set(actor.body.P.values())
        if self._held in gone:
            self._let_go()
            self._hold_brain = False
        for p in gone:
            self.world.remove_point(p)
        self.cut_at = {b: t for b, t in self.cut_at.items() if b.body is not actor.body}

    def _new_body(self, x):
        """Replace the current actor's body (if any) with a whole, standing one at x and a
        fresh brain."""
        actor = self.actor
        struggle = True
        if actor.body is not None:
            struggle = actor.brain.struggle_enabled
            actor.mind.note_death()     # he may have died since the last frame
            self._drop_body(actor)
        actor.body = rig.build_body(self.world, self.rig_spec, x, self.world.bottom)
        actor.brain = behaviour.Brain(actor.body)
        actor.brain.struggle_enabled = struggle   # settings, not body state
        actor.brain.will = self.will
        for s in actor.systems + self._room():
            s.on_new_body()

    def respawn(self):
        """A new, whole body for the current dad, standing at his place."""
        self._new_body(self.actor.home)
        self.emit("respawn", *self.body.torso_centre())

    def heal(self):
        """The current one mends where and as he lies, within a second or two; what is missing stays missing (papa.mending).
        One that is dead lives again, if there is enough of him for that."""
        self.actor.serums.heal()

    def renew(self):
        """A whole, standing body for the current one, right where he is. Nothing the player does: for whoever needs a fresh
        man that no respawn has counted."""
        self._new_body(self._clear_of_walls(self.actor))

    def _clear_of_walls(self, actor):
        return min(max(actor.body.torso_centre()[0], NEW_MARGIN), self.width - NEW_MARGIN)

    def set_level(self, level):
        """Switch violence level: a fresh body and no gore, bleeding or pending explosives.
        Emits "level", not "respawn": a level switch is not a death."""
        self._check_level(level)
        self.level = level
        for prop in [e.prop for e in self.explosives if e.prop is not None]:
            self.props.remove(prop)
        self.explosives = []
        current = self.actor
        for a in self.actors:
            self.actor = a
            self._new_body(a.home)
        self.actor = current
        self.effects.clear()
        self.emit("level", *self.body.torso_centre())

    def set_will(self, on):
        """Whether anybody is in there. Off: he sees, fears, says and wants nothing, hangs limp when held, and has no
        soul to leave him. He still balances and gets up, and what harms him does."""
        if on and not self.will:
            for a in self.actors:           # one that died meanwhile stays a thing: it was not him
                a.brain.empty = a.brain.state == "broken"
        self.will = on
        for a in self.actors:
            a.brain.will = on
            if not on:
                a.mind.vanish()
                a.soul.vanish()

    def take_souls(self):
        """Every soul is torn out of its body and dragged out of the room. Ask until it is True, once a frame or so:
        then nobody is in there any more (set_will)."""
        if self.will:
            for a in self.actors:
                a.soul.take()
            if any(a.soul.out or a.soul.state == "in" and not a.brain.empty for a in self.actors):
                return False
            self.set_will(False)
        return True

    def give_souls_back(self):
        """The other way: the souls taken are dragged into their bodies, or thrown in loose where the body died meanwhile."""
        taken = [a for a in self.actors if not self.will or a.soul.state in ("taken", "away")]
        self.set_will(True)
        for a in taken:
            a.soul.give_back()

    def toggle_slowmo(self):
        self.time_scale = 1.0 if self.time_scale != 1.0 else SLOWMO_SCALE

    # --- hits and events ------------------------------------------------------------------
    def emit(self, name, x, y, strength=0.0, source=None, radius=0.0):
        self.events.append(Event(name, x, y, strength, source, radius))

    def drain_events(self):
        """This frame's events, oldest first; the list starts empty again."""
        out, self.events = self.events, []
        return out

    def hit(self, bone, t, vx, vy, amount, kind, event=True, feel=True, source=None, push=True,
            touch=None):
        """One hit through damage.apply_hit at the arena's level and clock. Counts the felt damage and
        emits "hit_<kind>" (when event and feel); what comes off is papa.injury's to say. feel=False: wound
        only; push=False: he is not moved; touch: papa.flesh.Touch, where and how widely it met him."""
        actor = self.actor_of(bone.body)
        lets_in = actor.serums.lets_in(kind) if actor is not None else 0.0
        if not lets_in:
            return damage.HitResult(None)    # a bone of a body that is gone, or nothing that this does anything to
        if touch is None or touch.cuts is None:     # (what a blade has cut it was let in for already: papa.blades)
            amount *= lets_in
        if touch is not None:
            touch = touch._replace(before=touch.before * lets_in)
        felt = actor.brain.total_damage
        r = damage.apply_hit(actor.body, actor.brain, self.effects, bone, t, vx, vy,
                             amount, kind, self.level, self.now, feel=feel, push=push, touch=touch)
        self.total_damage += actor.brain.total_damage - felt
        if feel:
            self.hurt_by = source
        if event and feel:
            self.emit("hit_" + damage.effective_kind(kind, self.level),
                      bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t,
                      amount, source)
        return r

    def pierce(self, body, x0, y0, x1, y1, power, met, shape, full, out):
        """A bullet's way through a body, besides the parts it hit: his flesh and the organs on the segment.
        power(s): the damage it could do at fraction s of it, of `full` at first; met, shape, out: see papa.wounds.channel."""
        actor = next((a for a in self.actors if a.body is body), None)
        if actor is not None:
            felt = actor.brain.total_damage
            lets_in = actor.serums.lets_in("bullet")
            actor.injury.on_pierce(x0, y0, x1, y1, lambda s: power(s) * lets_in, met, shape, full, out)
            self.total_damage += actor.brain.total_damage - felt

    def blow(self, bone, t, nx, ny, speed, mass, kind, source=None, hard=1.0, sharp=0.0, share=1.0,
             touch=None):
        """A moving object met him at fraction t of bone: (nx, ny) is the unit direction it
        pushes him, speed (px/s) what they closed at, mass what stands behind the contact;
        kind, hard and sharp as in damage.blow_damage; share: how much of the blow is left for
        this bone; touch: as in hit. The physics has already moved him.
        Returns the HitResult, or None if it was too weak, or the same contact again."""
        actor = self.actor_of(bone.body)
        if actor is None:
            return None
        backing, held = actor.injury.behind(bone, t, nx, ny)
        whole = share * damage.blow_damage(speed, mass, kind, bone.name, hard, sharp, backing, held)
        amount = actor.injury.fresh_blow(bone, source, whole)
        if not amount:
            return None
        if touch is not None:
            touch = touch._replace(before=whole - amount)
        return self.hit(bone, t, nx * speed, ny * speed, amount, kind, source=source, push=False, touch=touch)

    # --- holding him (grab and throw) -----------------------------------------------------
    @property
    def held(self):
        return self._held

    @property
    def drag(self):
        """The physics.Drag by which the player holds a body, or None."""
        return self._drag

    def held_spot(self):
        """(bone, t): the spot of a body the player holds, or None."""
        drag = self._drag
        bone = drag and next((b for b in self.all_bones() if b.a is drag.a and b.b is drag.b), None)
        return (bone, drag.t) if bone else None

    def hold_bone(self, bone, t, x, y):
        """Grab a body (or a part cut off it) by the spot t (0..1) along bone: a force-limited
        spring pulls it to (x, y), so he hangs from it, swings and keeps his momentum when let
        go. The brain hears of it only when the part is still on him."""
        self.release(0.0, 0.0)
        bone.a.unplant()
        bone.b.unplant()
        self._held = bone.a if t < 0.5 else bone.b
        self._drag = Drag(bone.a, bone.b, t, x, y, sum(1.0 / p.inv_mass for p in self._hanging() if p.inv_mass))
        self.world.solvers.append(self._drag)
        self._hold_brain = bone.body.connected(bone)
        if self._hold_brain:
            self.brain.on_grab(self.now)

    def _let_go(self):
        """Forget the hold itself (not the brain's part in it)."""
        if self._drag is not None:
            self.world.solvers.remove(self._drag)
        self._drag = self._held = None

    def _hanging(self):
        """The points of the piece of a body the player holds: all of him, or a part cut off."""
        top = Body.top_of
        for a in self.actors:
            held = next((b for b in a.body.bones if self._held in (b.a, b.b)), None)
            if held is None:
                continue
            piece = top(held)
            mine = {p for b in a.body.bones if top(b) is piece for p in (b.a, b.b)}
            if piece.parent is None:        # the trunk has points that are no bone's end
                mine |= set(a.body.P.values()) - {p for b in a.body.bones if top(b) is not piece
                                                  for p in (b.a, b.b)}
            return mine
        return {self._held}

    def _check_hold(self):
        """A held part that was cut off him while held: he is no longer held."""
        p, drag = self._held, self._drag
        # a cut through the gripped bone leaves the grip between two pieces
        if drag is None:
            return
        if not any(b.a is drag.a and b.b is drag.b for b in self.all_bones()):
            self.release(0.0, 0.0)
            return
        if self._hold_brain and not any(p in (b.a, b.b) and self.body.connected(b)
                                        for b in self.body.bones):
            self._hold_brain = False
            self.brain.on_release(self.now)

    def move_hold(self, x, y):
        if self._drag is not None:
            self._drag.move(x, y)

    def release(self, vx, vy):
        """Let go of him. He keeps the momentum he has, and if the hand was moving, at
        (vx, vy) px/s, all of him leaves with at least THROW_SHARE of its speed. Capped. Nothing
        held: does nothing."""
        p = self._held
        if p is None:
            return
        points = [q for q in self._hanging() if q.inv_mass and not q.pinned]
        self._let_go()
        speed = min(math.hypot(vx, vy), THROW_MAX_SPEED)
        if speed > SET_DOWN_SPEED and points:
            n = math.hypot(vx, vy)
            ux, uy = vx / n, vy / n
            has = sum((q.velocity()[0] * ux + q.velocity()[1] * uy) / q.inv_mass for q in points)
            has /= sum(1.0 / q.inv_mass for q in points)
            more = speed * THROW_SHARE - has
            if more > 0.0:
                for q in points:
                    q.add_velocity(ux * more, uy * more)
        for q in points:
            wx, wy = q.velocity()
            speed = math.hypot(wx, wy)
            if speed > THROW_MAX_SPEED:
                q.set_velocity(wx * THROW_MAX_SPEED / speed, wy * THROW_MAX_SPEED / speed)
        if self._hold_brain:
            self._hold_brain = False
            if self._set_down(p) or not self.brain.will and self.brain.footing:
                self.brain.grabbed = False      # stood up again: nothing to go limp over
            else:
                self.brain.on_release(self.now)

    def _set_down(self, point):
        """The one just let go of was put on his feet, not dropped or thrown."""
        body = self.body
        lowest = max(p.y + p.ry for p in (point,) + tuple(
            b.b for b in body.bones if b.name.startswith("foot") and body.connected(b)))
        return (math.hypot(*point.velocity()) < SET_DOWN_SPEED and body.upright()
                and self.world.bottom - lowest < SET_DOWN_GAP)

    # --- explosives -----------------------------------------------------------------------
    def light(self, prop):
        """Start the fuse of an item that is a bomb."""
        if prop.fuse is None and prop in self.props.items:
            prop.fuse = Explosive(prop.id, prop.spec.use, self.now + prop.spec.use.fuse, prop)
            self.explosives.append(prop.fuse)
            self.emit("start", prop.x, prop.y, 0.0, prop.id)

    def detonate(self, name, blast, x, y):
        """A blast at (x, y) at the end of this frame (called between frames: of the next)."""
        self.explosives.append(Explosive(name, blast, self.now, at=(x, y)))

    def snuff(self, prop):
        """prop is leaving the room: it will not blow up."""
        self.explosives = [e for e in self.explosives if e.prop is not prop]
        prop.fuse = None

    def _explode(self, e):
        x, y = e.x, e.y
        if e.prop is not None:
            self.props.remove(e.prop)
        s = e.spec
        for p in self.world.points:
            if p.pinned and not p.planted:      # a planted foot is blown off its hold
                continue
            dx, dy = p.x - x, p.y - y
            d = math.hypot(dx, dy)
            if d >= s.radius:
                continue
            if d < 1e-6:
                dx, dy, d = 0.0, -1.0, 1.0
            f = 1.0 - d / s.radius
            p.add_velocity(dx / d * s.strength * f, dy / d * s.strength * f - BLAST_LIFT * f)
        # Every bone in reach is wounded on its own (bruise, cuts), but he feels the blast
        # once, at the nearest part still on him: damage is counted once in any rig.
        reach = []
        for bone in self.all_bones():
            d, t = seg_dist(x, y, bone.a.x, bone.a.y, bone.b.x, bone.b.y)
            d = max(0.0, d - bone.hit_width * 0.5)
            if s.at(d):
                reach.append((d, t, bone))
        felt = 0.0
        for a in self.actors:
            on_him = [r for r in reach if r[2].body is a.body and a.body.connected(r[2])]
            at = a.serums.weakened(s.at, "blast")
            if on_him:
                d, t, bone = min(on_him, key=lambda r: r[0])
                before = a.brain.total_damage
                # the wave shakes his brain wherever it met him first
                shaken = [damage.trauma(at(r[0]), "blast", damage.HEAD_BONE)
                          for r in on_him if r[2].name == damage.HEAD_BONE]
                damage.feel_hit(a.body, a.brain, self.effects, bone, t, 0.0, 0.0,
                                at(d), "blast", self.now,
                                head=(shaken[0] if shaken else 0.0, None))
                a.injury.on_wave(max([at(r[0]) for r in on_him if r[2].name in TORSO_BONES] or [0.0]))
                felt += a.brain.total_damage - before
        self.total_damage += felt
        for d, t, bone in reach:
            self.hit(bone, t, 0.0, 0.0, s.at(d), "blast",
                     feel=False, source=e.name)
        for a in self.actors:
            a.injury.on_blast(x, y, a.serums.weakened(s.at, "blast"))
        for i in range(s.splinters):        # evenly all round, each off by up to half a gap
            angle = 2.0 * math.pi * (i + self.rng.uniform(-0.5, 0.5)) / s.splinters
            ballistics.fly(self, x, y, math.cos(angle), math.sin(angle), SPLINTER, Shooter(e.name))
        self.effects.ring(x, y, s.radius, self.now)
        self.effects.sparks(x, y, BLAST_SPARKS)
        self.emit("explosion", x, y, felt, e.name, s.radius)

    def _check_landing(self):
        """One "land" event for the fastest of his points that hit the floor this frame, at
        most one per LAND_GAP (a bouncing fall is one landing)."""
        if self.now - self._landed_at < LAND_GAP:
            return
        mine = set(p for a in self.actors for p in a.body.P.values())
        hits = [(i.speed, i.point) for i in self.world.impacts
                if i.surface == "floor" and i.speed >= LAND_SPEED and i.point in mine]
        if hits:
            v, p = max(hits, key=lambda h: h[0])
            self._landed_at = self.now
            self.emit("land", p.x, p.y, v)

    # --- per frame ------------------------------------------------------------------------
    def update(self, dt):
        """One rendered frame of dt wall-clock seconds (scaled by time_scale): brains, the
        systems' before_frame, the physics steps (before each: the systems' before_step), the
        systems' after_frame, then blood, effects and explosives."""
        if self.paused:
            return
        dt *= self.time_scale
        self.now += dt
        # the room's things first: what lies on him saps the effort his muscles then read
        systems = [self.hand, self.props] + [s for a in self.actors for s in a.systems] + list(self._room()[2:])
        for a in self.actors:
            a.brain.update(self.now, dt)
        for s in systems:
            s.before_frame(dt)

        def before_step():
            for s in systems:
                s.before_step()

        self.world.advance(dt, before_step)
        for s in systems:
            s.after_frame(dt)
        self._check_landing()
        self.effects.update(dt, self.now)
        due = [e for e in self.explosives if self.now >= e.until]
        if due:
            self.explosives = [e for e in self.explosives if e not in due]
            for e in due:
                self._explode(e)
