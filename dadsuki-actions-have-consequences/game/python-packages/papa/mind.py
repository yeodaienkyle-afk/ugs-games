"""What he wants: turns what happens and what the player is about to do into an Intent, a fear
that builds up, an expression (mood, startle, blinking) and short spoken lines.

It watches, it never moves a point: brain.intent says what he wants, papa.motion acts it out.
It senses the player through arena.hand (what it holds, how that moves, where it points), arena
.tool_id and pressing, live explosives
through arena.explosives, and harm as the growth of brain.total_damage and of each bone's
damage (events are no use here: the Ren'Py layer drains them as soon as a tool acts).

What the soul keeps for this visit lives on the Mind, so it survives respawns: fear (0..1) and the
lines said lately. What it keeps for ever is arena.memory (papa.memory), which all his bodies share:
dread (fear of each tool that hurt him), his deaths and the stage of his madness.
line = (text, until on arena.now) or None.

What his wounds make him do, for as long as he has them, is papa.distress: it wants things too (_wants), and says
what his hands are at (brain.nursing).

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks).
"""
import collections
import math

from papa import speech
from papa.behaviour import IDLE, MOODS, Intent
from papa.distress import Distress
from papa.physics import STEP, seg_seg

# --- tools by the way they threaten (ids fixed by the design; the rest threaten nothing until
# he has learned to dread them) ----------------------------------------------------------------
GUNS = ("pistol", "shotgun", "smg", "sniper")
BURNS = ("flamethrower", "taser")               # aimed like a gun, but he gets out of reach
SWINGS = ("punch", "bat", "frying_pan", "hammer", "sledgehammer", "knife", "katana", "axe",
          "chainsaw")
BINDS = ("rope", "pin")

# --- senses (px, px/s) ----------------------------------------------------------------------------
AIM_ENTER = 35.0            # cursor this near a part is aimed at it
AIM_LEAVE = 75.0            # ...and stays aimed until this far
HOVER_ENTER = 80.0          # a raised hand or weapon this near is a threat
HOVER_LEAVE = 130.0
SWING_SPEED = 450.0         # a weapon moving this fast may be a swing
SWING_RANGE = 260.0         # px a swing is noticed from
SWING_LOOKAHEAD = 0.22      # s before it would land that he sees it coming
MISS_RANGE = 90.0           # a shot this close that hurt nothing still counts
DREAD_REACH = 0.8           # dread widens every range by up to this fraction
DREAD_SIGHT = 1.0           # ...and lengthens the swing lookahead by up to this fraction
DREADED = 0.25              # dread from which even a harmless-looking tool is a threat
BOMB_MARGIN = 40.0          # px beyond its blast radius a live explosive is fled from
CURL_RANGE = 110.0          # down and a bomb this near: curl up
BLAST_MISS = 1.3            # a blast within radius x this that hurt nothing is a near miss
FALL_SPEED = 450.0          # torso falling this fast: brace

# --- intents: seconds before he reacts (scaled by jitter, dread, mood) and how long it lasts ---
REACT_BOMB = 0.2
REACT_FLINCH = 0.03
REACT_HIT = 0.05
REACT_FALL = 0.08
REACT_AIM = 0.22
REACT_HOVER = 0.35
REACT_ACHE = 0.25           # to what his wounds do to him
RELAX = 1.1                 # before he drops a guard
MIN_HOLD = 0.34             # no intent is dropped sooner: at most 3 changes a second
JITTER = (0.8, 1.2)         # reaction times vary this much
DREAD_HASTE = 0.6           # full dread cuts a reaction time by this fraction
HOLLOW_SLOW = 2.0           # hollow: everything takes him this much longer
HOLLOW_STRENGTH = 0.4       # ...and he does it feebly
FLINCH_TIME = 0.45          # s
HIT_TIME = (0.9, 1.6)       # s he nurses or covers a fresh hit
HITS_WINDOW = 2.5           # s: this many hits inside it make him try to get away
HITS_RETREAT = 3
AWAY_DEAD = 25.0            # px: a threat this close above or below him does not turn him
AWAY_TURN = 70.0            # ...nor one that came past him by less than this
WEAK_LEG = 0.35             # ...and below which he cannot run

