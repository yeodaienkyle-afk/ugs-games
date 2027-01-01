"""The dad's will: pain, adrenaline, consciousness and a state machine that set how hard his muscles try
(effort 0..1) and which face he shows. Defenceless but trying (spec §7).

Pain has two parts: a hit stings at once and that passes, down to what his wounds give (ache, from
papa.pain), which stays as long as they do. Adrenaline hides much of it at first and holds him up; as it
wears off the whole of it arrives. Pain makes him weak, never limp: what he falls by is how hard a hit
shook him (jolt). Consciousness comes back only as far as his body lets it (clearest, from papa.injury).
papa.mind decides what he wants to do and sets the brain's intent and expression.

Calling convention (the game does exactly what tests/test_behaviour.py's run() does):
once per rendered frame, with the game clock `now` (s) and the frame time `dt` (s),
    frame(world, body, brain, now, dt, before_step=grab_hook)
Tools call brain.on_hit / on_grab / on_release when those happen, with the same clock.
Nothing here reads the wall clock.

The numbers (pain, consciousness, total_damage, state, face) are plain attributes so the
status strip and the later Mind view can read them.
"""

import collections

# What he wants to do now. The mind (papa.mind) sets brain.intent, the motion (papa.motion)
# acts it out. direction: -1, 0 or +1 in room x; target: a bone name or None; strength 0..1.
Intent = collections.namedtuple("Intent", "name direction target strength", defaults=(0, None, 1.0))
INTENTS = ("idle", "brace", "flinch", "guard_head", "guard_body", "hold_part", "back_away",
           "flee", "crawl_away", "beg", "curl", "ward_off", "surrender", "shrink", "fend", "shield",
           # because of his wounds (papa.distress): on his feet, then on the ground
           "double_over", "stagger", "limp_off", "panic", "burnt",
           "kneel_down", "take_knee", "sit_down", "prop_up", "lie_down", "huddle", "writhe", "fade", "roll")
IDLE = Intent("idle")

STATES = ("standing", "limp", "recovering", "grabbed", "ko", "broken")

# How far his act has cracked, calmest first (papa.mind moves him along it).
MOODS = ("arrogant", "wary", "scared", "pleading", "hollow")

PAIN_PER_DAMAGE = 0.5
PAIN_FADE = 15.0            # per s, of the sting of a hit
PAIN_COMES = 25.0           # per s, up to what his wounds give
AGONY_FROM = 50.0           # pain of his wounds from which it makes him weak ...
AGONY = 0.35                # ... and how much of his effort the worst takes
RUSH_PER_DAMAGE = 1.0 / 500.0       # adrenaline of a hit: a pistol shot in the trunk gives most of it
RUSH_LASTS = 45.0           # s in which all of it wears off
RUSH_DULLS = 0.45           # share of a small pain that all of it hides ...
AGONY_THROUGH = 4           # ... and the higher this power, the longer a greater one is hidden too
RUSH_LIFTS = 0.5            # share of the effort he lacks that it makes up for
CONSC_PER_DAMAGE = 0.15     # of a knock to the head
FRAIL_PER_DAMAGE = 0.06     # of a hit anywhere, on a frail body
CONSC_RECOVER = 8.0         # per s once no hit for RECOVER_AFTER
RECOVER_AFTER = 2.0         # s
BLACKOUT_PER = 0.1          # s out cold per point of consciousness a blow takes beyond the last
BLACKOUT_MAX = 12.0         # s; only then does consciousness start to come back
FOG_SLOWS = 0.5             # full concussion: this much of the recovery rate is lost ...
FOG_DIMS = 35.0             # ... and consciousness comes back to this much below 100
LIMP_TIME = 0.6             # s of zero effort after a heavy hit (or being dropped)
RAMP_TIME = 1.5             # s from zero to full effort after that
BACK_STILL, BACK_RAMP = 1.5, 1.5  # s he lies once his soul is back, and s to full effort from there
LIMP_FULL_JOLT = 150.0      # a jolt this hard gets the whole LIMP_TIME; lighter ones less
LIMP_FROM = 50.0            # a lighter one only makes him stagger
RAMP_MIN_SCALE = 0.35       # a light one's ramp is at least this fraction of RAMP_TIME
STAGGER = 0.5               # share of his effort that a jolt of just under LIMP_FROM costs him ...
STAGGER_TIME = 0.4          # ... for so many s
GRABBED_EFFORT = 0.15       # weak flailing while held
WAKE_AT = 30.0              # consciousness at which a KO ends
BREAK_DAMAGE = 1500.0       # total damage at which a frail body breaks (soul leaves)

