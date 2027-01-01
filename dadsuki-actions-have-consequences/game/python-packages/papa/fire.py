"""Fire: what burns in the room, for how long, how it spreads and what it does.

Pure simulation (no Ren'Py). arena.fire is one Fire, a system of papa.arena (see its doc for the hooks). A flamethrower does
not blow heat at him, it spits burning fuel: thickened petrol, that sticks where it lands, runs down him and burns for a
minute. So what burns here burns on something:

    fuel        thing -> s of full burning that stick to it (soak)
    own         thing -> s it burns by itself once it is alight: his clothes and what is under them, wood
    burning     thing -> how high the flames on it are, 0..1. A thing is a Bone or a Prop
    puddles     column of the floor (PUDDLE px wide) -> s the fuel there goes on burning

Flames climb: what is above a burning part catches from it soon, what is below it late, and somebody close by too. Lying on
it smothers a part that burns by itself, but fuel burns on; only water puts everything out (put_out). A burning part chars,
then what is under the skin burns away, down to the bone (papa.wounds.smoulder). All harm goes through arena.hit, so the
violence level applies.
"""
import math

from papa import damage

SOAK_MOST = 75.0            # s of fuel that stay on one part of him; more runs off
OWN = 14.0                  # s his clothes burn on one part
OWN_PROP = {"wood": 40.0}   # by what an item breaks into (items.Item.shards)
GROWS, DIES = 1.6, 5.0      # s in which the flames on a part are fully up, and down again when nothing feeds them
RUNS_DOWN = 0.02            # share of the fuel on a part that runs on to the one below it, per s
SMOTHERED = 0.45            # how high flames are where he lies on them ...
SMOTHERS = 3.0              # ... and s of its own that a part burning by itself loses there in each s: soon it is out
LOW = 26.0                  # px over the floor that still count as lying on it: an arm may be under him
LEAST = 0.02                # lower flames are out

# How it spreads: warmth that a part takes from flames beside it, per s; at 1 it is alight.
SPREAD_UP, SPREAD_DOWN = 0.75, 0.35
REACH_UP, REACH_SIDE = 95.0, 34.0       # px that flames reach over and beside a part to somebody or something else
COOLS = 0.25                # warmth lost per s
SPREAD_EVERY = 0.1          # s between two looks

BURN_EVERY = 0.4            # s between two wounds of a burning part; those of one of his sheets of flesh come together ...
CRUMBLES = 4                # ... and at every so many of them the ash falls off it: that is the costly part
BURN_DAMAGE = 3.3           # by one, at full flames
PROP_DAMAGE = 2.7
SPARKS = 0.35               # chance of some with it

PUDDLE = 16.0               # px
PUDDLE_MOST = 22.0          # s
PUDDLE_WIDE = 2             # columns to each side that a splash wets
PUDDLE_REACH = 42.0         # px its flames reach up
PUDDLE_HEATS = 1.1          # warmth per s

SMOKES = 3.0                # puffs of smoke per s off one part in full flames
FUMES_UP, FUMES_SIDE = 260.0, 55.0      # px that the hot smoke of a burning part goes up thick, and to the sides
FUMES = 0.45                # of the air there that one part in full flames spoils


def middle(thing):
    """(x, y) of a Bone or a Prop."""
    if hasattr(thing, "body"):
        return (thing.a.x + thing.b.x) / 2.0, (thing.a.y + thing.b.y) / 2.0
    return thing.x, thing.y


