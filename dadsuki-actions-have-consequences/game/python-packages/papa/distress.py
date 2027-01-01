"""What his wounds make him do: where his hands go, and what he does about it while it hurts.

It goes by the wounds he has now (injury.pain.sores(), the worst first), the fire on him, what is stuck in him, his
adrenaline and how much life is left in him; never by what did it. Two things come of that:

    nursing     a Nursing for brain.nursing: which wound each hand is on, whether it is off for a moment, and where he
                looks. It goes on whatever else he does (papa.motion.HANDS_LEFT), so he backs away or crawls holding it.
    want()      what all of him does: one of ACTS at a time, drawn again when its seconds are over, so it is never one
                loop. papa.mind weighs it against what else he wants (it is a Want like the others).

What he does depends on where he is hurt (sort_of, SUITS): a deep wound of his trunk he keeps still and curls up over, a
burn or a blow to the belly lets him find no rest, a leg he nurses and spares. What his body does without him, the jerks,
the shaking and how restless he is, is papa.throes.

ache is what he feels of his worst wound, 0..1: its level, dulled by adrenaline. While that is high he runs instead, and
does not know yet how bad it is; as it wears off he slows down, finds the wound, and goes down with it.

Pure simulation (no Ren'Py). Owned by a papa.mind.Mind; everything random uses arena.rng.
"""
import collections

from papa.breathing import GASPS

LOOK_EVERY = 0.1            # s between two looks at his wounds
DULLS = 0.5                # share of the ache that full adrenaline takes away

# ache from which ...
NOTICES = 0.14              # ... a hand goes to the wound
BOTH_HANDS = 0.4            # ... both do
ALSO = (0.3, 0.6)           # ... a second wound gets the other hand: its own ache, and its share of the worst one's
CLINGS = 0.08               # he stays with the wound he holds until another is worse by this much
SINKS = 0.55                # ... he may go down with it
STAYS_DOWN = 0.72           # ... he mostly does not try to get up again
WAILS = 0.22                # ... he speaks about it

# adrenaline
RUNS_FROM, RUNS_UNTIL = 0.45, 0.22      # he runs or backs off from the first down to the second ...
RUN_TIME = 7.0              # s, at most ...
RUN_AFTER = 1.5             # s after a hit in which it may begin ...
WALL = 130.0                # px: ... until a wall is this near

# little life left: he shivers, goes quiet and then still
FAINT_BLOOD = 0.55          # injury.blood
FAINT_MIND = 45.0           # brain.consciousness, unless it is a knock on the head
FAINT_BACK = 1.15           # x these to come round again
FAINT_SLACK = 0.45          # ... fainter than this share of FAINT_BLOOD his hands slip off it

SINK_TIME = (7.0, 14.0)     # s he stays down with it, at least
LIE_TIME = (1.5, 4.0)       # s he lies there when he has fallen, before ...
SITS_UP = 0.3               # ... he sits up over it, from this ache (with less he just gets up)
UP_TIME = (5.0, 10.0)       # s he keeps on his feet before he may go down (again)
RISE_TIME = 6.0             # s he goes on trying to get up, once he wants to; hit again he gives it up
RISES = 0.35                # chance to try it all the same with an ache over STAYS_DOWN, each SINK_TIME

# alight
RUN_ALIGHT = (1.3, 2.4)     # s he runs about before he throws himself down
SLAPS = 0.35                # chance that he beats at the fire in between ...
SLAP_TIME = (0.7, 1.2)      # ... for s

# a blade in him: s until he pulls, how likely he does then, s he goes on for, s of rest after
PULL_AFTER = (3.0, 8.0)
PULLS = {"proud": 0.9, "afraid": 0.65, "hollow": 0.3}
PULL_TIME = (1.4, 2.4)
FLINGS = 160.0              # px/s: he throws it from him

WAIL_EVERY = (5.0, 11.0)    # s between two lines about it
FADE_EVERY = (9.0, 18.0)

Hold = collections.namedtuple("Hold", "bone t prop", defaults=(None,))
Hold.__doc__ = "One hand's place: the wound at fraction t of a bone, or (prop) the handle of what is stuck there."

Nursing = collections.namedtuple("Nursing", "holds off swat look pull rock shiver", defaults=(False, False, False, None, 0.0, False))
Nursing.__doc__ = """holds: a Hold for each hand he uses, the first the worst wound. off: his hands are off it, he looks at them;
swat: they beat at it (fire); look: he looks at the first Hold; pull: the item he pulls at; rock: 0..1, how much he rocks over it;
shiver: he is cold."""