# To be down on the floor is a decision: he keeps to it this long (s) after the last thing that
# called for it, and nothing lesser gets him up or changes it. So a cursor that comes and goes
# does not make him kneel and stand by turns.
KEEPS = {"beg": 3.0, "curl": 1.8, "crawl_away": 1.5, "fend": 1.5, "shield": 1.5}
KEEP_MOST = 2.0             # x that at most, however often something renews it
KEEP_FEAR = 0.7             # ...longer by up to this fraction, by fear
BEG_PAUSE = 25.0            # s after he gave up begging before a raised hand brings it back
ON_KNEES = ("beg", "flinch", "guard_head", "guard_body", "hold_part", "ward_off", "surrender")    # done without getting up
# What he does about a threat, or a blow when he is down: how often each, by MOODS. He draws one, stays with it for
# COVER_TIME and then takes another, so it is never the same picture for long. "guard" is the part that is in danger.
FEET, FLOOR = "feet", "floor"
COVERS = {
    FEET: {
        "brace": (4.0, 0.0, 0.0, 0.0, 0.0),
        "guard": (1.0, 3.0, 1.5, 1.0, 1.5),
        "ward_off": (1.0, 2.5, 2.0, 1.5, 0.3),
        "back_away": (0.0, 1.0, 2.5, 1.5, 0.0),
        "shrink": (0.0, 0.3, 1.5, 1.5, 2.5),
        "surrender": (0.0, 0.0, 1.0, 2.5, 1.0),
        "beg": (0.0, 0.0, 0.0, 1.5, 0.0),
    },
    FLOOR: {
        "fend": (3.0, 3.0, 3.0, 2.0, 0.5),
        "shield": (1.0, 1.5, 2.0, 2.0, 3.0),
        "crawl_away": (0.2, 1.0, 2.0, 2.0, 0.3),
        "curl": (0.0, 0.2, 0.4, 0.5, 1.0),
    },
}
COVER_TIME = (2.2, 5.0)     # s
COVER_FORGET = 1.0          # s without a threat after which the next one is a new one
# down there with one of these, however far up his trunk is
GROUNDED = tuple(COVERS[FLOOR]) + ("sit_down", "prop_up", "lie_down", "huddle", "writhe", "fade")
HARD_HIT = 60.0             # damage that knocks him out of his begging
THREAT, REFLEX = 60, 75     # priority from which a want is a threat; ...no matter of choice
FLEE = 100
# what his wounds make him want (papa.distress.want): nothing else is done about an ache while something threatens him,
# but agony is past caring about a raised hand, and fire past everything but a bomb
ACHES = {"ache": 25, "agony": 72, "run": 81, "fire": 92}
OVERWHELMS = (ACHES["agony"], ACHES["fire"], FLEE)      # these end what he keeps to (KEEPS)

# --- fear -------------------------------------------------------------------------------------
FEAR_PER_DAMAGE = 0.00045   # x (1 + dread of that tool)
DREAD_PER_DAMAGE = 0.0012
HARM_MIN = 2.0              # damage a frame must add to count as being hurt
NEAR_MISS_FEAR = 0.035
NEAR_MISS_CAP = 0.8         # misses alone never go past this
THREAT_FEAR = 0.012         # per s while threatened
THREAT_CAP = 0.55           # threats alone never make him beg
CALM_AFTER = 6.0            # s unhurt and unthreatened before fear starts to fade
FEAR_FADE = 0.007           # per s
DREAD_FLOOR = 0.35          # fear never fades below his worst dread x this
RELIEF = 0.75               # fear x this when he is made whole
MOOD_AT = (0.0, 0.2, 0.4, 0.65, 0.85)   # fear from which each of MOODS starts
MOOD_SLACK = 0.05           # fear must fall this far below to calm him a step

# --- face -------------------------------------------------------------------------------------
BLINK_EVERY = (2.0, 6.0)    # s between blinks
BLINK_TIME = 0.12
DOUBLE_BLINK = 0.15         # chance of a second blink right after
STARTLE_TIME = (0.4, 0.7)
STARTLE_GAP = 2.0           # s before something can startle him again
STARTLE_DAMAGE = 50.0

