"""What his soul keeps for ever: his dread of each tool, how he died and how often, the time he
has spent here and alone, and from these how far gone he is.

He is one man, however many bodies stand in the room: arena.memory is shared by every Mind.
    memory = recall(persistent...)      # when the playground opens
    memory.live(dt)                     # every frame
    persistent... = memory.save()       # plain dicts and numbers

How far gone he is (gone) is worked out from totals that only grow, so it never falls. It decides
his stage. From the second stage on he slips back to an earlier one for a while (stage), then
returns to his own (own_stage).

Pure simulation (no Ren'Py). It has its own random numbers, so a slip never changes how a seeded
arena goes on.
"""
import collections
import math
import random

HOUR, DAY = 3600.0, 86400.0     # s

# Each source of madness adds per_root * sqrt(amount), and never more than `most`: the first deaths
# weigh far more than the later ones, and no source gets him to the end alone.
Source = collections.namedtuple("Source", "per_root most")
GROWTH = {
    "deaths": Source(1.5, 45.0),        # full at 900 deaths
    "hours": Source(4.0, 45.0),         # in the room; full at about 127
    "days": Source(1.0, 15.0),          # the game was closed; full at 225
}

# at: how far gone he is when the stage begins. slips: the stages he falls back to, for `lasts` s
# about `every` s. The notes are for 40 deaths an hour and an hour a day.
Stage = collections.namedtuple("Stage", "name at slips every lasts", defaults=((), None, None))
STAGES = (
    Stage("denial", 0.0),
    Stage("works_it_out", 7.0, ("denial",), (300.0, 900.0), (40.0, 100.0)),         # 10 deaths, 15 minutes
    Stage("habits", 18.0, ("denial", "works_it_out"), (300.0, 900.0), (40.0, 100.0)),   # 60 deaths, 1.5 hours
    Stage("cracks", 32.0, ("denial", "works_it_out", "habits"),                     # 200 deaths, 5 hours
          (240.0, 600.0), (40.0, 120.0)),
    Stage("clear", 48.0, ("denial", "works_it_out", "habits", "cracks"),            # 440 deaths, 11 hours
          (300.0, 900.0), (40.0, 100.0)),
    Stage("gone", 80.0, ("clear",), (2700.0, 7200.0), (15.0, 30.0)),                # 1960 deaths, 49 hours
)
STAGE_NAMES = tuple(s.name for s in STAGES)

TOO_MUCH = 1e12                 # no saved number is ever this big (a clock is 2e9)
UNKNOWN = "unknown"             # the cause of the deaths from before they were noted


class Memory(object):
    def __init__(self, dread=None, deaths=None, seconds=0.0, closed=0.0, away=0.0):
        self.dread = dict(dread or {})      # tool id -> 0..1
        self.deaths = dict(deaths or {})    # cause (papa.mind.Mind.note_death) -> times
        self.seconds = seconds              # in the room, all visits
        self.closed = closed                # s the game was closed, all together
        self.away = away                    # ...and just before this visit
        self.met = bool(seconds or closed or self.deaths)   # he has seen the player before
        self._rng = random.Random(self.died * 7919 + int(seconds * 1000.0))
        self._stage = self._reached()
        self._slip = None                   # the name of the stage he fell back to
        self._left = 0.0                    # s until he slips, or returns
        if self._stage.slips:
            self._left = self._rng.uniform(0.0, self._stage.every[1])

    # --- what others read -------------------------------------------------------------
    @property
    def died(self):
        """How often he died."""
        return sum(self.deaths.values())

    @property
    def gone(self):
        """How far gone he is, from 0 up."""
        amounts = {"deaths": self.died, "hours": self.seconds / HOUR, "days": self.closed / DAY}
        return sum(min(s.most, s.per_root * math.sqrt(amounts[name])) for name, s in GROWTH.items())

    @property
    def stage(self):
        """The name of the stage he acts: his own, or the one he slipped back to."""
        return self._slip or self.own_stage

    @property
    def own_stage(self):
        return self._reached().name

    def _reached(self):
        gone = self.gone
        return [s for s in STAGES if gone >= s.at][-1]

    # --- what happens to him ----------------------------------------------------------
    def die(self, cause):
        self.deaths[cause] = self.deaths.get(cause, 0) + 1

    def live(self, dt):
        """dt more seconds in the room; he slips and returns."""
        self.seconds += dt
        self._left -= dt
        was, self._stage = self._stage, self._reached()
        stage = self._stage
        if stage is was and self._left > 0.0 or not stage.slips:
            return
        if stage is was and self._slip is None:
            self._slip, self._left = self._rng.choice(stage.slips), self._rng.uniform(*stage.lasts)
        else:                               # back from a slip, or further gone than ever
            self._slip, self._left = None, self._rng.uniform(*stage.every)

    def save(self):
        """The part of it that has no place of its own among the lifetime stats."""
        return {"dread": dict(self.dread), "deaths": dict(self.deaths), "closed": self.closed}


def recall(saved, respawns, seconds, last_seen, now):
    """The Memory a visit starts with. saved: what save() gave, or None; respawns, seconds and
    last_seen: the lifetime stats; now: the wall clock, as last_seen. Anything missing or damaged
    is left out."""
    saved = saved if isinstance(saved, dict) else {}
    deaths = saved.get("deaths")
    if isinstance(deaths, dict):
        deaths = {k: int(_number(v)) for k, v in deaths.items() if isinstance(k, str) and _number(v) >= 1.0}
    else:                       # from before deaths were noted: he was brought back this often
        times = int(_number(respawns))
        deaths = {UNKNOWN: times} if times else {}
    dread = saved.get("dread")
    dread = {k: min(1.0, _number(v)) for k, v in (dread.items() if isinstance(dread, dict) else ())
             if isinstance(k, str) and _number(v)}
    seen = _number(last_seen)
    away = max(0.0, now - seen) if seen else 0.0        # a clock set back: no time at all
    return Memory(dread, deaths, _number(seconds), _number(saved.get("closed")) + away, away)


def _number(value):
    """value as a float from 0 up; 0.0 if it is no number that can be true."""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        return 0.0
    return float(value) if 0.0 < value < TOO_MUCH else 0.0