# Every face he can show: the art's head_<name>.png / face_<name>.png names (art README).
# pick_face uses all but "dead", which is for the story: he dies with the face he had. The order is the
# owner's faces_sheet.png, which tools/cut_art.py cuts in this order.
FACES = ("neutral", "angry", "scared", "pain_light", "pain_heavy", "crying", "begging",
         "shocked", "dazed", "unconscious", "dead", "despair", "blink")
# The face he blinks with: the same one with its eyes shut. A face that is not here does not blink.
SHUT = {"neutral": "blink", "scared": "scared_blink", "crying": "scared_blink", "despair": "despair_blink"}
EVERY_FACE = FACES + tuple(sorted(set(SHUT.values()) - set(FACES)))

# face thresholds (pick_face)
FACE_PAIN_HEAVY = 70.0
FACE_PAIN_LIGHT = 25.0
FACE_DAZED_BELOW = 40.0
FACE_CRYING_DAMAGE = 400.0
FACE_FOG = 0.5              # concussion that shows


def pick_face(state, pain, consciousness, total_damage, grabbed=False, mood=MOODS[0],
              intent="idle", startled=False, blinking=False, stunned=False):
    """Face name (one of EVERY_FACE) of a living brain's state and what is on his mind. Pure function."""
    face = _open_face(state, pain, consciousness, total_damage, grabbed, mood, intent, startled, stunned)
    return SHUT.get(face, face) if blinking else face


def _open_face(state, pain, consciousness, total_damage, grabbed, mood, intent, startled, stunned):
    if state == "ko":
        return "unconscious"
    if pain >= FACE_PAIN_HEAVY:
        return "pain_heavy"
    if startled:
        return "shocked"
    if stunned or consciousness < FACE_DAZED_BELOW:
        return "dazed"
    if intent == "beg":
        return "begging"
    if mood == "hollow":
        return "despair"
    if mood == "pleading" or total_damage >= FACE_CRYING_DAMAGE:
        return "crying"
    if pain >= FACE_PAIN_LIGHT:         # it may last as long as he does: what he makes of it shows first
        return "pain_light"
    threatened = grabbed or state == "grabbed" or intent != "idle" or total_damage > 0
    if mood == "arrogant":
        return "angry" if threatened else "neutral"
    return "scared" if threatened or mood == "scared" else "neutral"


