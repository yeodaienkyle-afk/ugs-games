"""The player's hand: the cursor. It grips whatever is under it by that very spot, swings, turns
and triggers it, and hits with the bare fist when it holds nothing.

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks). The Ren'Py layer
calls, with room coordinates and (vx, vy) the cursor's speed in px/s:
    press(x, y)         left button down: grips an item, a bomb or him; on nothing it makes a fist
    move(x, y)          the cursor moved, whatever the buttons do
    release(vx, vy)     left button up: lets go; what it held keeps its momentum
    aim(True / False)   right button: the hand stays where it is and turn(dx, dy), the mouse's
                        moves, turns the held item. It keeps that angle until it is let go
    trigger(True / False)   the trigger of what is held (a key)
Event: "swing" (strength = px/s): something starts to rush through the air: the far end of an item, the fist, or what
is thrown.

What is held hangs limp from the spot gripped, a gun too, and swings by its own weight: where it
is gripped is where it turns, so the far end of a long, heavy thing hits hardest. The empty hand
hits only as a fist, with the button down; just passing over him it touches nothing.
"""
import math

from papa import ballistics, collide, flesh, skin
from papa.damage import KG, shove
from papa.items import Blast, Flame, Gun, Saw, Taser
from papa.physics import STEP, seg_dist, seg_seg

FOLLOW = 80.0               # 1/s: how closely the hand goes after the cursor, smoothly: the mouse
                            # comes in jumps, and a jerk at the grip would shake the swing
GRAB_RADIUS = 40.0          # px from the cursor to the joint picked up
GRAB_PROP_OVER = 14.0       # px: over an item, a body point further off than this loses
GRAB_JOINT = 8.0            # px: a click this near a joint takes that joint, drawn over or not
GRAB_SPOT = 8.0             # px from a bone's surface that still grabs it between its joints
GRAB_ITEM = 7.0             # px round an item that still grabs it: a knife is thin

TURN_ARM = 200.0            # px: the mouse turns an item as if it pulled a handle this long
TURN_NEAR = 20.0            # px: the handle's end this near the hand turns nothing
TURN_OVER = 0.15            # a gun is turned over once it points this much (cosine) the other way
EDGE_SPEED = 700.0          # px/s from which the hand turns the blade toward the swing

FIST_MASS, FIST_HARD = 2.6, 0.6     # what is behind the bare fist, and how hard it is
FIST_WIDTH = 20.0           # px of him it meets
FIST_SPEED = 450.0          # px/s: slower, it does not land
KNUCKLES = 11.0             # px radius
STRIKE_MAX = 3500.0         # px/s: as fast as a fist gets, however fast the mouse is
STRIKE_GAP = 0.18           # s between two blows of the bare hand
FIST_PUSH = 2.9 * KG         # what of an arm is behind the push of its fist (Walilko 2005, boxers)

RUSH_ITEM = 2400.0          # px/s from which the far end of an item rushes through the air
RUSH_HAND = 1500.0          # ... and the bare fist, and what is thrown

CHAIN_REACH = 2.0           # px from his skin that a running chain already bites
MUZZLE_BACK = 24.0          # px: a shot starts this far inside the barrel, so point blank hits


def _follow(at, speed, to):
    """(position, speed) one step on: after `to` as fast as it goes without swinging past it (a
    critically damped spring, solved exactly)."""
    gap = at - to
    push = (speed + FOLLOW * gap) * STEP
    fade = math.exp(-FOLLOW * STEP)
    return to + (gap + push) * fade, (speed - FOLLOW * push) * fade