# One thing he does because it hurts. least, most: the aches it is for; weight: how often, at ache `least`; grows: ... and
# so much more for every 1 of ache above it; seconds: how long; off, look, rock: see Nursing.
Act = collections.namedtuple("Act", "intent least most weight grows seconds off look rock", defaults=(False, False, 0.0))
FEET, FLOOR = "feet", "floor"
ACTS = {
    FEET: {
        "hold": Act("hold_part", 0.0, 1.0, 3.0, -1.5, (1.4, 3.2)),
        "watch": Act("hold_part", 0.0, 1.0, 1.5, 0.0, (0.8, 1.6), look=True),
        "check": Act("hold_part", 0.15, 0.9, 1.6, 0.0, (0.8, 1.5), off=True, look=True),
        "double": Act("double_over", 0.35, 1.0, 1.0, 4.0, (1.2, 2.8)),
        "stagger": Act("stagger", 0.35, 1.0, 1.0, 3.0, (0.7, 1.5)),
        "limp": Act("limp_off", 0.2, 0.85, 1.3, 0.0, (1.2, 2.6)),
    },
    FLOOR: {
        "hold": Act(None, 0.0, 1.0, 1.6, 0.0, (1.2, 2.8)),
        "watch": Act(None, 0.0, 1.0, 1.2, 0.0, (1.0, 2.0), look=True),
        "check": Act(None, 0.0, 0.8, 1.0, 0.0, (0.8, 1.6), off=True, look=True),
        "rock": Act(None, 0.25, 1.0, 1.5, 2.0, (2.5, 5.0), rock=1.0),
        "prop": Act("prop_up", 0.0, 0.85, 1.4, 0.0, (2.0, 4.5), look=True),
        "curl": Act("huddle", 0.5, 1.0, 0.4, 1.2, (2.5, 5.0), rock=0.3),
        "writhe": Act("writhe", 0.62, 1.0, 1.0, 12.0, (2.5, 5.5)),
        "crawl": Act("crawl_away", 0.35, 0.95, 1.0, 0.0, (2.0, 4.0)),
    },
}
# How each of papa.mind.TIERS does it otherwise: ache x bears for what he lets show, and x the weight of some acts.
Manner = collections.namedtuple("Manner", "bears weights")
MANNERS = {
    "proud": Manner(0.82, {"crawl": 0.2, "limp": 0.4, "watch": 0.7, "hold": 1.5, "rock": 0.5}),      # he will not show it
    "afraid": Manner(1.0, {}),
    "hollow": Manner(0.7, {"hold": 2.0, "watch": 2.5, "stagger": 0.0, "limp": 0.0, "crawl": 0.0, "writhe": 0.6}),
}
LEGS = ("thigh", "shin", "foot")
# where he is hurt (sort_of) -> x the weight of some acts
SUITS = {
    "core": {"writhe": 0.4, "rock": 0.5, "crawl": 0.5, "curl": 2.0, "double": 1.6, "limp": 0.4},
    "gut": {"curl": 1.6, "double": 1.6, "limp": 0.3},
    "leg": {"curl": 0.3, "double": 0.5, "limp": 2.0, "stagger": 0.6},
    "arm": {"writhe": 0.6, "rock": 1.4, "limp": 0.4},
    "head": {"writhe": 0.5, "curl": 1.4, "limp": 0.3},
    "burn": {"writhe": 1.5, "curl": 0.5, "limp": 0.6},
}
SITTING, KNEELING, LYING = "sit_down", "kneel_down", "lie_down"
PROPPED, ONE_KNEE = "prop_up", "take_knee"
# how he goes down with it from his feet, and how he sits up over it from the floor: {way: how often}
SINKS_TO = {SITTING: 1.2, ONE_KNEE: 1.4, PROPPED: 0.6, KNEELING: 0.5}
LEG_SINKS_TO = {SITTING: 1.5, PROPPED: 1.0}         # nobody kneels on a hurt leg
SITS_TO = {SITTING: 1.0, PROPPED: 1.0}


def sort_of(sore):
    """Where a Sore hurts, as far as it matters for how he moves with it: "core": deep in his trunk; "gut": a blow to it."""
    name = sore.bone.name
    if sore.kind == "burn":
        return "burn"
    if name.startswith("torso"):
        return "gut" if sore.kind == "blunt" else "core"
    return "leg" if name.startswith(LEGS) else "head" if name == "head" else "arm"


