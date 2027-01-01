"""He reads along while the console (papa.console) is open: where he looks, his face and his few lines.

The room goes on meanwhile, and so does he: this only gives him something to look at (arena.watch), a face
over his own (Brain.show) and a line to say (Mind.hold). What hurts him comes first. It runs on the wall
clock, as the typing does. His lines are papa.speech.CONSOLE: few on purpose, side work part 3 writes them again.
Pure simulation (no Ren'Py). It has its own random numbers, so a seeded arena goes on the same.
"""
import collections
import random

from papa import speech
from papa.mind import LINE_BASE, LINE_PER_CHAR

# How he takes a command (Command.feel): the face, and whether he is relieved when it is erased.
Feel = collections.namedtuple("Feel", "face relief", defaults=(True,))
FEELS = {
    "kill": Feel("scared"),
    "remove": Feel("scared"),
    "trap": Feel("scared"),
    "delete": Feel("shocked"),
    "respawn": Feel("crying"),
    "clone": Feel("shocked"),
    "heal": Feel("begging", False),
    "forgive": Feel("crying", False),
    "parole": Feel("begging", False),
}
OPENED, RELIEF, HER = "shocked", "blink", "despair"     # his face as it opens, once a threat is erased, at her name

LINES = speech.lines_of(speech.CONSOLE)        # his words: papa.speech

OPENED_TIME = 0.6           # s
RELIEF_TIME = 0.9
RAN_TIME = 0.6              # s his face stays once the line was run
HER_TIME = 8.0              # s he is quiet from reading her name
HURT_TIME = 1.0             # s after being hurt in which his face and voice are his own
LINE_GAP = 1.5              # s of silence after a line
READS_FROM = 40.0           # consciousness below which he is too dazed to read (as in papa.mind)


def reads(actor):
    """He is there, awake and clear enough to see it."""
    brain = actor.brain
    return (brain.will and brain.state not in ("ko", "broken") and not brain.empty and brain.stun <= 0.0
            and brain.consciousness >= READS_FROM)


def minds(actor):
    """...and nothing worse has hold of him just now."""
    return reads(actor) and actor.mind.since_hurt() >= HURT_TIME


class Onlooker(object):
    def __init__(self, arena, x, y):
        self.arena = arena
        self.x, self.y = x, y       # where the console is
        self.rng = random.Random()
        self.clock = 0.0            # s it has been open
        self._last = None           # the last line said
        self._forget()

    def _forget(self):
        self._key = None            # (feel, actors) of the line he has reacted to; (): it was run
        self._told = set()          # those he has spoken about
        self._her = False           # her name stands there now
        self._quiet_until = 0.0     # he read it: he says nothing until then
        self._silent_until = 0.0
        self._faces = {}            # Actor -> the face he is to show
        self._ease_at = None        # clock his face is his own again

    def readers(self):
        return [a for a in self.arena.actors if reads(a)]

    # --- what the console tells him -------------------------------------------------------
    def start(self):
        self.clock = 0.0
        self._forget()
        self.arena.watch = (self.x, self.y)
        for a in self.readers():
            a.mind.hold()
        self._show(self.readers(), OPENED, OPENED_TIME)

    def read(self, reading):
        """The line changed: a papa.console.Reading."""
        if reading.her:
            if not self._her:
                self._her, self._key = True, None
                self._quiet_until = self.clock + HER_TIME
                self._show(self.readers(), HER, HER_TIME)
                self._hush()
            return
        was_her, self._her = self._her, False
        aimed = [a for a in reading.actors if reads(a)]
        key = (reading.feel, tuple(aimed)) if aimed else None
        if key == self._key and not was_her:
            return
        was, self._key = self._key, key
        self._show(self.arena.actors, None)
        if key is not None:
            self._show(aimed, FEELS[reading.feel].face)
            if key not in self._told and self._say(aimed, reading.feel):
                self._told.add(key)
        elif was and FEELS[was[0]].relief:
            relieved = [a for a in was[1] if reads(a)]
            self._show(relieved, RELIEF, RELIEF_TIME)
            self._say(relieved, "relief")

    def ran(self):
        """The line was run: what stands there is no threat any more, so the next line is no relief."""
        self._key = ()
        if not self._her:
            self._ease_at = self.clock + RAN_TIME

    def stop(self):
        """It closed. What he is saying he goes on saying."""
        self.arena.watch = None
        self._show(self.arena.actors, None)

    # --- per frame ------------------------------------------------------------------------
    def update(self, dt):
        """dt seconds of the wall clock went by; before the arena's own frame."""
        self.clock += dt
        if self._ease_at is not None and self.clock >= self._ease_at:
            self._show(self.arena.actors, None)
        for a in self.arena.actors:
            a.brain.show(self._faces.get(a) if minds(a) else None)
        if self.clock < self._quiet_until:
            self._hush()

    def _hush(self):
        for a in self.arena.actors:
            if minds(a):
                a.mind.hold()

    def _show(self, actors, face, seconds=None):
        for a in actors:
            self._faces[a] = face
            a.brain.show(face if minds(a) else None)
        self._ease_at = None if seconds is None else self.clock + seconds

    def _say(self, actors, pool):
        """One of them says one line. True if somebody did."""
        speaker = next((a for a in actors if minds(a) and not a.injury.mute), None)
        if speaker is None or self.clock < max(self._quiet_until, self._silent_until):
            return False
        lines = LINES.get(pool + "." + speaker.mind.mood, LINES.get(pool, ()))
        fresh = [t for t in lines if t != self._last]
        if not fresh:
            return False
        text = self._last = self.rng.choice(fresh)
        seconds = LINE_BASE + LINE_PER_CHAR * len(text)
        speaker.mind.hold(text, seconds)
        self._silent_until = self.clock + seconds + LINE_GAP
        return True
