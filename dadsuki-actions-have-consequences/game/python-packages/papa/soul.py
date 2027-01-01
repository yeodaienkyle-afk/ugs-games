"""The soul: leaves a broken body, hunts the room for a way out, can be chained to the floor, and
is dragged back into the next body, or into its own.

One Soul per Actor, for good; it is a system of papa.arena (see its doc for the hooks). states:
    in         he is alive (or only knocked out)
    leaving    seeping out of the body (brain.state is "broken")
    free       loose in the room: an Escape decides, the Soul flies
    bound      chained to the floor (restrain()), fighting the chains
    returning  a new body stands empty (brain.empty), hung up; the floor's chains snap and the
               soul bolts, but chains shoot out of the body, catch it and slam it in. His old body that can live
               again (papa.mending) does the same from where it lies: no hanging up, and only a bump as it comes in.
               With arena.rough off a new body does so too: it stands there meanwhile
    taken      chains from beyond the room's edge have it (take()): they tear it out of a living body, or
               catch it loose, and drag it off
    away       it is out of the room; the arena makes that "in" with nobody's will (Arena.take_souls)

rage only ever rises while it is out, and has no top (1.0 = 100 %), chained or not: the higher, the faster, the more
jittery and the harder to control. It starts over with the next death.

Escape is the only place that chooses what a free soul does: it is given Senses and answers with
an Act, and never moves anything, so another chooser (a trained one, say) can take its place.

Pure simulation (no Ren'Py; playground/pg_draw_soul.rpy draws it). It has its own random numbers,
so a soul never changes how a seeded arena goes on.
Events: "soul_out", "soul_free", "soul_bump" (strength = px/s into a wall), "soul_pull" (the
yank begins), "soul_in" (strength = px/s of the slam), "soul_gone" (dragged out of the room),
"chain_shoot", "chain_latch", "chain_strain" (strength = px/s against the chain), "chain_snap".
"""
import collections
import math
import random

from papa.physics import Drag

MARGIN = 26.0               # px between the soul's middle and the room's edges
TICK = 1.0 / 60.0           # s: longest step it moves in

# --- leaving ------------------------------------------------------------------------------------
SEEP_TIME = 0.35            # s of smoke seeping from the body before the soul tears itself out
SEEP_LAST = 1.3             # s the body still smokes after that
RISE = 150.0                # px above the chest at which it is free
RISE_SPEED = (50.0, 1000.0) # px/s it starts out at, px/s^2 it gathers
RISE_MOST = 0.9             # s after which it is free wherever it got to

# --- escaping -----------------------------------------------------------------------------------
THREAT_NEAR = 130.0         # px: a cursor this close is fled from
SPOT_GAP = 150.0            # px between the places on the room's edge it may try
TIRED, RESTED = 0.12, 0.65  # energy at which it gives up for a while, and tries again
FORGET = 25.0               # s until a place it tried looks as good as new
BUMP_SPEED = 260.0          # px/s into a wall that is a blow

# --- chains -------------------------------------------------------------------------------------
CHAIN_X = (-165.0, -62.0, 62.0, 165.0)      # where they leave the floor, from the soul's x
CHAIN_LINKS = 15            # points of one chain
CHAIN_SPEED = 2400.0        # px/s they shoot at
CHAIN_STAGGER = 0.09        # s between two of them
CHAIN_REEL = 0.6            # s in which they drag it down
CHAIN_HOLD = 175.0          # px above the floor at which they hold it
CHAIN_SLACK = 24.0          # px it can still move
CHAIN_GRAVITY = 1500.0      # px/s^2
CHAIN_LIE = 4.0             # px above the floor the middle of a lying link is
CHAIN_FADE = 1.6            # s a loose chain lies there
STRAIN_SPEED = 170.0        # px/s against a taut chain that rattles it
STRAIN_GAP = 0.13           # s between two rattles

# --- rage ---------------------------------------------------------------------------------------
RAGE_TIME = 80.0            # s out of the body for every 100 %
FURY_MOST = 5.0             # rage beyond which it cannot get any faster: it is all over the room in a frame
WILD = 0.55                 # rage from which it never tires and may go for the cursor

# --- the way back -------------------------------------------------------------------------------
# Where the chains come out of the body, px from the middle of its chest: across the trunk, and down it.
BODY_CHAINS = ((-8.0, -20.0), (9.0, -6.0), (-7.0, 14.0), (8.0, 30.0))
BODY_CHAIN_SPEED = 3300.0   # px/s they shoot at
BOLT_SPEED = 1150.0         # px/s it bolts from the new body at, until the chains have it
TUG_TIME = 0.5              # s it strains against them
YANK_TIME = 0.26            # s from there into the body
RETURN_MOST = 1.6           # s: the whole way back never takes longer
HANG_LIFT = 62.0            # px the empty body is lifted by
SLAM = (260.0, 620.0)       # px/s he is knocked by a soul from right here, and from SLAM_FAR
SLAM_FAR = 600.0            # px
JOLT = 230.0                # px/s: ...and up
SOFTLY = 0.15               # share of both that he gets when it comes in softly

# --- taken out of the room ----------------------------------------------------------------------
TAKERS = (-190.0, -80.0, 30.0, 140.0)       # where the chains come in, px from the height of his chest
TAKE_FAR = 90.0             # px beyond the room's edge they come from, and it is gone at
THROW_IN = 1100.0           # px/s: thrown back in, over a dead body ...
THROW_LOOSE = 230.0         # ... until it is this many px inside the room
TAKE_LIFT = 40.0            # px they lift him by
TEAR_TIME = 1.2             # s it holds on to its body
TEAR_JERK = 0.22            # s between two jerks at it
TEAR_PULL = 150.0           # px/s he is jerked by
TEAR_THROW = 90.0           # px/s his empty body twitches by when it comes out
LET_DOWN = 165.0            # px/s the empty body is let down at: dropped from there, it would break something
LAY_DOWN = 130.0            # px/s it is laid over at, once it kneels
LET_DOWN_MOST = 5.0         # s: then he is let go, however he is
LIES = 45.0                 # px over the floor, or less: his chest lies on it
DRAG_TIME = 1.9             # s from there out of the room