class Fire(object):
    def __init__(self, arena):
        self.arena = arena
        self.clear()

    def clear(self):
        self.fuel, self.own, self.burning, self.puddles = {}, {}, {}, {}
        self._warm = {}             # thing -> 0..1 of what sets it alight
        self._spread_at = 0.0
        self._smoke = 0.0

    # --- setting alight and putting out ------------------------------------------------------------
    def _burns(self, thing):
        """Whether fire does anything to it."""
        if not hasattr(thing, "body"):
            return True
        actor = self.arena.actor_of(thing.body)
        return actor is not None and bool(actor.serums.lets_in("burn"))

    def _drowned(self, thing):
        """Whether it is under water, which puts it out."""
        water = self.arena.water
        return water is not None and water.covers(*middle(thing))

    def _tinder(self, thing):
        """s it still burns by itself."""
        if thing not in self.own:
            self.own[thing] = OWN if hasattr(thing, "body") else OWN_PROP.get(thing.spec.shards, 0.0)
        return self.own[thing]

    def soak(self, thing, seconds):
        """Burning fuel for so many s lands on it."""
        if self._burns(thing) and not self._drowned(thing):
            self.fuel[thing] = min(SOAK_MOST, self.fuel.get(thing, 0.0) + seconds)
            self.light(thing)

    def light(self, thing):
        """It is alight, if there is anything on it that burns."""
        if thing not in self.burning and self._burns(thing) and not self._drowned(thing) \
                and self.fuel.get(thing, 0.0) + self._tinder(thing) > 0.0:
            self.burning[thing] = 0.15
            self._warm.pop(thing, None)

    def splash(self, x, seconds):
        """Burning fuel for so many s lands on the floor at x."""
        c = int(x / PUDDLE)
        for k in range(c - PUDDLE_WIDE, c + PUDDLE_WIDE + 1):
            if 0 <= k * PUDDLE < self.arena.width and not (self.arena.water is not None and self.arena.water.covers(k * PUDDLE, self.arena.world.bottom)):
                self.puddles[k] = min(PUDDLE_MOST, self.puddles.get(k, 0.0) + seconds / (1.0 + abs(k - c)))

    def put_out(self, body, washed=True):
        """Nothing of this body burns any more; washed: nor is there any fuel left on it."""
        for thing in [t for t in set(self.burning) | set(self.fuel) if getattr(t, "body", None) is body]:
            self._out(thing, washed)

    def renew(self, body):
        """What he wears is whole again."""
        for thing in [t for t in self.own if getattr(t, "body", None) is body and t not in self.burning]:
            del self.own[thing]

    def _out(self, thing, washed):
        for table in (self.burning, self._warm) + ((self.fuel,) if washed else ()):
            table.pop(thing, None)

    def alight(self, body):
        """The parts of this body that burn."""
        return [t for t in self.burning if getattr(t, "body", None) is body]

    def fumes(self, x, y):
        """0..1: how much of the air at (x, y) is hot smoke."""
        clean = 1.0
        for thing, heat in self.burning.items():
            tx, ty = middle(thing)
            if abs(tx - x) < FUMES_SIDE + (ty - y) * 0.15 and -30.0 < ty - y < FUMES_UP:
                clean *= 1.0 - FUMES * heat
        return 1.0 - clean

    # --- arena hooks --------------------------------------------------------------------------------
    def on_new_body(self):
        """A body was added or replaced: what was on the old one is gone with it."""
        bodies = [a.body for a in self.arena.actors]
        items = self.arena.props.items
        for table in (self.fuel, self.own, self.burning, self._warm):
            for thing in [t for t in table if (t.body not in bodies if hasattr(t, "body") else t not in items)]:
                del table[thing]

    def before_frame(self, dt):
        """Once per frame, before the physics steps."""

    def before_step(self):
        """Before every physics step."""

    def after_frame(self, dt):
        """Once per frame, after the physics steps: it feeds, spreads and wounds."""
        if self.puddles:
            self.puddles = {c: s - dt for c, s in self.puddles.items() if s > dt}
        if self.burning:
            gone = {t for t in self.burning if not self._there(t)}
            for thing in gone:
                self._out(thing, True)
                self.own.pop(thing, None)
            for thing in list(self.burning):
                self._feed(thing, dt)
            self._wounds(dt)
            self._puff(dt)
        if (self.burning or self.puddles or self._warm) and self.arena.now >= self._spread_at:
            self._spread_at = self.arena.now + SPREAD_EVERY
            self._spread(SPREAD_EVERY)

    def _there(self, thing):
        if hasattr(thing, "body"):
            return thing in thing.body.bones and self.arena.actor_of(thing.body) is not None
        return thing in self.arena.props.items

    def _pressed(self, thing):
        """Whether it lies on the floor."""
        if not hasattr(thing, "body"):
            return False
        half = thing.width * 0.5
        return min(p.y + max(p.ry, half) for p in (thing.a, thing.b)) >= self.arena.world.bottom - LOW

    def _feed(self, thing, dt):
        """Its flames for this frame: they grow while there is something to burn, and it gets less."""
        heat, fuel = self.burning[thing], self.fuel.get(thing, 0.0)
        if self._drowned(thing):
            self._out(thing, True)
            return
        pressed = self._pressed(thing)
        if fuel > 0.0:
            fuel = self.fuel[thing] = max(0.0, fuel - heat * dt)
            goal = SMOTHERED if pressed else 1.0
        elif self._tinder(thing) > 0.0:
            self.own[thing] = max(0.0, self.own[thing] - dt * (SMOTHERS if pressed else heat))
            goal = SMOTHERED * SMOTHERED if pressed else 0.8
        else:
            goal = 0.0
        heat += (goal - heat) * (1.0 - math.exp(-dt * 2.0 / (GROWS if goal > heat else DIES)))
        if heat < LEAST:
            self._out(thing, False)
            return
        self.burning[thing] = heat

    def _wounds(self, dt):
        """What burns takes harm, each sheet of him in its turn."""
        now = self.arena.now
        turns = {}                  # phase -> the number of its tick, if that is in this frame

        def tick(phase):
            if phase not in turns:
                n = math.floor(now / BURN_EVERY + phase)
                turns[phase] = n if n != math.floor((now - dt) / BURN_EVERY + phase) else None
            return turns[phase]

        for actor in self.arena.actors:
            flesh, hot = actor.body.flesh, self.alight(actor.body)
            for k, sheet in enumerate(flesh.sheets if hot else ()):
                n = tick(k / len(flesh.sheets))
                mine = [b for b in hot if flesh.sheet(b.name) is sheet] if n is not None else ()
                for bone in mine:
                    self._wound(bone, self.burning[bone])
                if mine and n % CRUMBLES == 0:
                    actor.injury.crumble(sheet)
        if tick(0.0) is not None:
            for prop in [t for t in self.burning if not hasattr(t, "body")]:
                self._wound(prop, self.burning[prop])

    def _wound(self, thing, heat):
        arena = self.arena
        x, y = middle(thing)
        if hasattr(thing, "body"):
            arena.hit(thing, 0.5, 0.0, 0.0, BURN_DAMAGE * heat, "burn", source="flamethrower")
        else:
            arena.props.damage(thing, PROP_DAMAGE * heat)
        if arena.effects.frng.random() < SPARKS * heat:
            arena.effects.sparks(x, y, 2)

    # --- how it spreads -------------------------------------------------------------------------------
    def _spread(self, dt):
        warm = {}
        bodies = {}
        for thing, heat in self.burning.items():
            if hasattr(thing, "body"):
                bodies.setdefault(thing.body, []).append((thing, heat))
        for actor in self.arena.actors:
            mine = bodies.get(actor.body, [])
            for bone, heat in mine:
                self._along(bone, heat, warm, dt)
        for thing, heat in self.burning.items():
            self._across(thing, heat, warm, dt)
        if self.puddles:
            self._from_floor(warm, dt)
        for thing in set(self._warm) | set(warm):
            if thing in self.burning:
                self._warm.pop(thing, None)
                continue
            now = self._warm.get(thing, 0.0) * (1.0 - COOLS * dt) + warm.get(thing, 0.0)
            if now >= 1.0:
                self.light(thing)
                self._warm.pop(thing, None)
            elif now < 0.01:
                self._warm.pop(thing, None)
            else:
                self._warm[thing] = now

    def _along(self, bone, heat, warm, dt):
        """To the parts that this one is joined to; fuel runs down him."""
        x, y = middle(bone)
        for other in bone.body.bones:
            if other is bone or not (other.parent is bone or bone.parent is other) or other.piece != bone.piece:
                continue
            ox, oy = middle(other)
            up = 0.5 + 0.5 * (y - oy) / (math.hypot(ox - x, oy - y) or 1.0)     # 1: right above it, 0: right below
            warm[other] = warm.get(other, 0.0) + heat * (SPREAD_DOWN + (SPREAD_UP - SPREAD_DOWN) * up) * dt
            fuel = self.fuel.get(bone, 0.0)
            if up < 0.4 and fuel > 1.0 and self._burns(other):
                runs = fuel * RUNS_DOWN * dt
                self.fuel[bone] = fuel - runs
                self.fuel[other] = min(SOAK_MOST, self.fuel.get(other, 0.0) + runs)

    def _across(self, thing, heat, warm, dt):
        """To whoever and whatever else its flames touch."""
        x, y = middle(thing)
        body = getattr(thing, "body", None)
        for actor in self.arena.actors:
            if actor.body is body:
                continue
            for bone in actor.body.bones:
                bx, by = middle(bone)
                if abs(bx - x) < REACH_SIDE + bone.width * 0.5 and -REACH_SIDE < y - by < REACH_UP:
                    warm[bone] = warm.get(bone, 0.0) + heat * SPREAD_UP * dt
        for prop in self.arena.props.items:
            if prop is not thing and abs(prop.x - x) < REACH_SIDE + prop.R * 0.7 and -prop.R - REACH_SIDE < y - prop.y < REACH_UP + prop.R:
                warm[prop] = warm.get(prop, 0.0) + heat * SPREAD_DOWN * dt

    def _from_floor(self, warm, dt):
        top = self.arena.world.bottom - PUDDLE_REACH
        for bone in self.arena.all_bones():
            if max(bone.a.y + bone.a.ry, bone.b.y + bone.b.ry) < top:
                continue
            x0, x1 = sorted((bone.a.x, bone.b.x))
            if any(c in self.puddles for c in range(int(x0 / PUDDLE), int(x1 / PUDDLE) + 1)):
                warm[bone] = warm.get(bone, 0.0) + PUDDLE_HEATS * dt
        for prop in self.arena.props.items:
            if prop.y + prop.R >= top and int(prop.x / PUDDLE) in self.puddles:
                warm[prop] = warm.get(prop, 0.0) + PUDDLE_HEATS * dt

    def _puff(self, dt):
        """Black smoke goes up from it."""
        self._smoke += SMOKES * dt * min(5.0, sum(self.burning.values()))
        rng = self.arena.effects.frng
        while self._smoke >= 1.0:
            self._smoke -= 1.0
            things = list(self.burning)
            x, y = middle(things[int(rng.random() * len(things))])
            self.arena.effects.puff(x + rng.uniform(-10.0, 10.0), y - 26.0, rng.uniform(-20.0, 20.0), rng.uniform(-150.0, -90.0),
                                    9.0, 34.0, self.arena.now, "soot")
