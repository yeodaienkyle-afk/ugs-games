"""How he gets better: what heal and regen (papa.serums) do to the harm in him, a bit every frame, where and as he lies.

Pure simulation (no Ren'Py). Each actor has one Mending. Both ways do the same: wounds shut from their edges, burns, bruises
and dents fade, blood, breath and wits come back, broken bones straighten and knit, blades are pushed out. Heal takes
HEAL_TIME and is over; regen goes on as long as it is in him, slower, and papa.regrow grows what is missing meanwhile. A dead
body that could live again does, and calls its soul home (papa.soul.Soul.draw_in).

What is missing (a hole, a hand) heal leaves missing: it only closes over.
"""
import math

from papa import cutting
from papa.physics import angle_correct, rel_angle, wrap

HEAL_TIME = 1.6             # s from the first closing wound to the last
REGEN_TIME = 3.0            # s in which regen mends 2/3 of what there is
KNIT_TIME = 6.0             # s in which it knits broken bones
TICK = 0.1                  # s in which every sheet of him gets one look at its skin, one after the other
STRAIGHTENS = 1.6           # rad/s at which a broken bone, or a joint that is out, goes back; more, the longer it takes
WAITS = 4.0                 # s it turns a joint he lies on; then that one goes back when it can (physics.Joint.set_range)
STRAIGHT = 0.3              # rad it may be off when its halves become one: that moves its ends by a px
PUSHED_OUT = 60.0           # px/s at which regen pushes a blade out; heal has it out in time, whatever its depth


class Mending(object):
    def __init__(self, arena, actor):
        self.arena, self.actor = arena, actor
        self.stop()

    def stop(self):
        self.left = 0.0             # s of heal still to go
        self.knitted = 0.0          # 0..1: how far his broken bones are
        self._late = 0.0            # s since they could have been whole, had they been straight
        self._owed = {}             # number of a sheet -> share of the mending its skin has not had yet
        self._sheet = 0             # the one that gets its share next
        self._since = 0.0           # s since one last had some
        self._over = False          # heal is done but for what is owed

    def heal(self):
        if not self.left:
            self.left = HEAL_TIME

    def update(self, dt, regen):
        """Once per frame. regen: it is in him."""
        if dt <= 0.0:
            return
        if self._over:
            self._close()
        if not (self.left or regen or self._late):
            return
        healing = self.left > 0.0
        if healing:
            share = min(1.0, dt / self.left)
            self.left = max(0.0, self.left - dt) if share < 1.0 else 0.0
            knits = share
        elif not regen:                 # healed, but for a bone that is still crooked
            self._knit(1.0, dt)
            return
        else:
            share = 1.0 - math.exp(-dt / REGEN_TIME)
            knits = min(1.0, dt / max(dt, KNIT_TIME * (1.0 - self.knitted)))
        actor = self.actor
        actor.injury.mend(share)
        actor.brain.mend(share)
        self._push_out(share, dt, healing)
        self._knit(knits, dt)
        self._shut(share, dt, healing)
        done = healing and not self.left
        if done:
            actor.injury.tearing.forget()
            actor.mind.on_mended()
        if (done or regen) and actor.brain.state == "broken" and actor.injury.can_live():
            self._revive()

    def _push_out(self, share, dt, healing):
        deepest = max([s.depth for s in self.arena.props.stuck if s.body is self.actor.body] or [0.0])
        if deepest > 0.0:
            self.arena.props.expel(self.actor, deepest * share if healing else PUSHED_OUT * dt)

    def _shut(self, share, dt, healing):
        sheets = self.actor.body.flesh.sheets
        for i in range(len(sheets)):
            self._owed[i] = 1.0 - (1.0 - self._owed.get(i, 0.0)) * (1.0 - share)
        if healing and share >= 1.0:
            self._over = True
            return
        self._since += dt
        while self._since >= TICK / len(sheets):
            self._since -= TICK / len(sheets)
            self._sheet = (self._sheet + 1) % len(sheets)
            sheets[self._sheet].mend(self._owed.pop(self._sheet, 0.0), healing)

    def _close(self):
        """The last of heal, a sheet a frame."""
        i, share = self._owed.popitem()
        self.actor.body.flesh.sheets[i].mend(share, True)
        self._over = bool(self._owed)

    def _knit(self, share, dt):
        """Broken bones straighten and joints that are out go back; then they are whole. Each only once it is straight: he
        may be lying on it, and a bent one would spring."""
        body, injury = self.actor.body, self.actor.injury
        breaks = [(b, cutting.far_half(body, b)) for b in body.bones if body.connected(b)]
        breaks = [(b, far) for b, far in breaks if far is not None]
        if not breaks and not injury.broken_inside:
            self.knitted = self._late = 0.0
            return
        self.knitted += (1.0 - self.knitted) * share
        ready = self.knitted >= 1.0 - 1e-6
        self._late += dt if ready else 0.0
        most, turn = math.radians(cutting.BREAK_RANGE) * (1.0 - self.knitted), STRAIGHTENS * dt * (1.0 + 2.0 * self._late)
        crooked = False
        for bone, far in breaks:
            straight = True
            for j in far.joints:
                straight = self._turn(j, -most, most, turn) and straight
                j.range = (-most, most)
            if ready and straight:
                cutting.knit(body, bone)
            elif ready:                 # what is between the break and his trunk gives way to the rest of the limb
                for j in bone.joints:
                    j.slack = math.pi
            crooked = crooked or not straight
        broken = {b for halves in breaks for b in halves}
        for bone in injury.wrenched():
            for j in bone.joints:
                if bone not in broken:
                    there = self._late > WAITS or self._turn(j, *j.range, turn)
                    j.slack = j.slack * (1.0 - share) if there else math.pi     # its way back may lead through any angle
                    crooked = crooked or not there
        if ready and not crooked:
            injury.set_bones()
            self.knitted = self._late = 0.0

    @staticmethod
    def _turn(j, lo, hi, most):
        """Bring a joint back toward lo..hi, by `most` rad at a time. Whether it is as good as there."""
        rel = rel_angle(j.a, j.b, j.c)
        if lo <= rel <= hi:
            return True
        off = min(wrap(lo - rel), wrap(hi - rel), key=abs)
        angle_correct(j.a, j.b, j.c, max(-most, min(most, off)), True)
        return abs(off) <= STRAIGHT

    def _revive(self):
        """He could live: he does. His soul has to come home first, if it is about."""
        actor = self.actor
        away = self.arena.will and actor.soul.state != "in"
        actor.injury.revive()
        actor.brain.revive(away)
        if away:
            actor.soul.draw_in()
        else:
            actor.mind.on_return()
