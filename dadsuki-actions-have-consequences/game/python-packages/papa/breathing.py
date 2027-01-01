"""How he breathes: in and out, faster when he needs more, held under water, and what is left of his air when he cannot.

Pure simulation (no Ren'Py). Injury.breathing is one Breathing, new with every body; Injury updates it every frame, after the
organs. What reaches his blood goes into organs.air, which clouds him, puts him out and kills him (Organs.cap, .death).

    able        0..1: what his lungs, ribs and windpipe can do. His strength needs that (brain.breath)
    gets        0..1: how much of the air he needs he gets: that, times what there is to breathe where his mouth is
    chest       0..1: how full of air his lungs are now; it carries him in water (papa.water) and moves his chest
    rate        breaths per minute
    caught      s for which a sharp pain still takes his breath: he gasps, holds it, and lets it go (papa.throes)
    doing       "breathes", "holds" (his breath, under water), "chokes" (nothing comes in), "still" (nobody breathes)
    water       0..1: how full of water his lungs are
    seared      0..1: how far hot smoke has swollen his windpipe shut

What takes his air: water over his mouth, hot smoke, a weight on his chest, a windpipe that is torn or swollen, lungs that
are holed, collapsed or full of water, broken ribs, a blow that winds him. One rule for all of them: below NEED of what he
needs his blood runs out of it.

Time runs faster here than in life, like his bleeding inside: with no air at all he is out after about 40 s and dead after
60. In life most are out within 2 minutes and dead within some 5 (StatPearls NBK430833).
"""
import math

from papa.body import HEAD_BONE, TORSO_BONES

NEED = 0.35                 # share of his breath he can do with ...
RUNS_OUT = 60.0             # ... and s his blood lasts without any
COMES_BACK = 10.0           # s to get his breath back

RATE, RATE_MOST = 14.0, 44.0        # breaths per minute at rest, and the most
DEPTH, DEPTH_MOST = 0.18, 0.62      # of his chest that one moves
HEAVES = 2.6                # times as far as at rest that his chest shows it
FULL_AT = 0.4               # of the way through a breath he is full, and breathes out
CAUGHT = 0.4                # of his chest, at least, that he draws in and holds at a sharp pain
REST = 0.38                 # how full his chest is when he has breathed out
QUICK = 1.5                 # 1/s: how fast he gets used to needing more or less
PANTS = 0.45                # of the way from resting to the most: from there he is heard

MOUTH = 0.32                # where along his head it is (from the neck up)
HOLDS = 0.62                # air left at which he cannot hold his breath any longer, calm ...
SCARED_HOLDS = 0.14         # ... and so much sooner in fear
WATER_IN = 20.0             # s in which his lungs fill once he breathes it in ...
WATER_SEEPS = 90.0          # ... and in which they do when nobody breathes any more
WATER_MOST = 0.85
COUGHS_UP, RUNS_OUT_OF_HIM = 9.0, 45.0      # s in which it is out again: he coughs, or he is out cold
WATER_TAKES = 1.0           # of his breath, by lungs full of it
COUGH_EVERY = 1.3           # s
GASPS = 0.75                # air left below which his first breath after none is one that is heard

FUMES_TAKE = 0.75           # of his air, by smoke that is thick
SEARS = 14.0                # s in thick hot smoke until his windpipe is as good as shut ...
SEARED_TAKES = 0.8          # ... and what that takes of his breath
SEAR_HEALS = 240.0          # s
SEAR_SHOWS = 0.12
LOAD_FROM, LOAD_MOST = 12.0, 42.0   # mass on his trunk that he still breathes under, and at which he cannot
RIB = 0.12                  # breath lost per broken rib
WINDED_TIME, WINDED = 1.5, 0.35     # s over which the breath returns that a blow took, and what is left of it before that
PANIC = 0.3                 # fear per s without air