class Distress(object):
    def __init__(self, arena, actor):
        self.arena = arena
        self.actor = actor
        self.reset()

    def reset(self):
        """A new body, or nobody in it: nothing hurts."""
        self.sores = []             # as of the last look
        self.ache = 0.0             # 0..1, of the worst of them
        self.wound = None           # the Sore he holds
        self.alight = []            # his burning bones
        self.blade = None           # the item stuck in him, or None
        self.faint = False
        self.running = 0            # -1/+1: the way he runs from what hurt him
        self.act = None             # (place, name) of ACTS
        self.pulling = None         # the item he pulls at
        self._look_at = self._act_until = 0.0
        self._down = None           # how he is down with it: SITTING, PROPPED, KNEELING, ONE_KNEE, LYING; None: he is not
        self._plan_until = 0.0      # until then he stays down, or up
        self._rise_until = 0.0      # until then he is on his way up, if he is not on his feet yet
        self._run_until = 0.0
        self._fire = None           # what he does about the fire: "panic", "slap", "roll" ...
        self._fire_until = 0.0      # ... until then
        self._pull_at = None        # clock of his next try at the blade
        self._pull_until = 0.0
        self._way = 1
        self._speak_at = 0.0

    # --- what he feels --------------------------------------------------------------------
    def feel(self, now):
        """Once per frame, before want() and nursing()."""
        brain, injury, body = self.actor.brain, self.actor.injury, self.actor.body
        if now >= self._look_at:
            self._look_at = now + LOOK_EVERY
            self.sores = [s for s in injury.pain.sores() if body.connected(s.bone)]
            self.alight = [b for b in self.arena.fire.alight(body) if body.connected(b)]
            self.blade = next((s.prop for s in self.arena.props.stuck if s.body is body and body.connected(s.bone)), None)
            slack = FAINT_BACK if self.faint else 1.0
            self.faint = (injury.blood < FAINT_BLOOD * slack
                          or brain.consciousness < FAINT_MIND * slack and brain.fog < 0.3 and self.ache > NOTICES)
            self._choose_wound()
        self.ache = self._ache(self.wound) if self.wound else 0.0

    def _ache(self, sore):
        return min(1.0, sore.level / 100.0) * (1.0 - DULLS * self.actor.brain.adrenaline)

    def _choose_wound(self):
        """The worst one, but he does not change hands for one that is hardly worse."""
        was, self.wound = self.wound, self.sores[0] if self.sores else None
        if was is not None and self.wound is not None:
            same = next((s for s in self.sores if s.bone is was.bone and s.kind == was.kind and abs(s.t - was.t) < 0.2), None)
            if same is not None and self.wound.level - same.level < CLINGS * 100.0:
                self.wound = same

    @property
    def sort(self):
        """The sort_of the wound he holds, or None."""
        return sort_of(self.wound) if self.wound else None

    def sore_legs(self):
        """{"L"/"R": 0..1}: how much it hurts to stand on it."""
        out = {"L": 0.0, "R": 0.0}
        for s in self.sores:
            if s.bone.name.startswith(LEGS):
                out[s.bone.name[-1]] = max(out[s.bone.name[-1]], self._ache(s))
        return out

    @property
    def lies(self):
        """He is down on the floor with it."""
        return self._down == LYING

    @property
    def hurts(self):
        """There is a wound that he minds."""
        return self.ache >= NOTICES

    # --- what his hands do ----------------------------------------------------------------
    def nursing(self):
        """The Nursing for this frame, or None: he minds no wound."""
        if self.alight:
            bone = max(self.alight, key=lambda b: (b.name.startswith("torso"), b.name))
            return Nursing((Hold(bone, 0.4), Hold(bone, 0.6)), swat=True, look=self._fire == "slap")
        if not self.hurts:
            return None
        act = ACTS[self.act[0]][self.act[1]] if self.act else None
        if self.blade is not None and self.blade.stuck is not None and not self.faint:
            wound = next((s for s in self.sores if s.bone is self.blade.stuck.bone), None)
            hold = Hold(self.blade.stuck.bone, wound.t if wound else 0.5, self.blade)
            return Nursing((hold, hold), look=True, pull=self.pulling,
                           rock=self._rocks(act))
        holds = []
        worst, second = self.wound, self._second()
        if worst.kind != "burn":            # a burn he does not touch
            holds.append(Hold(worst.bone, worst.t))
        if second is not None:
            holds.append(Hold(second.bone, second.t))
        elif holds and self._shown() >= BOTH_HANDS:
            holds *= 2
        if self.faint and self.actor.injury.blood < FAINT_BLOOD * FAINT_SLACK:
            holds = []                      # they slip off it
        if not holds:
            return Nursing((), shiver=self.faint) if self.faint else None
        return Nursing(tuple(holds), off=bool(act and act.off and not self.faint), look=bool(act and act.look),
                       rock=self._rocks(act), shiver=self.faint)

    def _rocks(self, act):
        return act.rock * (0.5 + 0.5 * self.ache) if act else 0.0

    def _second(self):
        """Another wound, elsewhere on him, bad enough for a hand of its own."""
        least, share = ALSO
        return next((s for s in self.sores if s.bone is not self.wound.bone and s.kind != "burn"
                     and self._ache(s) >= max(least, share * self.ache)), None)

    # --- what all of him does --------------------------------------------------------------
    def _manner(self):
        return MANNERS[self.actor.mind.tier]

    def _shown(self):
        """The ache he lets show."""
        return self.ache * self._manner().bears

    def want(self, now, away):
        """(intent, direction, how pressing: "fire", "run", "agony" or "ache"), or None. away: the room direction
        away from the player, 0 if he does not know."""
        actor = self.actor
        up, legs = not actor.mind.down(), actor.mind.legs_carry()
        if self.alight:
            return self._burn(now, away, up and legs)
        self._fire = None
        if self._runs(now, away, legs):
            proud = actor.mind.tier == "proud"
            return ("back_away" if proud else "flee"), self.running, "run"
        self._see_to_blade(now)
        if self.faint and (self.hurts or actor.injury.blood < FAINT_BLOOD):
            self.act, self._down = None, LYING
            return "fade", 0, "agony"
        if not self.hurts:
            if self._down:
                self._rise_until = now + RISE_TIME      # a pang on his way up does not send him down again
            self.act = self._down = None
            return None
        if self.act is None and self._down is None:         # new to him: first he takes it on his feet
            self._plan_until = max(self._plan_until, now + self._stays_up())
        self._plan(now, up, legs)
        place = FLOOR if self._down else FEET
        if self._down is None and not actor.brain.footing:
            return None                     # he is on his way up
        if self.act is None or self.act[0] != place or now >= self._act_until:
            self._draw(now, place, away)
        name = self.act[1]
        act = ACTS[place][name]
        if name in ("writhe", "curl"):
            self._down = LYING
        intent = act.intent or self._down
        if intent == "hold_part" and self.wound.kind == "burn" and self._second() is None:
            intent = "burnt"
        return intent, self._way if intent in ("stagger", "limp_off", "crawl_away") else 0, "agony" if name == "writhe" else "ache"

    def _draw(self, now, place, away):
        """The next thing he does, by how much it hurts and what he is like; not the same twice, if there is another."""
        rng, shown, more, suits = self.arena.rng, self._shown(), self._manner().weights, SUITS[self.sort]
        was = self.act[1] if self.act and self.act[0] == place else None
        names, weights = [], []
        for name, act in ACTS[place].items():
            weight = (act.weight + act.grows * (shown - act.least)) * more.get(name, 1.0) * suits.get(name, 1.0)
            if act.least <= shown <= act.most and weight > 0.0 and name != was:
                names.append(name)
                weights.append(weight)
        name = rng.choices(names, weights)[0] if names else was or "hold"
        self.act = place, name
        self._act_until = now + rng.uniform(*ACTS[place][name].seconds)
        self._way = self._free_way(away or rng.choice((-1, 1)), swap=name == "stagger" and rng.random() < 0.5)

    def _free_way(self, way, swap=False):
        """The direction, or the other one where a wall is in the way."""
        way = -way if swap else way
        return -way if self._walled(way) else way

    def _walled(self, way):
        x = self.actor.body.torso_centre()[0]
        left, right = self.arena.around(x)
        return (right - x if way > 0 else x - left) < WALL

    def _stays_up(self):
        return self.arena.rng.uniform(*UP_TIME) * (1.2 - self._shown())

    def _plan(self, now, up, legs):
        """Whether he is down with it or on his feet, each for a while."""
        rng, shown = self.arena.rng, self._shown()
        if self._down is None:
            if self.actor.brain.footing or self.actor.mind.since_hurt() < LOOK_EVERY:
                self._rise_until = 0.0
            if now < self._rise_until:
                return
            if not up or not legs and self.actor.motion.mode != "stand":       # he fell: he stays there with it
                self._down = LYING
                self._plan_until = now + rng.uniform(*LIE_TIME)
            elif now >= self._plan_until and self.act is not None:
                if shown >= SINKS and rng.random() < shown:
                    leg = self.wound.bone.name.startswith(LEGS)
                    ways = LEG_SINKS_TO if leg else SINKS_TO
                    self._down = rng.choices(list(ways), list(ways.values()))[0]
                    self._plan_until = now + rng.uniform(*SINK_TIME)
                else:
                    self._plan_until = now + self._stays_up()
        elif now >= self._plan_until:
            if self._down == LYING and shown >= SITS_UP and (shown < STAYS_DOWN or rng.random() < RISES):
                self._down = rng.choices(list(SITS_TO), list(SITS_TO.values()))[0]      # first he sits up and looks at it
                self._plan_until = now + rng.uniform(*SINK_TIME)
            elif legs and (shown < STAYS_DOWN or rng.random() < RISES):
                self._down = self.act = None
                self._rise_until = now + RISE_TIME
                self._plan_until = now + rng.uniform(*UP_TIME)
            else:
                self._plan_until = now + rng.uniform(*SINK_TIME)

    def _runs(self, now, away, legs):
        """With enough adrenaline in him he gets away first."""
        brain, mind = self.actor.brain, self.actor.mind
        if self.running:
            if (brain.adrenaline < RUNS_UNTIL or now >= self._run_until or not legs or self._walled(self.running)
                    or brain.grabbed):
                self.running = 0
                self._plan_until = now + self.arena.rng.uniform(0.5, 1.5)       # then he finds out
        elif (brain.adrenaline >= RUNS_FROM and mind.since_hurt() < RUN_AFTER and legs and mind.tier != "hollow"
              and brain.footing and now >= self._run_until):
            way = away or -self.actor.body.facing
            self._run_until = now + RUN_TIME
            if not self._walled(way):
                self.running = way
        return self.running

    def _burn(self, now, away, runs):
        """Alight: he runs about, beats at it, and throws himself down and rolls."""
        rng = self.arena.rng
        if self._fire is None:
            self._fire, self._fire_until = "panic", now + rng.uniform(*RUN_ALIGHT)
            self._way = self._free_way(away or rng.choice((-1, 1)))
        elif now >= self._fire_until and self._fire != "roll":
            if self._fire == "panic" and rng.random() < SLAPS:
                self._fire, self._fire_until = "slap", now + rng.uniform(*SLAP_TIME)
            else:
                self._fire = "roll"
        if not runs:
            self._fire = "roll"
        if self._fire == "panic" and self._walled(self._way):
            self._way = -self._way
        self._down = LYING if self._fire == "roll" else None
        self._plan_until = now + rng.uniform(1.5, 4.0)
        return {"slap": "hold_part"}.get(self._fire, self._fire), self._way if self._fire == "panic" else 0, "fire"

    # --- a blade in him -------------------------------------------------------------------
    def _see_to_blade(self, now):
        """After a while he may pull it out, once a hand is on it."""
        rng = self.arena.rng
        blade, was = self.blade, self.pulling
        if was is not None and was.stuck is None:       # out: he throws it from him
            side = 1 if was.x >= self.actor.body.torso_centre()[0] else -1
            was.push(was.x, was.y, side * FLINGS, -FLINGS * 0.5)
            self.pulling = self._pull_at = None
            return
        if blade is None or blade.stuck is None:
            self.pulling = self._pull_at = None
            return
        if self._pull_at is None:
            self._pull_at = now + rng.uniform(*PULL_AFTER)
        if was and now >= self._pull_until:
            self.pulling, self._pull_at = None, now + rng.uniform(*PULL_AFTER)
        elif not was and now >= self._pull_at and self.hurts:
            if rng.random() < PULLS[self.actor.mind.tier] and not self.arena.props.holds(self.actor):
                self.pulling, self._pull_until = blade, now + rng.uniform(*PULL_TIME)
            else:
                self._pull_at = now + rng.uniform(*PULL_AFTER)

    # --- what he says ---------------------------------------------------------------------
    def speaks(self, now):
        """The cause he speaks of just now (papa.mind.SPEECH), or None."""
        if self.alight:
            return "burning"
        if self.actor.injury.organs.air < GASPS:            # (mute while he gets none)
            return "air"
        if self.pulling:
            return "pull"
        if now < self._speak_at or not (self.faint or self._shown() >= WAILS):
            return None
        self._speak_at = now + self.arena.rng.uniform(*(FADE_EVERY if self.faint else WAIL_EVERY))
        return "fade" if self.faint else "stuck" if self.blade is not None else "wound"