Senses = collections.namedtuple("Senses", "x y now width height threat body panic energy rage")     # rage: 0..1 here
# Fly to (x, y) at speed, over by until (or on arriving, if arrive). wander: rad the course
# weaves. orbit: px of a circle flown around (x, y), 0 none.
Act = collections.namedtuple("Act", "name x y speed until arrive wander orbit",
                             defaults=(True, 0.0, 0.0))
Spot = collections.namedtuple("Spot", "x y nx ny")      # on the room's edge; n points inside


def edge_spots(width, height, gap=SPOT_GAP):
    """Places all around the room where a way out might be."""
    L, T, R, B = MARGIN, MARGIN, width - MARGIN, height - MARGIN
    across = max(1, int(round((R - L) / gap)))
    down = max(1, int(round((B - T) / gap)))
    spots = []
    for i in range(across + 1):
        x = L + (R - L) * i / across
        spots += [Spot(x, T, 0.0, 1.0), Spot(x, B, 0.0, -1.0)]
    for i in range(1, down):
        y = T + (B - T) * i / down
        spots += [Spot(L, y, 1.0, 0.0), Spot(R, y, -1.0, 0.0)]
    return spots


def _ticks(dt):
    n = max(1, int(math.ceil(dt / TICK - 1e-6)))
    return [dt / n] * n


class Escape(object):
    """What a free soul does next: tries place after place on the room's edge (it remembers
    which), rams them, feels along the walls, stops to look around, runs in circles, goes back
    to its body, and sinks when it is worn out. Anything near sends it off at once. Rage makes all
    of it faster and shorter, until it hardly stops and goes for the cursor instead of fleeing."""

    def __init__(self, width, height, rng, blind=None):
        """blind: (x0, y0, x1, y1), a part of the room the player cannot see; it does not go there."""
        self.rng = rng
        self.spots = [p for p in edge_spots(width, height)
                      if blind is None or not (blind[0] <= p.x <= blind[2] and blind[1] <= p.y <= blind[3])]
        self.tried = {}             # Spot -> clock of the last try
        self.spot = None            # the one it is busy with
        self.act = None
        self._plan = []             # makers of the acts that follow this one
        self._since_body = 0        # darts since it last went to its body

    def decide(self, s, arrived):
        """The Act for now. arrived: the current one got where it was going."""
        act = self.act
        if s.threat is not None and (act is None or act.name not in ("flee", "lash")):
            self._plan = []
            wild = s.rage > WILD and self.rng.random() < s.rage - 0.25
            self.act = self._lash(s) if wild else self._flee(s)
        elif act is None or s.now >= act.until or (arrived and act.arrive):
            if s.energy <= TIRED and s.rage < WILD and act is not None and act.name != "sag":
                self._plan = []
                self.act = self._sag(s)
            elif act is not None and act.name == "sag" and s.energy < RESTED and s.rage < WILD:
                self.act = self._sag(s)
            elif self._plan:
                self.act = self._plan.pop(0)(s)
            else:
                self.act = self._next(s)
        return self.act

    # --- choosing ---------------------------------------------------------------------------
    def _next(self, s):
        rng, r = self.rng, self.rng.random()
        was = self.act.name if self.act is not None else None
        if was not in ("look", "spin", "sag", None) and r < (0.55 - 0.25 * s.panic) * (1.0 - 0.85 * s.rage):
            return self._look(s)
        if was != "spin" and r > 0.93 - 0.12 * s.panic - 0.1 * s.rage:
            return self._spin(s)
        if self._since_body >= 4 and rng.random() < 0.4:
            return self._home(s)
        self._since_body += 1
        return self._dart(s)

    def home_first(self):
        """Its next way leads to its body."""
        self.act, self._plan = None, [self._home]

    def _home(self, s):
        self._since_body = 0
        self._plan = [self._mourn, self._look]
        return Act("body", s.body[0], s.body[1] - 20.0, 620.0, s.now + 2.0, wander=0.5)

    def _dart(self, s):
        """Off to the place that looks best: long untried, not right here, a little random."""
        rng = self.rng

        def looks(p):
            age = min(1.0, (s.now - self.tried.get(p, s.now - FORGET)) / FORGET)
            far = min(1.0, math.hypot(p.x - s.x, p.y - s.y) / 500.0)
            floor = 0.35 if p.ny < 0.0 else 0.0     # up and out, sooner than down
            return 1.4 * age + 0.5 * far - floor + 0.8 * rng.random()

        spot = self.spot = max(self.spots, key=looks)
        self.tried[spot] = s.now
        r = rng.random()
        if r < 0.35 + 0.3 * s.panic + 0.3 * s.rage:
            self._plan = [self._back, self._ram] * rng.randint(1, 2 + int(2 * s.panic + 3 * s.rage))
        elif r < 0.85:
            self._plan = [self._feel]
        else:
            self._plan = [self._look]
        return Act("dart", spot.x, spot.y, rng.uniform(780.0, 1050.0) + 420.0 * s.panic,
                   s.now + 2.2, wander=rng.uniform(0.35, 0.8))

    def _back(self, s):
        p, d = self.spot, self.rng.uniform(60.0, 125.0)
        side = self.rng.uniform(-45.0, 45.0)
        return Act("back", p.x + p.nx * d + p.ny * side, p.y + p.ny * d + p.nx * side,
                   520.0, s.now + 0.35)

    def _ram(self, s):
        p = self.spot
        return Act("ram", p.x - p.nx * 40.0, p.y - p.ny * 40.0, 1500.0, s.now + 0.22)

    def _feel(self, s):
        p, d = self.spot, self.rng.choice((-1.0, 1.0)) * self.rng.uniform(140.0, 420.0)
        x = min(max(p.x + p.ny * d, MARGIN), s.width - MARGIN)
        y = min(max(p.y + p.nx * d, MARGIN), s.height - MARGIN)
        return Act("feel", x, y, self.rng.uniform(210.0, 340.0), s.now + 1.6)

    def _look(self, s):
        return Act("look", s.x, s.y, 60.0, s.now + self.rng.uniform(0.5, 1.5 - 0.6 * s.panic) * (1.0 - 0.7 * s.rage),
                   arrive=False)

    def _spin(self, s):
        x = min(max(s.x, 130.0), s.width - 130.0)
        y = min(max(s.y, 130.0), s.height - 130.0)
        return Act("spin", x, y, 900.0, s.now + self.rng.uniform(0.7, 1.4), arrive=False,
                   orbit=self.rng.uniform(45.0, 95.0))

    def _mourn(self, s):
        """Over its body, trying to slip back in."""
        return Act("mourn", s.body[0], s.body[1], 260.0, s.now + self.rng.uniform(0.9, 1.8),
                   arrive=False, orbit=26.0)

    def _sag(self, s):
        return Act("sag", s.x + self.rng.uniform(-60.0, 60.0), min(s.y + 120.0, s.height - 90.0),
                   70.0, s.now + 0.9, arrive=False)

    def _flee(self, s):
        """Straight away from the threat, bent to the side where there is more room."""
        away = math.atan2(s.y - s.threat[1], s.x - s.threat[0])
        best = None
        for turn in (0.0, 0.5, -0.5, 1.1, -1.1, 1.7, -1.7):
            a = away + turn + self.rng.uniform(-0.2, 0.2)
            x = min(max(s.x + 340.0 * math.cos(a), MARGIN), s.width - MARGIN)
            y = min(max(s.y + 340.0 * math.sin(a), MARGIN), s.height - MARGIN)
            gain = math.hypot(x - s.threat[0], y - s.threat[1]) - 20.0 * abs(turn)
            if best is None or gain > best[0]:
                best = (gain, x, y)
        return Act("flee", best[1], best[2], 1500.0, s.now + 0.6, wander=0.3)

    def _lash(self, s):
        """Through the threat and out the other side."""
        dx, dy = s.threat[0] - s.x, s.threat[1] - s.y
        d = math.hypot(dx, dy) or 1.0
        x = min(max(s.threat[0] + dx / d * 260.0, MARGIN), s.width - MARGIN)
        y = min(max(s.threat[1] + dy / d * 260.0, MARGIN), s.height - MARGIN)
        return Act("lash", x, y, 1500.0, s.now + 0.5)