class Breathing(object):
    def __init__(self, injury):
        self.injury, self.arena, self.actor = injury, injury.arena, injury.actor
        self.able = self.gets = 1.0
        self.water = self.seared = 0.0
        self.rate, self.depth, self.chest = RATE, DEPTH, REST
        self.doing = "breathes"
        self._phase = 0.0           # 0..1: in until FULL_AT, then out
        self._want = 0.0            # 0..1: how much more than at rest he needs
        self._cough_at = 0.0
        self.caught = 0.0

    # --- what others read ---------------------------------------------------------------------------
    def mouth(self):
        """(x, y), or None: his head is off."""
        body = self.actor.body
        head = body.bone(HEAD_BONE)
        if not body.has_head():
            return None
        return head.a.x + (head.b.x - head.a.x) * MOUTH, head.a.y + (head.b.y - head.a.y) * MOUTH

    @property
    def under(self):
        """His mouth is under water."""
        water, at = self.arena.water, self.mouth()
        return water is not None and at is not None and water.covers(*at)

    @property
    def heave(self):
        """How far his chest is out: -1..1 at rest, more when he pants."""
        return min(HEAVES, 2.0 * (self.chest - REST) / DEPTH - 1.0)

    @property
    def inhaling(self):
        return self.doing == "breathes" and self._phase < 0.4

    @property
    def mute(self):
        """He has no air to speak with."""
        return self.doing != "breathes" or self.water > 0.3

    def diagnoses(self):
        found = ((self.water >= 0.1, "Water in his lungs"), (self.seared >= SEAR_SHOWS, "Burnt windpipe"))
        return [text for true, text in found if true]

    # --- per frame ------------------------------------------------------------------------------------
    def update(self, dt):
        injury, brain, organs = self.injury, self.actor.brain, self.injury.organs
        inside = self.arena.level != "minimal"          # there nothing in him is hurt, and he only faints
        at, under = self.mouth(), self.under
        lives = brain.state != "broken" and organs.stopped is None and at is not None
        awake = lives and brain.state != "ko"
        fumes = self.arena.fire.fumes(*at) if at is not None and not under else 0.0

        winded = (1.0 - WINDED) * min(1.0, injury.winded / WINDED_TIME)
        self.able = (organs.breath() * max(0.0, 1.0 - RIB * injury.ribs) * (1.0 - winded)
                     * (1.0 - SEARED_TAKES * self.seared) * max(0.0, 1.0 - WATER_TAKES * self.water))
        load = max(0.0, self.arena.props.weight_on(self.actor, TORSO_BONES) - LOAD_FROM)
        there = 0.0 if under else (1.0 - FUMES_TAKE * fumes) * max(0.0, 1.0 - load / (LOAD_MOST - LOAD_FROM))
        self.gets = self.able * there if lives else 0.0

        was = self.doing
        if not lives:
            self.doing = "still"
        elif under and awake and organs.air > HOLDS + SCARED_HOLDS * self.actor.mind.fear and self.water < 0.1:
            self.doing = "holds"
        else:
            self.doing = "chokes" if under or self.gets < 0.08 else "breathes"

        if lives:                   # (the dead need none; mended, he starts from what was left)
            short = NEED - self.gets
            if short > 0.0:
                organs.air = max(0.0 if inside else organs.FAINTS, organs.air - short / NEED / RUNS_OUT * dt)
            else:
                organs.air = min(1.0, organs.air + dt / COMES_BACK)
            if awake and brain.will and (short > 0.0 or under):
                self.actor.mind.fear = min(1.0, self.actor.mind.fear + PANIC * dt)
        self._wet(under, awake, dt)
        if inside and lives and fumes > 0.0 and self.doing == "breathes":
            self.seared = min(1.0, self.seared + fumes * dt / SEARS)
        else:
            self.seared = max(0.0, self.seared - dt / SEAR_HEALS)
        self._move(dt)
        if self.doing == "breathes" and was in ("holds", "chokes") and awake and organs.air < GASPS:
            self._phase = 0.0
            self._heard("gasp")

    def _wet(self, under, awake, dt):
        """Water goes in, or out again."""
        if under:
            if self.doing == "chokes":
                if self.water == 0.0 and awake:
                    self._heard("gulp")
                self.water = min(WATER_MOST, self.water + dt / WATER_IN)
            elif self.doing == "still":
                self.water = min(WATER_MOST, self.water + dt / WATER_SEEPS)
        elif self.water:
            self.water = max(0.0, self.water - dt / (COUGHS_UP if awake else RUNS_OUT_OF_HIM))
        if awake and not under and (self.water > 0.0 or self.seared > SEAR_SHOWS and self.doing == "breathes"):
            if self.arena.now >= self._cough_at:
                rng = self.arena.effects.frng
                self._cough_at = self.arena.now + COUGH_EVERY * rng.uniform(0.7, 1.8) * (1.0 if self.water else 3.0)
                self._heard("cough")

    def catch(self, seconds):
        """A sharp pain: he draws his breath in and does not breathe out for so long."""
        self.caught = max(self.caught, seconds)

    def _move(self, dt):
        """His chest goes up and down."""
        brain, injury = self.actor.brain, self.injury
        self.caught = max(0.0, self.caught - dt) if self.doing == "breathes" else 0.0
        if self.caught:
            self._phase = FULL_AT       # from here he breathes out
            goal = REST + max(self.depth, CAUGHT)
        elif self.doing in ("breathes", "chokes"):
            needs = max(brain.pain / 130.0, 0.8 * self.actor.mind.fear if brain.will else 0.0, 1.6 * (1.0 - injury.organs.air),
                        1.3 * (1.0 - injury.blood), 0.9 * (1.0 - self.able))
            if brain.state == "ko":
                needs *= 0.4
            self._want += (min(1.0, needs) - self._want) * (1.0 - math.exp(-QUICK * dt))
            self.rate = RATE + (RATE_MOST - RATE) * self._want
            self.depth = DEPTH + (DEPTH_MOST - DEPTH) * self._want
            before, self._phase = self._phase, self._phase + self.rate / 60.0 * dt
            if self._phase >= 1.0:
                self._phase %= 1.0
                if before < 1.0 and self.doing == "breathes" and self._want >= PANTS and brain.state != "ko":
                    self._heard("breath", self._want)
            k = self._phase / FULL_AT if self._phase < FULL_AT else (1.0 - self._phase) / (1.0 - FULL_AT)
            goal = REST + self.depth * (0.5 - 0.5 * math.cos(math.pi * k)) * (0.35 if self.doing == "chokes" else 1.0)
        elif self.doing == "holds":
            goal = 1.0
        else:
            goal = REST * 0.8
        lungs = 1.0 - (injury.organs.harm["lung_L"] + injury.organs.harm["lung_R"]) / 2.0
        self.chest += (min(goal, 1.0) * lungs * (1.0 - self.water) - self.chest) * (1.0 - math.exp(-9.0 * dt))
        water, at = self.arena.water, self.mouth()
        if self.doing == "chokes" and water is not None and at is not None and water.covers(*at):
            if self.arena.effects.frng.random() < 7.0 * dt * (1.0 - self.water):
                self.arena.effects.bubble(*at)

    def _heard(self, name, strength=1.0):
        x, y = self.mouth()
        self.arena.emit(name, x, y, strength)
        if name == "gulp":
            for _ in range(6):
                self.arena.effects.bubble(x, y)

    def mend(self, share):
        self.water *= 1.0 - share
        self.seared *= 1.0 - share