class Hand(object):
    def __init__(self, arena):
        self.arena = arena
        self.x = self.y = None      # where it is; None: outside the room, empty
        self.to = None              # where the cursor is
        self.vx = self.vy = 0.0     # its speed, px/s
        self.grip = None            # collide.Grip on an item, or None
        self.fist = False           # the button is down on nothing
        self.aiming = False
        self._handle = (0.0, 0.0)   # while aiming: from the hand to the end the mouse pulls
        self._pulled = False        # the trigger is held
        self._ready_at = 0.0        # clock of the next shot
        self.fired_at = -1e9        # clock of its last shot (papa.mind hears it)
        self._struck_at = -1e9
        self._outside = True        # the fist is clear of him
        self._rushing = False       # the fist or the item rushes through the air

    @property
    def prop(self):
        """The item in hand, or None."""
        return self.grip.prop if self.grip is not None else None

    @property
    def empty(self):
        return self.grip is None and self.arena.held is None

    # --- the player's input ----------------------------------------------------------------
    def press(self, x, y):
        self.move(x, y)
        if self.empty:
            self.x, self.y = x, y
            self.vx = self.vy = 0.0
            self._take(x, y)
            self.fist = self.empty
            self._outside = True

    def move(self, x, y):
        self.to = (x, y)
        if self.x is None:
            self.x, self.y = x, y
        self.arena.move_hold(x, y)

    def release(self, vx, vy):
        self.fist = False
        speed = math.hypot(vx, vy)
        if not self.empty and not self.aiming and speed >= RUSH_HAND:
            self.arena.emit("swing", self.x, self.y, speed)
        self._let_go(vx, vy)

    def aim(self, on):
        """Start or stop turning the item in hand with turn()."""
        g = self.grip
        self.aiming = on and g is not None
        if self.aiming:
            self.to = (self.x, self.y)
            g.angle = g.prop.a
            c, s = math.cos(g.angle), math.sin(g.angle)
            self._handle = (c * TURN_ARM, s * TURN_ARM)

    def turn(self, dx, dy):
        """The mouse moved by (dx, dy) while aiming: the item turns as if that pulled the end of a
        handle along it."""
        if not self.aiming:
            return
        x, y = self._handle[0] + dx, self._handle[1] + dy
        n = math.hypot(x, y)
        if n > TURN_ARM:
            x, y = x * TURN_ARM / n, y * TURN_ARM / n
        self._handle = (x, y)
        if n < TURN_NEAR:
            return
        g = self.grip
        g.angle = math.atan2(y, x)
        if g.prop.spec.muzzle is not None:      # held the right way up, whichever way it points
            c = math.cos(g.angle)
            if (c < 0.0) != g.prop.flip and abs(c) > TURN_OVER:
                self.arena.props.turn_over(g)

    def trigger(self, on):
        """Pull or let go of the trigger of the item in hand."""
        prop = self.prop
        self._pulled = on and prop is not None
        if prop is None:
            return
        use = prop.spec.use
        was, prop.running = prop.running, self._pulled and isinstance(use, (Saw, Flame))
        if not self._pulled or use is None or self.arena.paused:
            return
        if prop.running and not was:
            self.arena.emit("start", *prop.muzzle, source=prop.id)
        if isinstance(use, Blast):
            self.arena.light(prop)
        elif self.arena.now >= self._ready_at:
            self._fire(prop, use)

    # --- taking and letting go ----------------------------------------------------------------
    def _take(self, x, y):
        """Grip what is at (x, y): an item by the spot clicked, or a body (cut-off parts too)
        by the very spot under the cursor. Nothing there: nothing."""
        arena = self.arena
        bone, d, t = arena.nearest_bone(x, y)
        point, gap = None, GRAB_JOINT
        for b in arena.all_bones():
            for p in (b.a, b.b):
                if math.hypot(p.x - x, p.y - y) < gap:
                    point, gap = p, math.hypot(p.x - x, p.y - y)
        if point is not None:       # by the joint itself, on a bone that has it
            if bone is None or point not in (bone.a, bone.b):
                bone = next(b for b in arena.all_bones() if point in (b.a, b.b))
            t, d = (0.0, 0.0) if point is bone.a else (1.0, 0.0)
        joint = GRAB_RADIUS + 1.0
        if bone is not None:
            joint = min(math.hypot(p.x - x, p.y - y) for p in (bone.a, bone.b))
        on_him = bone is not None and (d <= GRAB_SPOT or joint <= GRAB_RADIUS)
        prop = arena.props.prop_at(x, y) or (None if on_him and d <= 0.0 else arena.props.prop_at(x, y, GRAB_ITEM))
        if prop is not None and (not on_him or min(d, joint) > GRAB_PROP_OVER or prop.asleep is False):
            self.take_prop(prop, x, y)
        elif on_him:
            arena.hold_bone(bone, t, x, y)

    def take_prop(self, prop, x, y):
        prop.wake()
        lx, ly = prop.to_local(x, y)
        self.x, self.y = x, y
        self.to = (x, y)
        self.grip = collide.Grip(prop, lx, ly, x, y)
        self._pulled = False

    def _let_go(self, vx, vy):
        self.trigger(False)
        self.aiming = False
        if self.grip is not None:
            self.grip = None        # it flies on with the speed and spin the swing gave it
            self._outside = False
            self._struck_at = self.arena.now
        elif self.arena.held is not None:
            self.arena.release(vx, vy)
            self._outside = False
            self._struck_at = self.arena.now

    def drop(self):
        """Let go of everything, whatever the buttons say (a menu opened, a new tool)."""
        self.fist = False
        self._let_go(0.0, 0.0)

    def end(self):
        """What it holds, by the spot held, as an end to tie (papa.collide), or None."""
        if self.grip is not None:
            return collide.PropEnd(self.grip.prop, self.grip.lx, self.grip.ly)
        spot = self.arena.held_spot()
        return collide.BoneEnd(*spot) if spot is not None else None

    def pin(self):
        """Fix what it holds to the room by the spot held, and let go of it; with nothing in hand, what
        is under the cursor. On a pin: take that out. Returns "pinned", "freed" or None."""
        props, end, cursor = self.arena.props, self.end(), self.arena.cursor
        if end is None:
            return None if cursor is None else props.pin(*cursor)
        did = props.pin_end(end)
        if did == "pinned":
            self.drop()
        return did

    def forget(self, prop):
        """prop is being taken out of the room."""
        if self.prop is prop:
            self.trigger(False)
            self.grip = None
            self.aiming = False

    # --- what he sees coming (papa.mind) --------------------------------------------------------
    def tip(self):
        """The spot of the item in hand furthest from the grip, in its own coordinates: the
        muzzle of what has one."""
        g = self.grip
        if g.prop.spec.muzzle is not None:
            return g.prop.at(*g.prop.spec.muzzle)
        return g.far

    def threat(self):
        """(x, y, vx, vy) of what he should watch: the far end of the item in hand, else the
        cursor. None when the cursor is not in the room."""
        arena = self.arena
        if self.grip is None:
            return None if arena.cursor is None else arena.cursor + tuple(arena.cursor_v)
        prop, (lx, ly) = self.prop, self.tip()
        return prop.to_room(lx, ly) + prop.spot_speed(lx, ly)

    def line_of_fire(self):
        """(x0, y0, x1, y1) of what the item in hand would shoot along, or None."""
        prop = self.prop
        if prop is None or not isinstance(prop.spec.use, (Gun, Flame, Taser)):
            return None
        x, y = prop.muzzle
        reach = ballistics.RANGE if isinstance(prop.spec.use, Gun) else prop.spec.use.reach
        c, s = math.cos(prop.a), math.sin(prop.a)
        return x - c * MUZZLE_BACK, y - s * MUZZLE_BACK, x + c * reach, y + s * reach

    def trajectory(self):
        """(x0, y0, x1, y1) from the muzzle of the item in hand along its shot, as far as that
        reaches in the room whatever is in the way, or None if it shoots nothing."""
        line = self.line_of_fire()
        if line is None:
            return None
        prop = self.prop
        x0, y0, x1, y1 = line
        length = math.hypot(x1 - x0, y1 - y0)
        ux, uy = (x1 - x0) / length, (y1 - y0) / length
        far = min(length, ballistics.to_wall(self.arena, x0, y0, ux, uy))
        return prop.muzzle + (x0 + ux * far, y0 + uy * far)

    # --- arena hooks ----------------------------------------------------------------------------
    def on_new_body(self):
        self._outside = True

    def before_frame(self, dt):
        """Once per frame, before the physics steps."""
        prop = self.prop
        if prop is None:
            return
        use = prop.spec.use
        if self._pulled and getattr(use, "every", None) and self.arena.now >= self._ready_at:
            self._fire(prop, use)

    def before_step(self):
        """Before every physics step: the hand goes after the cursor, and what it holds follows."""
        if self.to is None:
            return
        x0, y0 = self.x, self.y
        left, top, right, bottom = self.arena.world.bounds
        self.x, self.vx = _follow(self.x, self.vx, min(max(self.to[0], left), right))
        self.y, self.vy = _follow(self.y, self.vy, min(max(self.to[1], top), bottom))
        g = self.grip
        if g is not None:
            g.x, g.y = self.x, self.y
            if not self.aiming and g.prop.spec.edge is not None:
                self._lead_with_the_edge()
        elif self.fist:
            self._strike(x0, y0)

    def after_frame(self, dt):
        """Once per frame, after the physics steps."""
        rushes, self._rushing = self._rushing, False
        if self.prop is not None:
            x, y, vx, vy = self.threat()
            least = RUSH_ITEM
        elif self.fist:
            x, y, vx, vy, least = self.x, self.y, self.vx, self.vy, RUSH_HAND
        else:
            return
        speed = math.hypot(vx, vy)
        self._rushing = speed >= least
        if self._rushing and not rushes:
            self.arena.emit("swing", x, y, speed)

    # --- turning -----------------------------------------------------------------------------------
    def _lead_with_the_edge(self):
        """The hand turns a blade so that its cutting side goes first."""
        g = self.grip
        prop = g.prop
        if prop.through or prop.asleep or prop.stuck is not None:
            return
        vx, vy = prop.spot_speed(*prop.at(0.85, 0.5))
        side = -1.0 if prop.flip else 1.0       # the cutting side is local +y, -y when turned over
        along = (-math.sin(prop.a) * vx + math.cos(prop.a) * vy) * side
        if along < -EDGE_SPEED:
            self.arena.props.turn_over(g)

    # --- the bare hand ------------------------------------------------------------------------------
    def _strike(self, x0, y0):
        """The hand went from (x0, y0) to where it is now: whatever it met on the way is hit."""
        arena = self.arena
        x1, y1 = self.x, self.y
        dx, dy = x1 - x0, y1 - y0
        path = math.hypot(dx, dy)
        near, way = None, skin.bar(x0, y0, x1, y1, KNUCKLES)
        for bone in arena.all_bones():
            d, t = seg_seg(bone.a.x, bone.a.y, bone.b.x, bone.b.y, x0, y0, x1, y1)
            d -= bone.hit_width * 0.5
            if near is not None and d >= near[0] or bone.body.skin.overlap(bone, (way,), now=True) is None:
                continue
            near = (d, bone, t)
        prop = None if near is not None else arena.props.prop_at(x1, y1, KNUCKLES)
        fresh, self._outside = self._outside, near is None and prop is None
        if self._outside or not fresh or path < 1e-6:
            return
        speed = min(STRIKE_MAX, math.hypot(self.vx, self.vy))
        if speed < FIST_SPEED or arena.now - self._struck_at < STRIKE_GAP:
            return
        self._struck_at = arena.now
        ux, uy = dx / path, dy / path
        if prop is not None:
            arena.props.strike(prop, x1, y1, ux * speed * 0.5, uy * speed * 0.5, speed * 0.006)
            return
        _, bone, t = near
        arena.blow(bone, t, ux, uy, speed, FIST_MASS, "blunt", source="punch", hard=FIST_HARD,
                   touch=flesh.Touch(bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t, FIST_WIDTH))
        shove(bone, t, ux * speed * FIST_PUSH, uy * speed * FIST_PUSH)

    # --- triggers -------------------------------------------------------------------------------------
    def _fire(self, prop, use):
        self._ready_at = self.arena.now + (use.every or 0.0)
        {Gun: self._shoot, Saw: self._saw, Flame: self._burn, Taser: self._zap}[type(use)](prop, use)

    def _shoot(self, prop, gun):
        arena, rng = self.arena, self.arena.rng
        fx, now = arena.effects, arena.now
        self.fired_at = now
        mx, my = prop.muzzle
        arena.emit("shot", mx, my, gun.damage * gun.pellets, prop.id)
        for k in range(gun.pellets):        # each somewhere in its own slice of the spread: shot flies as one cloud
            a = prop.a + math.radians(gun.spread) * (2.0 * (k + rng.random()) / gun.pellets - 1.0)
            ux, uy = math.cos(a), math.sin(a)
            x0, y0 = mx - ux * MUZZLE_BACK, my - uy * MUZZLE_BACK
            x1, y1, spent = ballistics.fly(arena, x0, y0, ux, uy, gun, prop)
            if not spent:
                fx.chips(x1, y1, -ux * 120.0, -uy * 120.0, 2)
                fx.sparks(x1, y1, 3)
            fx.tracer(mx, my, x1, y1, now=now)
        c, s = math.cos(prop.a), math.sin(prop.a)
        fx.muzzle(mx, my, prop.a, gun.flash, now)
        fx.drop(gun.shell, prop.x, prop.y - 6.0, -c * rng.uniform(60.0, 200.0), -rng.uniform(300.0, 480.0))
        up = -1.0 if prop.flip else 1.0         # it kicks back and its muzzle climbs
        prop.push(mx, my, -c * gun.kick + s * gun.kick * 0.25 * up, -s * gun.kick - c * gun.kick * 0.25 * up)

    def _saw(self, prop, saw):
        """The running chain bites whatever the bar is in, and shakes."""
        arena, rng = self.arena, self.arena.rng
        bar = prop.spec.edge[0]
        down = -1.0 if prop.flip else 1.0
        for bone in arena.all_bones():
            his = bone.body.skin
            spot = his.overlap(bone, prop.geometry(), first=bar)
            met = [(c[2], c[3], c[5], c[0], c[1]) for c in his.meet(bone, prop) if c[6] >= bar and c[4] <= CHAIN_REACH]
            if not met and spot is not None:        # all of the bar is in him: on along its cutting side
                met = [spot[:3] + (-math.sin(prop.a) * down, math.cos(prop.a) * down)]
            if met:
                x, y, t, nx, ny = met[0]
                arena.hit(bone, t, rng.uniform(-saw.shake, saw.shake), rng.uniform(-saw.shake, saw.shake),
                          saw.damage, "sharp", source=prop.id, touch=flesh.Touch(x, y, way=(nx, ny), grinds=True))
        x, y = prop.muzzle
        for other in list(arena.props.items):
            if other is not prop and other.contains(x, y, 6.0):
                arena.props.strike(other, x, y, rng.uniform(-saw.shake, saw.shake), 0.0, saw.damage * 0.5)

    def _burn(self, prop, flame):
        """A tongue of fire from the nozzle: burning fuel, that sticks to what it meets and to the floor (papa.fire)."""
        arena = self.arena
        x0, y0, x1, y1 = self.line_of_fire()
        n = math.hypot(x1 - x0, y1 - y0) or 1.0
        way = ((x1 - x0) / n, (y1 - y0) / n)
        for bone in arena.all_bones():
            _d, s = seg_seg(x0, y0, x1, y1, bone.a.x, bone.a.y, bone.b.x, bone.b.y)
            if bone.body.skin.within(bone, x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, flame.width * (0.3 + 0.7 * s)):
                x, y = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
                arena.hit(bone, 0.5, 0.0, 0.0, flame.damage, "burn", source=prop.id, touch=flesh.Touch(x, y, 0.0, way=way))
                arena.effects.sparks(x, y, 2)
                arena.fire.soak(bone, flame.fuel)
        for other in arena.props.items:
            if other is not prop:
                d, s = seg_dist(other.x, other.y, x0, y0, x1, y1)
                if other.contains(x0 + (x1 - x0) * s, y0 + (y1 - y0) * s, flame.width):
                    arena.props.damage(other, flame.prop_damage)
                    arena.fire.soak(other, flame.fuel)
        if y1 >= arena.world.bottom - flame.width:
            arena.fire.splash(x1, flame.fuel)

    def _zap(self, prop, taser):
        """Two darts on a wire: a small burn and seconds of jerking muscles."""
        arena = self.arena
        x0, y0, x1, y1 = self.line_of_fire()
        mx, my = prop.muzzle
        arena.emit("shot", mx, my, taser.damage, prop.id)
        for met in ballistics.line(arena, x0, y0, x1, y1, prop)[:1]:
            s, bone, t = met.s, met.what, met.t
            x1, y1 = x0 + (x1 - x0) * s, y0 + (y1 - y0) * s
            if t is not None:
                actor = arena.actor_of(bone.body)
                if not actor.serums.on("shockproof"):
                    arena.hit(bone, t, 0.0, 0.0, taser.damage, "blunt", source=prop.id)
                if bone.body.connected(bone):
                    arena.traps.shock(actor, taser.stun)
        arena.effects.sparks(x1, y1, 14)
        arena.effects.tracer(mx, my, x1, y1, arena.now)