class Chain(object):
    """One chain from (ax, ay), on the floor or (body) in him: points from there to the tip. phase: shoot
    (its tip flies at the soul), held (the tip is on the soul) or loose (falls and fades)."""

    def __init__(self, ax, ay, start, body=False):
        self.ax, self.ay = ax, ay
        self.body = body            # it comes out of his body, not the floor
        self.speed = BODY_CHAIN_SPEED if body else CHAIN_SPEED
        self.start = start          # clock at which it shoots
        self.phase = "shoot"
        self.tip = (ax, ay)
        self.reach = 0.0            # px shot out so far
        self.length = 0.0           # px of chain between the floor and the soul
        self.loose_at = None
        self.points = [[ax, ay, ax, ay] for _ in range(CHAIN_LINKS)]     # x, y, last x, last y

    def alpha(self, now):
        if self.phase == "loose":
            return max(0.0, min(1.0, 2.0 * (1.0 - (now - self.loose_at) / CHAIN_FADE)))
        return 1.0

    def shoot(self, x, y, dt, now):
        """Fly at (x, y). True when it gets there."""
        if now < self.start:
            return False
        self.reach += self.speed * dt
        dx, dy = x - self.ax, y - self.ay
        d = math.hypot(dx, dy) or 1.0
        k = min(1.0, self.reach / d)
        self.tip = (self.ax + dx * k, self.ay + dy * k)
        n = CHAIN_LINKS - 1.0
        for i, p in enumerate(self.points):         # it snakes on the way
            t = i / n
            w = 15.0 * math.sin(t * 11.0 - self.reach * 0.03) * math.sin(math.pi * t)
            p[2], p[3] = p[0], p[1]
            p[0] = self.ax + dx * k * t - dy / d * w
            p[1] = self.ay + dy * k * t + dx / d * w
        return k >= 1.0

    def let_go(self, now, rng):
        self.phase, self.loose_at = "loose", now
        for i, p in enumerate(self.points):         # the free end whips away
            t = i / (CHAIN_LINKS - 1.0)
            p[2] -= rng.uniform(-5.0, 5.0) * t
            p[3] += rng.uniform(1.0, 7.0) * t

    def move(self, dt, floor):
        """Hang, swing and fall (Verlet, the floor end fixed, the tip too while held)."""
        pts, held = self.points, self.phase == "held"
        pts[0][0], pts[0][1] = self.ax, self.ay
        for p in pts[1:]:
            vx, vy = (p[0] - p[2]) * 0.985, (p[1] - p[3]) * 0.985
            p[2], p[3] = p[0], p[1]
            p[0] += vx
            p[1] += vy + CHAIN_GRAVITY * dt * dt
        if held:
            pts[-1][0], pts[-1][1] = self.tip
        link = self.length / (CHAIN_LINKS - 1.0)
        for _ in range(12):
            for i in range(CHAIN_LINKS - 1):
                a, b = pts[i], pts[i + 1]
                dx, dy = b[0] - a[0], b[1] - a[1]
                d = math.hypot(dx, dy)
                if d <= link or d < 1e-6:
                    continue
                fixed_a, fixed_b = i == 0, held and i == CHAIN_LINKS - 2
                if fixed_a and fixed_b:
                    continue
                k = (d - link) / d * (1.0 if fixed_a or fixed_b else 0.5)
                if not fixed_a:
                    a[0] += dx * k
                    a[1] += dy * k
                if not fixed_b:
                    b[0] -= dx * k
                    b[1] -= dy * k
        for p in pts[1:]:
            if p[1] > floor - CHAIN_LIE:
                p[1] = floor - CHAIN_LIE
                p[2] = p[0] - (p[0] - p[2]) * 0.4       # it drags on the floor