class Brain(object):
    def __init__(self, body):
        self.body = body
        self.pain = 0.0             # 0..100
        self.consciousness = 100.0  # 0..100
        self.total_damage = 0.0
        self.state = "standing"
        self.grabbed = False
        self.struggle_enabled = True
        self.will = True            # somebody is in there (papa.arena.Arena.set_will)
        self.effort = 1.0           # last value update() returned
        self.footing = False        # he stands on his feet (papa.motion, every frame)
        # written by papa.mind every frame
        self.intent = IDLE
        self.nursing = None         # what his hands do about his wounds: papa.distress.Nursing, or None
        self.mood = MOODS[0]
        self.startled = False
        self.blinking = False
        self.stun = 0.0             # s of helplessness left (papa.injury)
        # frail: enough harm in all breaks him, and much of it at once knocks him out (the Minimal level,
        # where nothing inside him is hurt). Else only a cause kills him (papa.injury), and only a knock to
        # the head, or what papa.injury takes from him, puts him out.
        self.frail = True
        self.empty = False          # his soul is not in it: a new body before he is back (papa.soul), or one that
                                    # died with his will switched off (papa.arena.Arena.set_will)
        self.stands = False         # ... but it keeps its feet, as one without a will does
        self.deathless = False      # nothing breaks him (papa.serums): what would puts him out for a while at most
        # written by papa.injury every frame
        self.fog = 0.0              # 0..1: concussion
        self.breath = 1.0           # 0..1: less when winded or with broken ribs; scales the effort
        self.ache = 0.0             # 0..100: the pain his wounds give now, before adrenaline
        self.clearest = 100.0       # 0..100: how far his consciousness can come back
        self.blackout = 0.0         # s before consciousness starts to come back
        self.adrenaline = 0.0       # 0..1: dulls what he feels and keeps him on his feet, until it wears off (rush)
        self._last_face = "neutral"     # his expression as of the last frame he lived
        self._shown = None              # a face put on him from outside (show)
        self._sting = (0.0, 0.0, None)      # what he has felt of hits since the last take_sting(); the worst of them, and where it was
        self._last_hit = None       # clock of the last hit; None = never hit
        self._ramp_from = None      # clock when effort starts rising again; None = rested
        self._ramp_time = RAMP_TIME
        self._stagger = (-STAGGER_TIME, 0.0)    # (clock, share of his effort) of the last lighter jolt

    @property
    def face(self):
        """What he shows. Once he is broken that is the last expression he had."""
        if self.state == "broken":
            return self._last_face
        return self._shown if self._shown and self.state != "ko" else self._expression(self.blinking)

    def show(self, face):
        """Hold this face until told otherwise (None: his own again): papa.onlooker."""
        self._shown = face
        self._keep_face()

    def _keep_face(self):
        """The face he would die with now. A blink is no expression to die with."""
        if self.state != "broken":
            shown = self._shown if self._shown not in SHUT.values() and self.state != "ko" else None
            self._last_face = shown or self._expression(False)

    def _expression(self, blinking):
        if self.empty:
            return "unconscious"
        if not self.will:
            return "unconscious" if self.state == "ko" else "neutral"
        return pick_face(self.state, self.pain, self.consciousness, self.total_damage, self.grabbed,
                         self.mood, self.intent.name, self.startled, blinking,
                         self.stun > 0 or self.fog >= FACE_FOG)

    # --- events (from tools) --------------------------------------------------------------
    def on_hit(self, now, damage, head=None, jolt=None, at=None):
        """damage: what he feels of a hit, already weighted by body part (papa.damage.trauma).
        jolt: how much it shakes him (papa.injury.Injury.on_felt); None: as much as he feels.
        head: (the part of damage that hit his head, that part as his consciousness takes it: a head
        has weak spots). What it takes beyond his last consciousness keeps him out for longer.
        at: (bone name, its speed in room x), if it is somewhere on him."""
        if self.state == "broken":
            return
        damage = max(0.0, float(damage))
        self.total_damage += damage
        felt = self._feels(min(100.0, damage * PAIN_PER_DAMAGE))
        self.pain = min(100.0, self.pain + felt)
        whole, worst, where = self._sting
        self._sting = (whole + felt, felt, at) if at and felt > worst else (whole + felt, worst, where)
        self.rush(damage * RUSH_PER_DAMAGE)
        share, knock = head or (0.0, 0.0)
        left = self.consciousness - knock * CONSC_PER_DAMAGE
        if self.frail:
            left -= (damage - share) * FRAIL_PER_DAMAGE
        self.consciousness = max(0.0, left)
        self.blackout = max(self.blackout, min(BLACKOUT_MAX, -left * BLACKOUT_PER))
        self._last_hit = now
        jolt = damage if jolt is None else jolt
        if jolt >= LIMP_FROM:
            k = min(1.0, jolt / LIMP_FULL_JOLT)
            self._go_limp(now, LIMP_TIME * k, RAMP_TIME * max(RAMP_MIN_SCALE, k))
        elif jolt * STAGGER / LIMP_FROM > self._staggers(now):
            self._stagger = (now, jolt * STAGGER / LIMP_FROM)
        self._settle(now)

    def take_sting(self):
        """(0..: the pain of every hit since the last call, together; where the worst was: see on_hit's at): papa.throes,
        every frame."""
        (whole, _, where), self._sting = self._sting, (0.0, 0.0, None)
        return whole, where

    def harm(self, damage):
        """Harm that comes slowly: no hit, so it brings no jolt and no adrenaline."""
        self.total_damage += damage
        if self.frail:
            self.consciousness = max(0.0, self.consciousness - damage * FRAIL_PER_DAMAGE)

    @property
    def hollow(self):
        """Nothing moves it."""
        return self.empty and not self.stands

    def come_back(self, now):
        """His soul is back in him, softly. Down, he lies a moment and takes his time getting up."""
        self.empty = False
        if not self.body.upright():
            self._go_limp(now, BACK_STILL, BACK_RAMP)
        self._settle(now)

    def rush(self, amount):
        """Adrenaline: so much more of it."""
        self.adrenaline = min(1.0, self.adrenaline + amount)

    def black_out(self, seconds):
        """Out cold, for so long at least."""
        self.consciousness = 0.0
        self.blackout = max(self.blackout, seconds)

    def mend(self, share):
        """So much of what was done to him is undone (papa.mending)."""
        left = 1.0 - share
        self.pain, self.total_damage, self.blackout = self.pain * left, self.total_damage * left, self.blackout * left
        self.consciousness += (100.0 - self.consciousness) * share

    def revive(self, empty):
        """A broken body lives again, out cold. empty: his soul is still on its way to it (papa.soul)."""
        self.state, self.empty = "ko", empty
        self.consciousness, self.stun, self.adrenaline = 0.0, 0.0, 0.0
        self._ramp_from = None

    def _feels(self, pain):
        """What adrenaline leaves him to feel of a pain, 0..100. Agony gets through: no man is numb to burning."""
        return pain * (1.0 - RUSH_DULLS * self.adrenaline * (1.0 - (pain / 100.0) ** AGONY_THROUGH))

    def _staggers(self, now):
        at, share = self._stagger
        return share * max(0.0, 1.0 - (now - at) / STAGGER_TIME)

    def on_grab(self, now):
        self.grabbed = True
        self._settle(now)

    def on_release(self, now):
        self.grabbed = False
        self._go_limp(now, LIMP_TIME, RAMP_TIME)    # dropped or thrown: then he tries again
        self._settle(now)

    def _go_limp(self, now, limp, ramp):
        """No effort for limp s, then ramp s back to full. Never cuts short a longer one."""
        until = now + limp
        if self._ramp_from is not None and now < self._ramp_from + self._ramp_time:
            until = max(until, self._ramp_from)
            ramp = max(ramp, self._ramp_time)
        self._ramp_from, self._ramp_time = until, ramp

    # --- per frame ------------------------------------------------------------------------
    def update(self, now, dt):
        """Advance pain, adrenaline and consciousness by dt; returns the effort for this frame."""
        if self.state != "broken":
            self.adrenaline = max(0.0, self.adrenaline - dt / RUSH_LASTS)
            ache = self._feels(self.ache)
            self.pain = max(ache, self.pain - PAIN_FADE * dt) if self.pain > ache else min(ache, self.pain + PAIN_COMES * dt)
            out, self.blackout = self.blackout > 0.0, max(0.0, self.blackout - dt)
            if not out and (self._last_hit is None or now - self._last_hit >= RECOVER_AFTER):
                gain = CONSC_RECOVER * (1.0 - FOG_SLOWS * self.fog) * dt
                clearest = max(self.consciousness, min(self.clearest, 100.0 - FOG_DIMS * self.fog))
                self.consciousness = min(clearest, self.consciousness + gain)
        self._settle(now)
        if self.state != "broken":
            self._keep_face()
        self.effort = self._effort(now)
        return self.effort

    def _settle(self, now):
        """Pick the state from the numbers and the body."""
        if self.state == "broken":
            return
        headless = not self.body.has_head()
        if not self.deathless and (headless or self.frail and self.total_damage >= BREAK_DAMAGE):
            self.state = "broken"
            return
        if headless:                # his body lives on, and nobody steers it
            self.consciousness, self.state = 0.0, "ko"
            return
        if self.state == "ko":
            if self.consciousness < WAKE_AT:
                return
            self._ramp_from, self._ramp_time = now, RAMP_TIME   # wakes and starts trying at once
            self.state = "recovering"
        if self.consciousness <= 0.0:
            self.state = "ko"
        elif self.grabbed:
            self.state = "grabbed"
        elif not self.struggle_enabled or self.stun > 0 or self.hollow:
            self.state = "limp"
        elif self._ramp_from is not None and now < self._ramp_from:
            self.state = "limp"
        elif self._ramp(now) >= 1.0 and self.body.upright():
            self.state = "standing"
        else:
            self.state = "recovering"

    def _ramp(self, now):
        if self._ramp_from is None:
            return 1.0
        return max(0.0, min(1.0, (now - self._ramp_from) / self._ramp_time))

    def _effort(self, now):
        if not self.struggle_enabled or self.state in ("broken", "ko") or self.stun > 0 or self.hollow:
            return 0.0
        if self.state == "grabbed":
            if self.will:
                return GRABBED_EFFORT
            if not self.footing:
                return 0.0          # nobody struggles: a hand on him is nothing to him until it has him off his feet
        mind = self.consciousness / 100.0
        able = mind * self.breath
        if self.will:               # with nobody in there nothing hurts and nothing drives him
            able *= 1.0 - AGONY * max(0.0, self._feels(self.ache) - AGONY_FROM) / (100.0 - AGONY_FROM)
            able += RUSH_LIFTS * self.adrenaline * (mind - able)
        return self._ramp(now) * (1.0 - self._staggers(now)) * able
