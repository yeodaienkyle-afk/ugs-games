"""Shock: what great harm does to all of him, slowly, and what does not pass while the harm is there.

Pure simulation (no Ren'Py). Injury.shock is one Shock, new with every body. Burns over much of his skin, agony and lost
blood pull him down over the next minute: he is dazed, weak, then out. It follows from his wounds as they are, so putting
out the fire changes nothing and mending him does. Only burns can kill by it: the plasma leaves his blood through the
burnt skin. In life that takes hours, and begins from about a fifth of the skin (docs: the flesh map design, 6b).

    level       0 .. 1, where burns kill him
    goal()      where his wounds are taking it
    burnt_skin()    % of his skin burnt, however deep
    cap()       0..1: how clear his mind can be
"""
import math

SKIN_DEEP = 0.1             # burnt this deep (of papa.injury's CHARRED) the skin is gone
BURNS_FROM, BURNS_FULL = 20.0, 40.0     # % of his skin burnt that he bears, and how much more is a whole shock (no more
                                        # than that counts: he lives for half a minute even with all of it burnt)
PAIN_FROM, OF_PAIN = 70.0, 0.35     # pain (before adrenaline) he bears, and the shock of the worst there is
OF_BLOOD = 0.4              # shock of the last of his blood; what losing it does to his mind is papa.injury's
COMES, GOES = 25.0, 12.0    # s in which it is 2/3 of the way up, and down again once he is mended
ALIGHT = 7.0                # ... and up while all of him burns: he is out within some 12 s and dead in 16, before he is burnt black
DAZES, OUT = 0.25, 0.75     # his mind: unlimited .. none
SHOWS = DAZES               # from here on his card names it
MOST = 0.99                 # of what is no burn: that alone does not kill


class Shock(object):
    def __init__(self, injury):
        self.injury = injury
        self.level = 0.0

    def burnt_skin(self):
        return self.injury.skin_burnt(SKIN_DEEP)

    def _burns(self):
        return min(1.0, max(0.0, self.burnt_skin() - BURNS_FROM) / BURNS_FULL)

    def goal(self):
        injury = self.injury
        hurts = max(0.0, injury.pain.level - PAIN_FROM) / (100.0 - PAIN_FROM) if injury.actor.brain.will else 0.0
        burns, rest = self._burns(), OF_PAIN * hurts + OF_BLOOD * (1.0 - injury.blood)
        return burns + rest if burns else min(MOST, rest)

    def update(self, dt):
        """Once per frame."""
        goal = self.goal()
        comes = COMES + (ALIGHT - COMES) * self.injury.skin_alight()
        self.level += (goal - self.level) * (1.0 - math.exp(-dt / (comes if goal > self.level else GOES)))

    def mend(self, share):
        self.level *= 1.0 - share

    def cap(self):
        return max(0.0, min(1.0, (OUT - self.level) / (OUT - DAZES)))

    def fatal(self):
        return self.level >= 1.0