class Soul(object):
    def __init__(self, arena, actor):
        self.arena = arena
        self.actor = actor
        self.state = "in"
        self.since = 0.0            # clock at which this state began
        self.x = self.y = 0.0
        self.vx = self.vy = 0.0
        self.last = (0.0, 0.0)      # where it was a frame ago
        self.gaze = (0.0, 0.0)      # unit-ish vector it looks along
        self.panic = 0.0            # 0..1
        self.energy = 1.0           # 0..1
        self.rage = 0.0             # 0.. without end, 1.0 = 100 %
        self.chains = []
        self.escape = None
        self.act = None             # the Act it is on, while free
        self._rng = None
        self._look_at, self._look_until = (0.0, 0.0), 0.0
        self._hang = None           # Drag holding up the empty body
        self._broke_at = -1e9       # clock at which he broke
        self._from = (0.0, 0.0)     # where the yank began
        self._caught_at = None      # clock at which the last of the body's chains caught it
        self._yank_at = None        # clock at which the yank began
        self._softly = False        # it comes in without hanging him up and slamming him: he is left as he is
        self._hold = (0.0, 0.0)     # where the chains hold it
        self._bound_at = None       # clock at which the last chain latched
        self._lunge, self._lunge_until, self._thrash_until = (0.0, 0.0), 0.0, 0.0
        self._rattled = self._bumped = -1e9
        self._phase = 0.0           # of the weaving of its course
        self._side = 1.0            # the side of the room it is taken off by: -1 left, +1 right
        self._torn_at = None        # clock at which it was torn out, or caught loose

    # --- what the rest of the game asks and tells -------------------------------------------
    @property
    def out(self):
        """It is in the room, outside its body or on its way out."""
        return self.state not in ("in", "away")

    @property
    def can_restrain(self):
        return self.state == "free"

    @property
    def shown(self):
        """0..1: how much of the soul itself is there (leaving: it only seeps at first)."""
        if not self.out:
            return 0.0
        if self.state == "taken" and self._torn_at is None:
            return 0.0 if self._caught_at is None else 0.55 * min(1.0, (self.arena.now - self._caught_at) / TEAR_TIME)
        if self.state != "leaving":
            return 1.0
        return min(1.0, max(0.0, (self.arena.now - self.since - 0.5 * SEEP_TIME) / 0.35))

    @property
    def fury(self):
        """The rage it can act out."""
        return min(self.rage, FURY_MOST)

    def seeps(self):
        """[(x, y, strength 0..1)]: where smoke leaves the body now."""
        t = self.arena.now - self._broke_at
        k = min(1.0, t / 0.25) * (1.0 - max(0.0, t - SEEP_TIME) / SEEP_LAST)
        if k <= 0.0 or self.state not in ("leaving", "free", "taken"):
            return []
        body = self.actor.body
        return [((b.a.x + b.b.x) / 2.0, (b.a.y + b.b.y) / 2.0, k) for b in body.bones
                if body.connected(b) and not b.name.startswith("foot")]

    def restrain(self):
        """Chains shoot out of the floor and pull it down. False if it is not free."""
        if not self.can_restrain:
            return False
        arena = self.arena
        self._enter("bound")
        floor = arena.world.bottom
        middle = min(max(self.x, 210.0), arena.width - 210.0)
        self._hold = (middle, floor - CHAIN_HOLD)
        self._bound_at = None
        self.panic = 1.0
        order = list(range(len(CHAIN_X)))
        self._rng.shuffle(order)
        for i, dx in enumerate(CHAIN_X):
            self.chains.append(Chain(middle + dx + self._rng.uniform(-14.0, 14.0), floor - CHAIN_LIE,
                                     arena.now + CHAIN_STAGGER * order[i]))
        arena.emit("chain_shoot", middle, floor)
        return True

    def let_go(self):
        """Take the chains off. False if there are none on it."""
        if self.state != "bound":
            return False
        self._drop_chains()
        self._set_free()
        self.vy = -700.0
        return True

    def take(self):
        """Chains from beyond the room's edge catch it and drag it off, out of his body if it is in there. Nothing if
        they are at it already, if it is just being slammed in, or if the body is hollow."""
        if self.state not in ("in", "leaving", "free", "bound") or self.state == "in" and self.actor.brain.empty:
            return
        inside = self.state in ("in", "leaving")
        self._wake()
        self._drop_chains()
        self._enter("taken")
        self._caught_at = self._torn_at = None
        if inside:
            self.x, self.y = self.last = self._chest()
            self.vx = self.vy = 0.0
            self.panic, self.energy, self.rage = 1.0, 1.0, 0.0
            self._hang_up(TAKE_LIFT)
            self.actor.brain.show("scared")
        else:
            self._torn_at = self.arena.now
        self._side = 1.0 if self.x < self.arena.width / 2.0 else -1.0        # the long way
        edge, bottom = self._beyond(), self.arena.world.bottom
        for i, dy in enumerate(TAKERS):
            self.chains.append(Chain(edge, min(max(self.y + dy, 30.0), bottom - 30.0),
                                     self.arena.now + CHAIN_STAGGER * i))
        self.arena.emit("chain_shoot", min(max(edge, 0.0), self.arena.width), self.y)

    def give_back(self):
        """It comes back from where it was taken, into its body; if it had not come out yet, it is let go of. If the body
        died meanwhile there is nothing to go into: it is thrown in, and is loose until the next one stands there."""
        if self.state == "taken" and self._torn_at is None:
            self._unhang()
            self._drop_chains()
            self._enter("in")
            self.actor.brain.show(None)
            return
        if self.state in ("in", "away"):
            self._wake()
            self.x, self.y = self._beyond(), self._chest()[1] - HANG_LIFT
            self.vx = self.vy = self.rage = 0.0
        if self.actor.brain.state == "broken":
            self._throw_in()
            return
        self.x = min(max(self.x, MARGIN), self.arena.width - MARGIN)
        self.last = (self.x, self.y)
        self._call_back()

    def _throw_in(self):
        """By the chains it was taken with, from beyond the room's edge."""
        self._drop_chains()
        self._enter("thrown")
        self.last = (self.x, self.y)
        self.panic = 1.0
        self._new_escape()
        now, edge, bottom = self.arena.now, self._beyond(), self.arena.world.bottom
        for dy in TAKERS:
            c = Chain(edge, min(max(self.y + dy, 30.0), bottom - 30.0), now)
            c.phase, c.tip = "held", (self.x, self.y)
            self.chains.append(c)
        self.arena.emit("chain_shoot", min(max(edge, 0.0), self.arena.width), self.y)

    def _beyond(self):
        """x of the place outside the room it is dragged to."""
        return self.arena.width + TAKE_FAR if self._side > 0.0 else -TAKE_FAR

    def _wake(self):
        if self._rng is None:
            self._rng = random.Random(len(self.arena.actors) * 7919 + int(self.arena.now * 1000.0))

    def forget(self):
        """Its actor leaves the room."""
        self._unhang()

    def vanish(self):
        """There is none (papa.arena.Arena.set_will). A body that is being let down still is."""
        if self._torn_at is None:
            self._unhang()
        self.chains = []
        self.state = "in"
        self._keep_feet(False)
        self.actor.brain.empty = False

    def on_new_body(self):
        """A new body stands there: a soul that is out gets dragged into it."""
        self._unhang()
        if self.out:
            self._call_back()

    def _keep_feet(self, on):
        """Whether his empty body stands by itself, as one without a will does."""
        brain = self.actor.brain
        brain.stands, brain.will = on, self.arena.will and not on

    def _call_back(self, revived=False):
        """Chains shoot out of the empty body for it. revived: that is his old one, which lies there limp. A new one is
        hung up and slammed, or softly it stands there and waits."""
        softly = revived or not self.arena.rough
        self._unhang()
        self.chains = [c for c in self.chains if not c.body]
        self._drop_chains()
        self._enter("returning")
        self._caught_at = self._yank_at = None
        self._softly = softly
        self.panic = 1.0
        self.actor.brain.empty = True
        self._keep_feet(softly and not revived)
        x, y = self._chest()
        if not softly:
            self._hang_up(HANG_LIFT)
        for i, (rx, ry) in enumerate(self._roots()):
            self.chains.append(Chain(rx, ry, self.arena.now + 0.12 + 0.04 * i, body=True))
        self.arena.emit("chain_shoot", x, y)

    def draw_in(self):
        """His body can live again and wants it back, wherever it is. False if it is not in the room, or on its way
        into him already; brain.empty until it is there."""
        if self.state not in ("leaving", "free", "bound", "thrown"):
            return False
        self._call_back(revived=True)
        return True

    # --- per frame ------------------------------------------------------------------------
    def before_frame(self, dt):
        """Before the physics steps: did he break?"""
        if self.state == "returning" and self.actor.brain.state == "broken":
            self._unhang()              # there is nothing to go into any more
            self._keep_feet(False)
            for c in self.chains:
                if c.body and c.phase != "loose":
                    c.let_go(self.arena.now, self._rng)
            self._set_free()
            return
        if self.state == "in" and self.actor.brain.state == "broken" and self.arena.will and not self.actor.brain.empty:
            self._wake()
            self._new_escape()
            self._enter("leaving")
            self.x, self.y = self.last = self._chest()
            self.vx = self.vy = 0.0
            self.panic, self.energy, self.rage = 0.0, 1.0, 0.0
            self._broke_at = self.arena.now
            self.arena.emit("soul_out", self.x, self.y)

    def before_step(self):
        """Before every physics step."""

    def after_frame(self, dt):
        now = self.arena.now
        self.last = (self.x, self.y)
        if self.out:
            if dt > 0.0:
                self.rage += dt / RAGE_TIME
                for step in _ticks(dt):
                    if self.out:                # it may get in halfway through a long frame
                        STEPS[self.state](self, step)
                self._look(now, dt)
        if self._hang is not None and self._torn_at is not None:
            self._let_down(dt)
        floor = self.arena.world.bottom
        for c in self.chains:
            if c.phase != "shoot":
                for step in _ticks(dt):
                    c.move(step, floor)
        self.chains = [c for c in self.chains if c.phase != "loose" or now - c.loose_at < CHAIN_FADE]

    def _enter(self, state):
        self.state, self.since = state, self.arena.now

    def _chest(self):
        b = self.actor.body.bone("torso_upper")
        return (b.a.x + b.b.x) / 2.0, (b.a.y + b.b.y) / 2.0

    def _steer(self, wx, wy, rate, dt):
        """Bring its speed toward (wx, wy), then move; the room's edges stop it."""
        k = 1.0 - math.exp(-rate * dt)
        self.vx += (wx - self.vx) * k
        self.vy += (wy - self.vy) * k
        self.x += self.vx * dt
        self.y += self.vy * dt
        L, T, R, B = MARGIN, MARGIN, self.arena.width - MARGIN, self.arena.world.bottom - MARGIN
        hit = 0.0
        if self.x < L or self.x > R:
            hit = max(hit, abs(self.vx))
            self.x, self.vx = min(max(self.x, L), R), -0.35 * self.vx
        if self.y < T or self.y > B:
            hit = max(hit, abs(self.vy))
            self.y, self.vy = min(max(self.y, T), B), -0.35 * self.vy
        if hit >= BUMP_SPEED and self.arena.now - self._bumped > 0.12:
            self._bumped = self.arena.now
            self.panic = min(1.0, self.panic + 0.06)
            self.arena.emit("soul_bump", self.x, self.y, hit)

    # --- the states -----------------------------------------------------------------------
    def _leaving(self, dt):
        """It gathers in the chest, tears itself out, faster and faster, and is off."""
        t = self.arena.now - self.since - SEEP_TIME
        cx, cy = self._chest()
        if t < 0.0:
            self.x, self.y = cx, cy
            return
        up = RISE_SPEED[0] + RISE_SPEED[1] * t
        self._steer(0.45 * up * math.sin(self.arena.now * 9.0), -up, 14.0, dt)
        if self.y < cy - RISE or self.y <= MARGIN + 5.0 or t >= RISE_MOST:
            self._set_free()

    def _new_escape(self):
        self.escape = Escape(self.arena.width, self.arena.world.bottom, self._rng, self.arena.blind)

    def _set_free(self):
        if self.escape is None:         # it never left a body in this room by itself
            self._new_escape()
        self._enter("free")
        self.panic, self.energy = 1.0, max(self.energy, RESTED)
        self.escape.act = self.act = None
        self.arena.emit("soul_free", self.x, self.y)

    def _threat(self):
        c = self.arena.cursor
        return c if c is not None and math.hypot(c[0] - self.x, c[1] - self.y) < THREAT_NEAR else None

    def _free(self, dt):
        arena, was = self.arena, self.act
        threat = self._threat()
        arrived = was is not None and math.hypot(was.x - self.x, was.y - self.y) < 30.0
        act = self.act = self.escape.decide(
            Senses(self.x, self.y, arena.now, arena.width, arena.world.bottom, threat, self._chest(),
                   self.panic, self.energy, min(1.0, self.rage)), arrived)
        if act is not was and act.name in ("flee", "lash"):
            self.panic = min(1.0, self.panic + 0.2)
        dx, dy = act.x - self.x, act.y - self.y
        d = math.hypot(dx, dy)
        self._phase += dt * (5.0 + 4.0 * self.panic)
        if act.orbit:
            a = math.atan2(-dy, -dx) + act.speed * dt / act.orbit + 0.35
            dx, dy = act.x + act.orbit * math.cos(a) - self.x, act.y + act.orbit * math.sin(a) - self.y
            d = math.hypot(dx, dy) + act.orbit
        course = math.atan2(dy, dx) + act.wander * min(1.0, d / 160.0) * (
            math.sin(self._phase) + 0.5 * math.sin(self._phase * 2.7 + 1.0))
        speed = act.speed if act.name == "ram" else act.speed * min(1.0, d / 70.0)
        if act.name in ("look", "feel", "sag"):         # it shivers where it stops
            course += self._rng.uniform(-0.5, 0.5)
            speed += 30.0 * self.panic
        rage = self.fury
        speed *= 1.0 + 0.8 * rage
        if self._rng.random() < 9.0 * rage * rage * dt:         # it loses hold of itself
            a = self._rng.uniform(-math.pi, math.pi)
            self.vx += 1500.0 * rage * math.cos(a)
            self.vy += 1500.0 * rage * math.sin(a)
        self._shiver(260.0 * rage ** 1.5)
        self._steer(speed * math.cos(course), speed * math.sin(course),
                    22.0 if act.name in ("flee", "lash", "ram") else 9.0 + 5.0 * rage, dt)
        pace = math.hypot(self.vx, self.vy) / 1000.0
        rest = 0.30 if act.name == "sag" else 0.07 if act.name == "look" else 0.0
        self.energy = min(1.0, max(0.0, self.energy + (rest - 0.085 * pace) * dt))
        calm = 0.15 if act.name == "sag" else 0.45 + 0.55 * min(1.0, rage)
        self.panic += (calm - self.panic) * (0.5 if act.name == "sag" else 0.06) * dt

    def _shiver(self, speed):
        self.vx += self._rng.uniform(-speed, speed)
        self.vy += self._rng.uniform(-speed, speed)

    def _bound(self, dt):
        arena, rng = self.arena, self._rng
        fury, mad = self.fury, min(1.0, self.rage)
        now = arena.now
        if self._bound_at is None:
            # it bolts while they come
            self._steer(260.0 * math.sin(now * 23.0), -420.0, 5.0, dt)
            for c in self.chains:
                if c.phase == "shoot" and c.shoot(self.x, self.y, dt, now):
                    c.phase = "held"
                    self.vy += 240.0
                    arena.emit("chain_latch", self.x, self.y)
            for c in self._holding():
                c.tip = (self.x, self.y)
                c.length = math.hypot(self.x - c.ax, self.y - c.ay) * 1.02
            if not any(c.phase == "shoot" for c in self.chains):
                self._bound_at = now
                for c in self._holding():
                    c.reach = c.length
            return
        k = min(1.0, (now - self._bound_at) / CHAIN_REEL)
        k = k * k
        hx, hy = self._hold
        for c in self._holding():
            c.length = c.reach + (math.hypot(hx - c.ax, hy - c.ay) + CHAIN_SLACK - c.reach) * k
        # struggle: bursts of lunges, then it hangs there shaking
        if now >= self._lunge_until:
            if now >= self._thrash_until + (0.4 + 1.3 * (1.0 - self.energy)) * (1.0 - 0.9 * mad):
                self._thrash_until = now + rng.uniform(0.7, 1.9)
            thrash = now < self._thrash_until
            threat = self._threat()
            a = (math.atan2(self.y - threat[1], self.x - threat[0]) if threat else
                 -math.pi / 2.0 + rng.uniform(-1.9, 1.9))
            force = (rng.uniform(520.0, 1000.0) * (1.0 + 1.2 * fury) if thrash or threat else 30.0)
            self._lunge = (force * math.cos(a), force * math.sin(a))
            self._lunge_until = now + (rng.uniform(0.07, 0.2) * (1.0 - 0.5 * mad) if thrash or threat else 0.15)
        thrash = now < self._thrash_until
        self.energy = min(1.0, max(0.2, self.energy + (-0.25 if thrash else 0.3) * dt))
        self.panic += ((1.0 if thrash else 0.45) - self.panic) * 3.0 * dt
        droop = 0.0 if thrash else 26.0
        shake = (95.0 if thrash else 55.0) * (1.0 + 5.0 * fury)
        self._steer(self._lunge[0] + 5.0 * (hx - self.x) + rng.uniform(-shake, shake),
                    self._lunge[1] + 5.0 * (hy + droop - self.y) + rng.uniform(-shake, shake), 16.0, dt)
        self._strain()

    def _strain(self):
        """The chains that hold it stop it at their length, with a rattle."""
        now, strain = self.arena.now, 0.0
        for _ in range(3):
            for c in self._holding():
                dx, dy = self.x - c.ax, self.y - c.ay
                d = math.hypot(dx, dy)
                if d > c.length:
                    nx, ny = dx / d, dy / d
                    self.x, self.y = c.ax + nx * c.length, c.ay + ny * c.length
                    v = self.vx * nx + self.vy * ny
                    if v > 0.0:
                        strain = max(strain, v)
                        self.vx -= 1.25 * v * nx
                        self.vy -= 1.25 * v * ny
        for c in self._holding():
            c.tip = (self.x, self.y)
        if strain >= STRAIN_SPEED and now - self._rattled >= STRAIN_GAP:
            self._rattled = now
            self.arena.emit("chain_strain", self.x, self.y, strain)

    def _holding(self):
        return [c for c in self.chains if c.phase == "held"]

    def _drop_chains(self):
        """The floor's chains snap."""
        mine = [c for c in self.chains if c.phase != "loose" and not c.body]
        for c in mine:
            c.let_go(self.arena.now, self._rng)
        if mine:
            self.arena.emit("chain_snap", self.x, self.y)

    def _roots(self):
        """Where the chains come out of his body, which may lie."""
        (cx, cy), trunk = self._chest(), self.actor.body.bone("torso_upper")
        dx, dy = trunk.b.x - trunk.a.x, trunk.b.y - trunk.a.y
        d = math.hypot(dx, dy) or 1.0
        ux, uy = dx / d, dy / d
        return [(cx + across * uy + down * ux, cy - across * ux + down * uy) for across, down in BODY_CHAINS]

    def _returning(self, dt):
        """The body's chains fly at it, catch it, it strains, and they yank it in."""
        now, rng = self.arena.now, self._rng
        cx, cy = self._chest()
        mine = [c for c in self.chains if c.body]
        for c, root in zip(mine, self._roots()):
            c.ax, c.ay = root
        dx, dy = self.x - cx, self.y - cy
        d = math.hypot(dx, dy)
        ux, uy = (dx / d, dy / d) if d > 1.0 else (0.0, -1.0)
        if self._yank_at is not None:
            k = min(1.0, (now - self._yank_at) / YANK_TIME) ** 2.4
            fx, fy = self._from
            x, y = fx + (cx - fx) * k, fy + (cy - fy) * k
            self.vx, self.vy = (x - self.x) / dt, (y - self.y) / dt
            self.x, self.y = x, y
            for c in mine:
                c.tip = (x, y)
                c.length = math.hypot(x - c.ax, y - c.ay)
            if now - self._yank_at >= YANK_TIME:
                self._arrive()
            return
        # away from the body, as hard as it can; along the floor when it is right below
        self._shiver(70.0 + 260.0 * self.fury)
        if abs(ux) < 0.7:
            side = 1.0 if dx > 0.0 or (dx == 0.0 and self.x < self.arena.width / 2.0) else -1.0
            ux, uy = 0.9 * side, 0.43 * (1.0 if uy > 0.0 else -1.0)
        away = BOLT_SPEED if self._caught_at is None else 420.0 * (1.0 + 0.8 * self.fury)
        self._steer(away * ux, away * uy, 7.0, dt)
        for c in mine:
            if c.phase == "shoot" and c.shoot(self.x, self.y, dt, now):
                c.phase = "held"
                self.vx -= 160.0 * ux
                self.vy -= 160.0 * uy
                self.arena.emit("chain_latch", self.x, self.y)
                c.length = math.hypot(self.x - c.ax, self.y - c.ay)
        self._strain()
        if self._caught_at is None and not any(c.phase == "shoot" for c in mine):
            self._caught_at = now
        if ((self._caught_at is not None and now - self._caught_at >= TUG_TIME)
                or now - self.since >= RETURN_MOST - YANK_TIME - 0.1):
            self._yank_at, self._from = now, (self.x, self.y)
            self.arena.emit("soul_pull", self.x, self.y)

    def _taken(self, dt):
        """They catch it, it holds on to its body, is torn out of it, and goes, kicking."""
        now, rng, body = self.arena.now, self._rng, self.actor.body
        inside = self._torn_at is None
        if inside:
            self.x, self.y = self._chest()
        elif self._caught_at is None:           # loose: it bolts while they come
            self._steer(-self._side * BOLT_SPEED, 200.0 * math.sin(now * 23.0), 7.0, dt)
        for c in self.chains:
            if c.phase == "shoot" and c.shoot(self.x, self.y, dt, now):
                c.phase = "held"
                self.arena.emit("chain_latch", self.x, self.y)
                if inside:
                    self._jerk(TEAR_PULL)
        if self._caught_at is None and not any(c.phase == "shoot" for c in self.chains):
            self._caught_at = self._rattled = now
            self._from = (self.x, self.y)
        if self._caught_at is not None:
            if inside:
                if now - self._rattled >= TEAR_JERK:
                    self._rattled = now
                    self._jerk(TEAR_PULL * rng.uniform(0.6, 1.4) * rng.choice((1.0, 1.0, -0.7)))
                    self.arena.emit("chain_strain", self.x, self.y, rng.uniform(500.0, 1000.0))
                if now - self._caught_at >= TEAR_TIME:
                    self._tear_out()
            else:
                self._haul(now - max(self._caught_at, self._torn_at), dt)
        for c in self._holding():
            c.tip = (self.x, self.y)
            c.length = math.hypot(self.x - c.ax, self.y - c.ay) * 1.02

    def _thrown(self, dt):
        """Flung into the room; well inside it the chains let go."""
        width = self.arena.width
        inward = 1.0 if self.x < width / 2.0 else -1.0
        self.vx = inward * THROW_IN
        self.vy += 300.0 * dt
        self.x += self.vx * dt
        self.y += self.vy * dt
        for c in self._holding():
            c.tip = (self.x, self.y)
            c.length = math.hypot(self.x - c.ax, self.y - c.ay) * 1.02
        if THROW_LOOSE <= self.x <= width - THROW_LOOSE:
            self._drop_chains()
            self._set_free()
            self.escape.home_first()

    def _jerk(self, speed):
        for p in self.actor.body.P.values():
            if p.inv_mass and not p.pinned:
                p.add_velocity(self._side * speed, -0.3 * abs(speed))

    def _tear_out(self):
        self._torn_at = self._broke_at = self.arena.now
        self._from = (self.x, self.y)
        self.actor.brain.show(None)
        self.actor.brain.empty = True
        self._jerk(TEAR_THROW)
        self.arena.emit("soul_out", self.x, self.y)

    def _haul(self, t, dt):
        """t s on its way out: in heaves, thrashing in the chains."""
        k = min(1.0, t / DRAG_TIME)
        heave = k + 0.035 * math.sin(k * 6.0 * math.pi) * (1.0 - k)
        fx, fy = self._from
        shake = 7.0 * (1.0 - 0.5 * k)
        x = fx + (self._beyond() - fx) * heave ** 1.5 + self._rng.uniform(-shake, shake)
        y = min(fy, fy + (self.arena.world.bottom * 0.45 - fy) * k) + 16.0 * math.sin(t * 13.0) + self._rng.uniform(-shake, shake)
        self.vx, self.vy = (x - self.x) / dt, (y - self.y) / dt
        self.x, self.y = x, y
        if self.arena.now - self._rattled >= 0.3:
            self._rattled = self.arena.now
            self.arena.emit("chain_strain", min(max(x, 0.0), self.arena.width), y, self._rng.uniform(300.0, 700.0))
        if k >= 1.0:
            self.chains = [c for c in self.chains if c.phase == "loose"]
            self._enter("away")
            self.arena.emit("soul_gone", min(max(x, 0.0), self.arena.width), y)

    def _let_down(self, dt):
        """What is left of him sinks to the floor, also when the soul is gone already."""
        low = self._hang.spot()[1]
        self._hang.y += LET_DOWN * dt
        if self._hang.y >= low:         # he rests on something, his knees mostly: over he goes, not down into it
            self._hang.y = low
            self._hang.x += self._side * LAY_DOWN * dt
        if (low >= self.arena.world.bottom - LIES or self.actor.brain.grabbed
                or self.arena.now - self._torn_at > LET_DOWN_MOST):
            self._unhang()

    def _hang_up(self, lift):
        """Something holds his body up by the chest."""
        self._unhang()
        self._torn_at = None
        body, (x, y) = self.actor.body, self._chest()
        chest = body.bone("torso_upper")
        self._hang = Drag(chest.a, chest.b, 0.5, x, y - lift,
                          sum(1.0 / p.inv_mass for p in body.P.values() if p.inv_mass))
        self.arena.world.solvers.append(self._hang)

    @property
    def pull(self):
        """0..1: how hard the empty body sucks at the smoke."""
        if self.state != "returning":
            return 0.0
        return 1.0 if self._yank_at is not None else 0.2

    def _arrive(self):
        fx, fy = self._from
        cx, cy = self._chest()
        d = math.hypot(cx - fx, cy - fy)
        slam = SLAM[0] + (SLAM[1] - SLAM[0]) * min(1.0, d / SLAM_FAR)
        self._enter("in")
        self._unhang()
        self.chains = [c for c in self.chains if not c.body]
        body, share = self.actor.body, SOFTLY if self._softly else 1.0
        self._keep_feet(False)
        if self._softly:
            self.actor.brain.come_back(self.arena.now)
            self.actor.mind.on_return()
        else:
            self.actor.brain.empty = False
        ux, uy = ((cx - fx) / d, (cy - fy) / d) if d > 1.0 else (0.0, 0.0)
        for p in body.P.values():
            if p.inv_mass and not p.pinned:
                p.add_velocity(share * ux * slam, share * (uy * slam * 0.5 - JOLT))
        self.arena.emit("soul_in", self.x, self.y, share * slam)

    def _unhang(self):
        if self._hang is not None:
            if self._hang in self.arena.world.solvers:
                self.arena.world.solvers.remove(self._hang)
            self._hang = None

    # --- its eyes ---------------------------------------------------------------------------
    def _look(self, now, dt):
        """Where it looks: along its way, down at its body, back at where it was; when it
        stops, here and there."""
        speed = math.hypot(self.vx, self.vy)
        cx, cy = self._chest()
        if self.state == "leaving":
            want = (0.1, 0.9) if self.arena.now - self.since > SEEP_TIME else (0.0, 0.0)
        elif self.state == "returning":
            want = self._to(self.x * 2.0 - cx, self.y * 2.0 - cy)
        elif self.state == "taken":                     # back at its body, all the way
            want = self._to(cx, cy)
        elif self.state == "free" and self.act is not None and self.act.name == "mourn":
            want = self._to(cx, cy)
        elif speed > 230.0:
            want = (self.vx / speed, self.vy / speed)
        else:
            if now >= self._look_until:
                a = self._rng.uniform(-math.pi, math.pi)
                self._look_at = (math.cos(a), 0.7 * math.sin(a))
                self._look_until = now + self._rng.uniform(0.16, 0.5)
            want = self._look_at
        k = 1.0 - math.exp(-16.0 * dt)
        gx, gy = self.gaze
        self.gaze = (gx + (want[0] - gx) * k, gy + (want[1] - gy) * k)

    def _to(self, x, y):
        dx, dy = x - self.x, y - self.y
        d = math.hypot(dx, dy)
        return (dx / d, dy / d) if d > 1.0 else (0.0, 0.0)


# state -> what it does in a step of it
STEPS = {"leaving": Soul._leaving, "free": Soul._free, "bound": Soul._bound, "returning": Soul._returning,
         "taken": Soul._taken, "thrown": Soul._thrown}
