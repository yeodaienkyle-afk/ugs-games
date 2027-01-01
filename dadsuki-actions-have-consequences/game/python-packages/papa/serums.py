"""What the player gives one body that changes what it is or what is in it: it cannot die, grows back, does not burn ...

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks), one per Actor. SERUMS is the table: a row
more is one more of them. A lasting one is a switch: given again it is gone. They stay in him whatever happens to him, heal
too, until he gets a new body; the other view of the same man keeps them.

    use(name)       give him that one, or take a lasting one away again
    on(name)        whether a lasting one works in him now
    lets_in(kind)   how much of what a hit of this kind (papa.damage.TRAUMA) does gets into him: every hit goes through it

How he mends is papa.mending, how he grows back papa.regrow, and how his soul comes home papa.soul.
"""
import collections

from papa import wounds
from papa.mending import Mending
from papa.regrow import Regrowth

Serum = collections.namedtuple("Serum", "label lasts lets_in", defaults=(True, {}))
Serum.__doc__ = """label: on its slot; lasts: a switch, else it works once; lets_in: {kind of hit: share of it that
gets into him while this one is on}, 1 for a kind that is not there."""

TOUGH = 0.3                 # of a blow, a blade, a bullet or a blast that hard skin lets in
SERUMS = collections.OrderedDict((
    ("immortal", Serum("Immortal")),
    ("regen", Serum("Regen")),
    ("heal", Serum("Heal", False)),
    ("hard_skin", Serum("Hard skin", True, dict.fromkeys(("blunt", "sharp", "bullet", "blast", "impact"), TOUGH))),
    ("fireproof", Serum("Fireproof", True, {"burn": 0.0})),
    ("shockproof", Serum("Shockproof")),
    ("loose", Serum("Loose joints")),
    ("acid", Serum("Acid")),
    ("adrenaline", Serum("Adrenaline", False)),
))

LOOSE = 0.9                 # rad every joint gives past its range while they are loose

ACID_TICK = 0.1             # s between two bites, each of one sheet of him
ACID_EATS = 0.11            # of the thickness of a cell of flesh at his edge per s, about: 1 cm in 9 s
ACID_HARMS = 36.0           # points a second of all the harm he takes; how it hurts is papa.pain's
ACID_FUMES = 7.0            # wisps a second


class Serums(object):
    def __init__(self, arena, actor):
        self.arena, self.actor = arena, actor
        self.active = set()
        self.mending = Mending(arena, actor)
        self.regrowth = Regrowth(arena, actor)
        self._reset()

    def _reset(self):
        self._sheet = 0             # the one acid bites next
        self._since = 0.0
        self._fumes = 0.0

    def on(self, name):
        return name in self.active

    def lets_in(self, kind):
        share = 1.0
        for name in self.active:
            share *= SERUMS[name].lets_in.get(kind, 1.0)
        return share

    def weakened(self, points, kind):
        """points(px) of something that hits all of him at once, less what he does not let in."""
        share = self.lets_in(kind)
        return points if share == 1.0 else lambda d: points(d) * share

    # --- given and taken --------------------------------------------------------------------------
    def use(self, name):
        serum = SERUMS[name]
        if name == "heal":
            self.heal()
            return
        gone = name in self.active
        if serum.lasts:
            (self.active.discard if gone else self.active.add)(name)
            self._apply()
            if gone and name == "immortal":
                self.actor.injury.reckon()
        elif name == "adrenaline":
            self.actor.brain.rush(1.0)
        self.arena.emit("serum", *self.actor.body.torso_centre(), 0.0 if gone else 1.0, name)

    def heal(self):
        """He mends (papa.mending). Acid is washed off."""
        self.active.discard("acid")
        self.mending.heal()
        self.arena.fire.renew(self.actor.body)
        self.arena.emit("heal", *self.actor.body.torso_centre())

    def take_over(self, names):
        """What the same man had in his last body."""
        self.active = set(names)
        self._apply()

    def _apply(self):
        """What he has in him now, where others look for it."""
        body = self.actor.body
        self.actor.brain.deathless = self.on("immortal")
        body.loose = LOOSE if self.on("loose") else 0.0
        if self.on("fireproof"):
            self.arena.fire.put_out(body)
        if not self.on("regen"):
            self.regrowth.stop()
        if not self.on("acid"):
            for sheet in body.flesh.sheets:
                sheet.wash()

    # --- the hooks ----------------------------------------------------------------------------------
    def on_new_body(self):
        """The actor's body was just replaced: there is nothing in the new one."""
        self.active = set()
        self.mending.stop()
        self.regrowth.stop()
        self._reset()

    def before_frame(self, dt):
        """Once per frame, before the physics steps."""
        if self.on("acid"):
            self._eat(dt)
        regen = self.on("regen")
        self.mending.update(dt, regen)
        if regen:
            self.regrowth.update(dt)

    def before_step(self):
        """Before every physics step."""

    def after_frame(self, dt):
        """Once per frame, after the physics steps."""

    # --- acid -----------------------------------------------------------------------------------------
    def _eat(self, dt):
        """It eats him from his skin inward, everywhere at once."""
        actor, arena = self.actor, self.arena
        self._since += dt
        while self._since >= ACID_TICK:
            self._since -= ACID_TICK
            sheets = actor.body.flesh.sheets
            sheet = sheets[self._sheet % len(sheets)]
            self._sheet += 1
            open_now = wounds.dissolve(actor.body.flesh, sheet, ACID_EATS * ACID_TICK * len(sheets), arena.level)
            actor.injury.circulation.known(sheet, open_now)
            actor.brain.harm(ACID_HARMS * ACID_TICK)
        self._fumes += ACID_FUMES * dt
        while self._fumes >= 1.0:
            self._fumes -= 1.0
            self._fume()

    def _fume(self):
        """A wisp rises from somewhere on him."""
        body, rng = self.actor.body, self.arena.effects.frng
        mine = [b for b in body.bones if body.connected(b)]
        bone, t = mine[int(rng.random() * len(mine))], rng.random()
        self.arena.effects.puff(bone.a.x + (bone.b.x - bone.a.x) * t, bone.a.y + (bone.b.y - bone.a.y) * t - 6.0,
                                rng.uniform(-14.0, 14.0), rng.uniform(-60.0, -30.0), 5.0, 16.0, self.arena.now, "acid")