# --- speech -----------------------------------------------------------------------------------
TALK_PAUSE = (1.5, 3.5)     # s of silence after a line
INTERRUPT_AFTER = 1.4       # s an urgent line lets the one before it stand
SAME_CAUSE_GAP = 8.0        # s before he speaks about the same thing again
LINE_BASE = 1.4             # s a line stays up, plus LINE_PER_CHAR each character
LINE_PER_CHAR = 0.045
ALONE_AFTER = 12.0          # s of peace before he talks into the silence
ALONE_EVERY = (14.0, 26.0)

LAST_WORDS = ("fade", "air", "burning", "dazed",         # what he can speak of with hardly any life left in him ...
              "greet", "restored", "returned")          # ... and once he has it back
SPEECH = speech.bubbles()                  # his words: papa.speech
LINES = {"%s.%d" % (pool, i): text for pool, texts in SPEECH.items() for i, text in enumerate(texts)}
POOLS = {pool: tuple("%s.%d" % (pool, i) for i in range(len(texts))) for pool, texts in SPEECH.items()}
NO_REPEAT = min(15, len(LINES) // 4)       # a line cannot come back within this many; few lines come back sooner
TIERS = ("proud", "proud", "afraid", "afraid", "hollow")    # by MOODS

_LEGS = ("thigh_L", "thigh_R", "shin_L", "shin_R")
_RETREATS = ("flee", "back_away", "crawl_away")

# A reaction he might adopt: the highest priority wins, after `delay` seconds of being wanted.
Want = collections.namedtuple("Want", "priority name delay direction target", defaults=(0, None))


def pool_for(cause, tier, stage):
    """The ids of the lines he can say about cause: those of his stage first, then the plain ones."""
    names = (cause + "." + tier, "hollow" if tier == "hollow" and cause != "dazed" else cause)
    for name in [n + "@" + stage for n in names + ("",)] + list(names):
        if name in POOLS:
            return POOLS[name]
    return ()


class Mind(object):
    def __init__(self, arena, actor):
        self.arena = arena
        self.actor = actor          # body and brain change on respawn: read them from here
        self.distress = Distress(arena, actor)
        self.fear = self._fear_floor()
        self.line = None            # (text, until on arena.now) of what he is saying
        self._recent = collections.deque(maxlen=NO_REPEAT)
        self._said_at = {}          # cause -> clock
        self._line_at = 0.0         # clock the line began
        self._quiet_until = 0.0
        self._mood = 0              # index into MOODS
        self._blink_at = self._blink_until = 0.0
        self._startled_at = -STARTLE_GAP
        self._startled_until = 0.0
        self._hurt_at = self._threat_at = -CALM_AFTER
        self._alone_at = 0.0
        self._fired_at = arena.hand.fired_at    # the last shot he heard
        self._bombs = {}            # live Explosive -> (x, y) last frame
        self._state = None          # brain state last frame; None: a new body
        self._welcome = None        # cause to speak of on the next frame
        self._felt = 0.0            # brain.total_damage already seen
        self._bone_damage = {}
        self._died = False          # this body's death is counted

    @property
    def mood(self):
        return MOODS[self._mood]

    @property
    def tier(self):
        """How he talks and bears things: "proud", "afraid" or "hollow"."""
        return TIERS[self._mood]

    @property
    def dread(self):
        """{tool id: 0..1}"""
        return self.arena.memory.dread

    @property
    def stage(self):
        """The stage of his madness he acts now: one of papa.memory.STAGE_NAMES."""
        return self.arena.memory.stage

    def note_death(self):
        """Count his death, once for each body. An empty body cannot die: his soul is not in it."""
        actor = self.actor
        if self._died or actor.brain.state != "broken" or actor.brain.empty or not self.arena.will:
            return
        self._died = True
        beheaded = not actor.body.has_head()
        self.arena.memory.die("head" if beheaded else actor.injury.cause or "worn")

    def on_mended(self):
        """He was healed where he lies."""
        if not self._died and self._felt > 0:
            self._welcome = self._welcome or "restored"
            self.fear *= RELIEF

    def on_return(self):
        """He was dead and is back in the same body: it can die again."""
        if self._died:
            self._welcome = "returned"
            self.fear *= RELIEF
        self._died = False

    def on_new_body(self):
        """The actor's body was just replaced: the soul remembers, the reflexes start over."""
        if not self._bone_damage:
            self._welcome = "returned" if self.arena.memory.met else "greet"
        elif self._died:
            self._welcome = "returned"
            self.fear *= RELIEF
        elif self._felt > 0:
            self._welcome = self._welcome or "restored"     # (he may not have spoken of his death yet)
            self.fear *= RELIEF
        self._died = False
        self.line = None
        self._quiet_until = 0.0     # what he says to a new body never waits
        self._state = None
        self._felt = 0.0
        self._bone_damage = {b.name: b.damage for b in self.actor.body.bones}
        self._intent = IDLE
        self._pending = None        # (name, target) wanted but not yet adopted
        self._pending_at = self._pending_wait = 0.0
        self._changed_at = -MIN_HOLD
        self._hit = None            # Want of the fresh hit
        self._hit_until = self._flinch_until = 0.0
        self._flinch_from = 0.0     # x of the swing
        self._hits = collections.deque(maxlen=HITS_RETREAT)
        self._kept = None           # the one of KEEPS he is at
        self._keep_until = self._keep_most = self._beg_again = 0.0
        self._cover = None          # (place, name) of COVERS he drew last ...
        self._cover_until = self._cover_at = 0.0    # ... until when, and when it was last asked for
        self._aimed = self._hovered = False
        self._startled_until = 0.0
        self.distress.reset()

    # --- per frame ------------------------------------------------------------------------
    def before_frame(self, dt):
        arena, brain = self.arena, self.actor.brain
        injury = self.actor.injury
        brain.stun = injury.stun
        now = arena.now
        blasted = [(e, xy) for e, xy in self._bombs.items() if e not in arena.explosives]
        self._bombs = {e: (e.x, e.y) for e in arena.explosives}
        fired, self._fired_at = arena.hand.fired_at > self._fired_at, arena.hand.fired_at
        if not arena.will:
            self.vanish()
            return

        hurt = self._feel(now, blasted)
        was, self._state = self._state, brain.state
        if brain.state in ("ko", "broken") or brain.empty:
            self._intent = brain.intent = IDLE
            self._pending = self.line = self._kept = brain.nursing = None
            self.distress.reset()
            brain.startled = brain.blinking = False
            brain.mood = self.mood
            return

        bone, dist, away_from = self._nearest_to_hand()
        aim, hover = self._watch(now, bone, dist)
        if fired and not hurt and dist <= MISS_RANGE:
            self._near_miss(now, "miss")
        for e, (x, y) in blasted:
            if not hurt and self._distance(x, y) <= e.spec.radius * BLAST_MISS:
                self._near_miss(now, "miss")
        bomb = self._nearest_bomb()
        threatened = bool(aim or hover or bomb or now < self._flinch_until)
        self._feel_fear(now, dt, threatened)

        self.distress.feel(now)
        self._decide(now, self._wants(now, aim, hover, bomb, away_from))
        brain.nursing = self.distress.nursing() if brain.stun <= 0.0 else None
        self._look(now)
        self._talk(now, was, hurt, aim or hover, bomb, threatened)

    def before_step(self):
        """Before every physics step."""

    def after_frame(self, dt):
        """Once per frame, after the physics steps and his injuries."""
        self.note_death()

    # --- senses ---------------------------------------------------------------------------
    def _feel(self, now, blasted):
        """Note this frame's harm: fear, dread and which part to protect. True if hurt."""
        body, brain = self.actor.body, self.actor.brain
        damage, self._felt = brain.total_damage - self._felt, brain.total_damage
        worst, most = None, 0.0
        for b in body.bones:
            d = b.damage - self._bone_damage.get(b.name, 0.0)
            self._bone_damage[b.name] = b.damage
            if d > most:
                worst, most = b, d
        if damage < HARM_MIN:
            return False
        source = blasted[0][0].name if blasted else self.arena.hurt_by or self.arena.tool_id
        dread = self.dread.get(source, 0.0)
        self.fear = min(1.0, self.fear + damage * FEAR_PER_DAMAGE * (1.0 + dread))
        if source is not None:
            self.dread[source] = min(1.0, dread + damage * DREAD_PER_DAMAGE)
        self._hurt_at = now
        if damage >= STARTLE_DAMAGE:
            self._startle(now)
        if worst is not None:
            while not body.connected(worst):    # cut off: clutch where it was
                worst = worst.parent
            self._react_to_hit(now, worst.name, damage, blasted)
        return True

    def _react_to_hit(self, now, part, damage, blasted):
        self._hits.append(now)
        kind = "guard_head" if part == "head" else "guard_body" if part.startswith("torso") else "hold_part"
        target = part if kind == "hold_part" else None
        hail = len(self._hits) == HITS_RETREAT and now - self._hits[0] <= HITS_WINDOW
        begging = self._kept == "beg"
        if self.down():
            kind, target = self._covers(now, FLOOR, part, retreats=hail), None
        elif begging and (hail or damage >= HARD_HIT):
            self._kept = None
            kind, target = self._covers(now, FLOOR, part), None
        elif hail and self._mood:
            kind, target = "back_away", None
        # a stream of damage must not reshuffle the reaction every frame
        if now < self._hit_until and self._hit is not None and (kind, target) == (self._hit.name, self._hit.target):
            self._hit_until = max(self._hit_until, now + HIT_TIME[0])
            return
        seen = self.arena.hand.threat()
        x = blasted[0][1][0] if blasted else seen[0] if seen else None
        self._hit = Want(80, kind, REACT_HIT, 0 if x is None else self._away(x), target)
        self._hit_until = now + self.arena.rng.uniform(*HIT_TIME)

    def _nearest_to_hand(self):
        """(bone, dist, x): the part of him nearest to what threatens him, the line a gun points
        along or else the far end of what is in the hand, and where that is; (None, inf, x or
        None) if it is no part of him."""
        hand, body = self.arena.hand, self.actor.body
        line = hand.line_of_fire()
        if line is not None:
            dist, bone = min(((seg_seg(*line, b.a.x, b.a.y, b.b.x, b.b.y)[0] - b.hit_width * 0.5, b)
                              for b in body.bones), key=lambda f: f[0])
            return bone if body.connected(bone) else None, max(0.0, dist), line[0]
        seen = hand.threat()
        if seen is None:
            return None, float("inf"), None
        bone, dist, _ = body.nearest_bone(*seen[:2])
        if not body.connected(bone):
            return None, float("inf"), seen[0]
        return bone, dist, seen[0]

    def _watch(self, now, bone, dist):
        """What the hand is doing: (part aimed at, part threatened), each a bone name or None.
        Starts the flinch of a swing coming in."""
        tool = self.arena.tool_id
        dread = self.dread.get(tool, 0.0)
        reach = 1.0 + DREAD_REACH * dread
        armed = tool in SWINGS or tool in BINDS or dread >= DREADED
        aimed = (bone is not None and tool in GUNS + BURNS
                 and dist <= (AIM_LEAVE if self._aimed else AIM_ENTER) * reach)
        hovered = (bone is not None and not aimed and armed
                   and dist <= (HOVER_LEAVE if self._hovered else HOVER_ENTER) * reach)
        self._aimed, self._hovered = aimed, hovered
        if bone is not None and tool in SWINGS and self._incoming(bone, dist, dread):
            if now >= self._flinch_until:
                self._near_miss(now, None)
                self._flinch_from = self.arena.hand.threat()[0]
            self._flinch_until = now + FLINCH_TIME
        name = bone.name if bone is not None else None
        return name if aimed else None, name if hovered else None

    def _incoming(self, bone, dist, dread):
        """The weapon is closing on him fast enough to land within his lookahead."""
        x, y, vx, vy = self.arena.hand.threat()
        if math.hypot(vx, vy) < SWING_SPEED or dist > SWING_RANGE:
            return False
        dx, dy = (bone.a.x + bone.b.x) / 2.0 - x, (bone.a.y + bone.b.y) / 2.0 - y
        length = math.hypot(dx, dy) or 1.0
        closing = (vx * dx + vy * dy) / length
        return closing > 0 and max(0.0, dist) <= closing * SWING_LOOKAHEAD * (1.0 + DREAD_SIGHT * dread)

    def _distance(self, x, y):
        cx, cy = self.actor.body.torso_centre()
        return math.hypot(cx - x, cy - y)

    def _nearest_bomb(self):
        """(distance, x) of the nearest live explosive whose blast could reach him, or None."""
        near = [(self._distance(e.x, e.y), e.x, e.spec.radius)
                for e in self.arena.explosives]
        return min(((d, x) for d, x, radius in near if d <= radius + BOMB_MARGIN), default=None)

    def _away(self, x):
        """Room direction away from something at x; 0 if it is about on top of him (or has
        only just come past him)."""
        d = self.actor.body.torso_centre()[0] - x
        dead = AWAY_TURN if d * self._intent.direction < 0 else AWAY_DEAD
        return 0 if abs(d) < dead else 1 if d > 0 else -1

    # --- fear -----------------------------------------------------------------------------
    def _near_miss(self, now, cause):
        if self.fear < NEAR_MISS_CAP:
            self.fear = min(NEAR_MISS_CAP, self.fear + NEAR_MISS_FEAR)
        self._threat_at = now
        self._startle(now)
        if cause:
            self._say(now, cause)

    def _fear_floor(self):
        return DREAD_FLOOR * max(self.dread.values(), default=0.0)

    def _feel_fear(self, now, dt, threatened):
        if threatened:
            self._threat_at = now
            if self.fear < THREAT_CAP:
                worst = self.dread.get(self.arena.tool_id, 0.0)
                self.fear = min(THREAT_CAP, self.fear + THREAT_FEAR * (1.0 + worst) * dt)
        elif now - max(self._hurt_at, self._threat_at) >= CALM_AFTER:
            floor = self._fear_floor()
            if self.fear > floor:
                self.fear = max(floor, self.fear - FEAR_FADE * dt)
        was = self._mood
        while self._mood < len(MOODS) - 1 and self.fear >= MOOD_AT[self._mood + 1]:
            self._mood += 1
        while self._mood and self.fear < MOOD_AT[self._mood] - MOOD_SLACK:
            self._mood -= 1
        if self._mood > was and self.mood in ("scared", "pleading"):
            self._say(now, "bargain")

    # --- intent ---------------------------------------------------------------------------
    def down(self):
        """He is on the floor: not on his feet, however far he bends over, nor sat or knelt upright."""
        return not self.actor.body.trunk_up() and not self.actor.brain.footing

    def legs_carry(self):
        injury = self.actor.injury
        return all(injury.strength(n) >= WEAK_LEG and not injury.fractured(n) for n in _LEGS)

    def _place(self):
        return FLOOR if self.down() or self._intent.name in GROUNDED else FEET

    def _covers(self, now, place, part, retreats=True, fights=True):
        """The name of what he does now about a threat to `part` of him (COVERS). retreats: whether crawling off is
        a choice; fights: whether standing up to it is."""
        was = self._cover
        fresh = now - self._cover_at > COVER_FORGET
        self._cover_at = now
        if was is None or was[0] != place or fresh or now >= self._cover_until or (
                was[1] == "beg" and now < self._beg_again or was[1] == "crawl_away" and not retreats):
            barred = {was[1]} if was and was[0] == place else set()
            if now < self._beg_again:
                barred.add("beg")
            if not retreats:
                barred.add("crawl_away")
            if not fights:
                barred.add("brace")
            if self.actor.motion.on_face():
                barred.add("fend")          # it would take him too long to turn over
            odds = {n: w[self._mood] for n, w in COVERS[place].items() if w[self._mood] and n not in barred}
            name = self.arena.rng.choices(list(odds), list(odds.values()))[0] if odds else was[1]
            was = self._cover = place, name
            self._cover_until = now + self.arena.rng.uniform(*COVER_TIME)
        return ("guard_head" if part == "head" else "guard_body") if was[1] == "guard" else was[1]

    def _wants(self, now, aim, hover, bomb, cursor_x):
        """Every reaction the moment calls for."""
        body, brain = self.actor.body, self.actor.brain
        wants = [Want(0, "idle", RELAX)]
        if brain.stun > 0:
            return wants
        held, down, mood = brain.grabbed, self.down(), self.mood
        if bomb and not held:
            dist, x = bomb
            name = "shield" if down and dist < CURL_RANGE else "flee"
            wants.append(Want(FLEE, name, REACT_BOMB, self._away(x)))
        if now < self._flinch_until:
            floored = not held and self._place() == FLOOR
            name = self._covers(now, FLOOR, None, retreats=False) if floored else "flinch"
            wants.append(Want(90, name, REACT_FLINCH,
                              self._away(self._flinch_from)))
        if now < self._hit_until:
            wants.append(self._hit)
        vx, vy = self._torso_velocity()
        if not held and vy >= FALL_SPEED:
            wants.append(Want(REFLEX, "brace", REACT_FALL, 1 if vx > 0 else -1))
        away = 0 if cursor_x is None else self._away(cursor_x)
        if aim:
            if self.arena.tool_id in BURNS and mood != "arrogant":
                name = "back_away"
            else:
                name = self._covers(now, FEET if held else self._place(), aim, fights=False)
            wants.append(Want(70, name, REACT_AIM, away))
        elif hover and not held:
            name = self._covers(now, self._place(), hover)
            wants.append(Want(THREAT, name, REACT_HOVER, away))
        hurt = None if held else self.distress.want(now, away)
        if hurt:
            name, direction, how = hurt
            wants.append(Want(ACHES[how], name, REACT_HIT if how in ("run", "fire") else REACT_ACHE, direction))
        return wants

    def _torso_velocity(self):
        ps = self.actor.body.torso_points
        n = len(ps) * STEP
        return sum(p.x - p.px for p in ps) / n, sum(p.y - p.py for p in ps) / n

    def _decide(self, now, wants):
        """Adopt the most pressing want once it has lasted its reaction time, never sooner
        than MIN_HOLD after the last change."""
        want = self._keep(now, max(wants, key=lambda w: w.priority))
        name = want.name
        # on the ground or on bad legs there is no running
        if name in _RETREATS:
            if self.actor.brain.grabbed:
                name = "guard_body"
            elif name != "crawl_away" and (self.down() or not self.legs_carry()):
                name = "crawl_away"
        elif name in ("guard_head", "guard_body", "brace") and self.distress.lies:
            name = "shield"         # he covers himself where he lies
        key = (name, want.target)
        current = self._intent
        strength = self._strength()
        if key == (current.name, current.target):
            self._pending = None
            current = current._replace(direction=want.direction or current.direction, strength=strength)
        else:
            if key != self._pending:
                self._pending, self._pending_at = key, now
                dread = self.dread.get(self.arena.tool_id, 0.0)
                slow = HOLLOW_SLOW if self.mood == "hollow" else 1.0
                self._pending_wait = (want.delay * (1.0 - DREAD_HASTE * dread) * slow
                                      * self.arena.rng.uniform(*JITTER))
            if now - self._pending_at >= self._pending_wait and now - self._changed_at >= MIN_HOLD:
                direction = want.direction
                if not direction and name in _RETREATS:
                    direction = -self.actor.body.facing
                current = Intent(name, direction, want.target, strength)
                self._changed_at = now
                self._pending = None
                if name in KEEPS and name != self._kept:
                    self._kept, self._keep_until = name, now + self._patience(name)
                    self._keep_most = now + KEEP_MOST * self._patience(name)
                elif self._kept and name != self._kept and not (self._kept == "beg" and name in ON_KNEES):
                    if self._kept == "beg":
                        self._beg_again = now + BEG_PAUSE
                    self._kept = None
                if name == "beg":
                    self._say(now, "beg")
        self._intent = self.actor.brain.intent = current

    def _patience(self, name):
        """How long (s) he keeps to one of KEEPS."""
        return KEEPS[name] * (1.0 + KEEP_FEAR * self.fear)

    def _keep(self, now, want):
        """The want he acts on, given that he keeps to what he is at (KEEPS)."""
        kept = self._kept
        if kept is None or self.actor.brain.grabbed:
            return want
        ends = want.priority in OVERWHELMS
        threat = THREAT <= want.priority < REFLEX and not ends
        if want.priority >= REFLEX or threat and self._mood >= MOODS.index("scared"):
            self._keep_until = min(now + self._patience(kept), self._keep_most)
        kneels = kept == "beg" and want.name in ON_KNEES
        if ends or now >= self._keep_until:
            # (what he does on his knees would keep him on them)
            return Want(0, "idle", RELAX) if kneels else want
        if want.priority >= THREAT if kneels else want.priority >= REFLEX and kept != "beg":
            return want
        return Want(THREAT, kept, RELAX, want.direction)

    def _strength(self):
        weak = HOLLOW_STRENGTH if self.mood == "hollow" else 1.0
        return weak * (0.5 + 0.5 * self.actor.injury.blood)

    # --- face -----------------------------------------------------------------------------
    def _startle(self, now):
        if now - self._startled_at >= STARTLE_GAP:
            self._startled_at = now
            self._startled_until = now + self.arena.rng.uniform(*STARTLE_TIME)

    def _look(self, now):
        brain, rng = self.actor.brain, self.arena.rng
        if now >= self._blink_at:
            self._blink_until = now + BLINK_TIME
            self._blink_at = now + (BLINK_TIME * 2.5 if rng.random() < DOUBLE_BLINK
                                    else rng.uniform(*BLINK_EVERY))
        brain.mood = self.mood
        brain.startled = now < self._startled_until
        brain.blinking = now < self._blink_until

    # --- speech ---------------------------------------------------------------------------
    def _talk(self, now, was, hurt, threat, bomb, threatened):
        """Speak of what just happened, the most important first (the pause after a line
        silences the rest)."""
        brain = self.actor.brain
        if self.line and (now >= self.line[1] or self.actor.injury.gagged):
            self.line = None
        if self._welcome:
            self._say(now, self._welcome)
            self._welcome = None
            self.arena.memory.met = True
        if was == "ko":
            self._say(now, "woke", urgent=True)
        if brain.stun > 0 or brain.consciousness < 40.0:
            self._say(now, "dazed")
            return
        if bomb:
            self._say(now, "bomb", urgent=True)
        if hurt:
            self._say(now, "hit", urgent=True)
        if brain.grabbed and was != "grabbed":
            self._say(now, "held", urgent=True)
        ache = self.distress.speaks(now)
        if ache:
            self._say(now, ache, urgent=ache in ("burning", "pull", "air"))
            self._alone_at = now + ALONE_AFTER
        if threat:
            own = "tool.%s" % self.arena.tool_id
            tool_first = POOLS.get(own) and now - self._said_at.get(own, -1e9) >= SAME_CAUSE_GAP * 3
            aimed = "aim" if self.arena.tool_id in GUNS + BURNS else "raised"
            self._say(now, own if tool_first and self._mood < len(MOODS) - 1 else aimed)
        if hurt or threatened or brain.grabbed or self.arena.pressing:
            self._alone_at = now + ALONE_AFTER
        elif now >= self._alone_at:
            self._say(now, "alone")
            self._alone_at = now + self.arena.rng.uniform(*ALONE_EVERY)

    def _say(self, now, cause, urgent=False):
        """Say a line about cause, if he is able to, it is his turn and he has one that he
        has not used lately."""
        if self.actor.brain.state in ("ko", "broken") or self.actor.injury.mute:
            return
        if self.distress.faint and cause not in LAST_WORDS:
            return
        if now < self._quiet_until and not (urgent and now - self._line_at >= INTERRUPT_AFTER):
            return
        if now - self._said_at.get(cause, -1e9) < SAME_CAUSE_GAP:
            return
        pool = pool_for(cause, TIERS[self._mood], self.stage)
        fresh = [i for i in pool if i not in self._recent]
        if not fresh:
            return
        rng = self.arena.rng
        line_id = rng.choice(fresh)
        text = LINES[line_id]
        until = now + LINE_BASE + LINE_PER_CHAR * len(text)
        self.line = (text, until)
        self._line_at = now
        self._quiet_until = until + rng.uniform(*TALK_PAUSE)
        self._said_at[cause] = now
        self._recent.append(line_id)
        head = self.actor.body.bone("head")
        self.arena.emit("say", head.b.x, head.b.y, source=line_id)

    def vanish(self):
        """Nobody is in there (papa.arena.Arena.set_will): he wants, fears, says and learns nothing of this."""
        body, brain = self.actor.body, self.actor.brain
        self._felt = brain.total_damage
        self._bone_damage = {b.name: b.damage for b in body.bones}
        self.fear, self._state = 0.0, brain.state
        self._intent = brain.intent = IDLE
        self._pending = self.line = self._kept = self._hit = brain.nursing = None
        self.distress.reset()
        self._hit_until = self._flinch_until = self._startled_until = 0.0
        self._aimed = self._hovered = brain.startled = brain.blinking = False

    def since_hurt(self):
        """s since he was last hurt."""
        return self.arena.now - self._hurt_at

    def hold(self, text=None, seconds=0.0):
        """Break off what he was saying; text: what he says instead, for this long (papa.onlooker)."""
        now = self.arena.now
        self.line = (text, now + seconds) if text else None
        self._line_at, self._quiet_until = now, now + seconds + TALK_PAUSE[0]
