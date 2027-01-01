"""How he moves: balance, steps, falls, getting up, walking, crawling and the poses of what he
wants to do (brain.intent).

Pure simulation (no Ren'Py). A system of papa.arena (see its doc for the hooks).

His muscles are two kinds of force, and no other:
- internal: each point is pulled toward its place in the current pose (papa.poses). The sum
  of these pulls is removed, so they bend him but never carry or move him.
- the ground's: what the floor gives through the parts that touch it. It is one force from a
  centre of pressure, which stays between the outermost contacts, through his centre of mass,
  and it can only push up. So with his capture point (where he would have to stand to stop)
  outside his feet, nothing holds him: he steps, or he falls.
Without a contact there is no ground force, only joint motors, which keep his momentum.

Modes: "stand" (balance, recovery steps, walking), "fall", "down", "rise" (on the way from one
state to another, on the ground: getting up, kneeling down, begging, curling up; see WAYS),
"crawl" (on hands and knees, or on his seat), "limp" (no effort: nothing is added at all).

His hands and his wounds are apart from that: brain.nursing (papa.distress) says what they are at, and in
every mode each arm that can goes there (_reach_for), as far as what he does leaves it free (HANDS_LEFT).
What pain does to him against his will, and every movement that is not steady (shaking, writhing, flailing), comes from
papa.throes: nothing here swings by a clock.

He lies the way he fell. The picture is flat, so rolling over would be a mirror image in one
frame: he never does it, and does what he wants from his back or his front. Looking the other
way is a mirror image too, and only a man upright on his feet or knees does it (_face).
"""
import collections
import math

from papa import poses, swimming, throes
from papa.physics import CONTACT_SLOP, GRIP, STEP, angle_correct, prev_rel_angle, rel_angle, wrap

# effort (brain.effort, 0..1) he needs
STAND_EFFORT = 0.25         # to stay on his feet
RECOVER_EFFORT = 0.55       # to catch himself on his feet again after a drop
RISE_EFFORT = 0.45          # to start getting up
LEG_CARRIES = 0.3           # injury strength below which a leg carries no weight

CONTACT = 4.0               # px: a point this close to the floor touches it
FLAT = 2.5                  # px: a foot this near its place on the floor can be planted
HEEL, TOE = 12.0, 10.0      # px the sole reaches behind the ankle and past the toe point

SEAT = 0.16                 # a pose with its hips no higher than this (of standing) sits or lies
PROPPED = 30.0              # px: lying back, a neck this far above his hips has his arms under it: he sits
HEAD_DOWN = 40.0            # px: hips this far above the neck are not lying

# muscles
KP, KD = 420.0, 30.0        # 1/s^2, 1/s: the pull of a point toward its place in the pose
ARM_TURN = math.radians(80) # the furthest ahead of itself an arm is pulled round its shoulder
ARM_SOFT = 0.55             # arms are pulled more loosely than legs and torso
SETS_DOWN, BRAKES = 200.0, 60.0      # px/s at which he puts an arm down on the floor, and 1/s of what is faster than that
PULL_MAX = 6.0              # x gravity: the hardest muscles pull one point
SWING_STIFF = 7.0           # the pull on a foot he swings, over that on the rest of him
SWING_MOST = 3.0            # ...but it is at most this many times as hard: a foot that catches on something does not throw him
MOTOR_P, MOTOR_D = 0.035, 0.16      # joint motors (no ground): per step
MOTOR_MAX = 0.05            # rad per step
ARM_FAST = 700.0, 0.09       # the fastest he moves an arm: px/s past the rest of him, and rad per step of one joint (11 a second)
MEETS = 0.08                # s before a hand is on the floor in which he only holds that arm: he meets the floor, he does not hit it

LIFT = 20.0                 # px: how high a foot goes that he puts elsewhere to get up or down
LIFT_STIFF = 2.0            # ...and the pull on it, over that on the rest of him

# ground force
HEIGHT_P, HEIGHT_D = 260.0, 30.0    # holding the height of the centre of mass
MAX_LIFT = 2.4              # x gravity: the hardest the legs push
BALANCE_P = 1.6             # how far past the capture point the pressure goes
HAUL = 2.5                  # px of leg stretch that breaks a planted foot's hold
LIFTS, LIFTS_FOR = 1.05, 0.2        # x his weight: a hand that pulls him up harder than that, for so many s, lifts him
TENSE_FOR = 1.6             # s that his muscles take to let go when he is knocked out, if they are tense at all ...
TENSE = 0.5                 # ... which they are in this share of all knockouts
THROWN = 200.0              # px/s: a limp body faster than this is left to the physics
TRUNK_UP = 60.0             # px: a limp body's neck this far above its pelvis tips over ...
TIPS = 600.0                # ... driven by px/s^2 ...
TIPS_MORE = 1.0             # ... his trunk by this share of it more for every s he still balances ...
SQUAT_TIPS = 5.0            # ... or by this share, with neither his seat nor his trunk down ...
TIPS_OVER = 60.0            # px/s: ... until his neck goes over his pelvis this fast: from there he falls by himself ...
HIPS_UP, SLIPS = 40.0, 3000.0       # px: hips this high on his feet alone; px/s^2 with which those slip away, and hands
CARRY = 0.25                # ... if they carry this share of him: what lies over an item stays there
TIPS_FOR = 2.5              # ... for s at most: then something holds him, and he stays
FLAIL = 3.0                 # s he kicks about in the air before he tires
FRICTION = 1.0              # x gravity: the largest sideways force (rising, crawling)
SKIDS = 14.0                # px/s: what holds him up and slides this fast the way he pushes himself has no grip left ...
SKID_OVER = 0.06            # ... on the average of so many s: a foot that catches and slips by turns does not hold him
CATCH = 12.0                # px the capture point is past his knees when his hands go down
GROUND_BRACE = 110.0        # px: see Motion._pull

# falling: he gives up beyond these
FALL_TILT = math.radians(58)
FALL_PAST = math.radians(25)        # ...or, bent over, this much further than he means to
FALL_OUT = 62.0             # px the capture point is past the support
FALL_SPEED = 380.0          # px/s of the centre of mass
AT_REST = 70.0              # px/s: slower than this, on the floor, he is down ...
LAIN = 0.5                  # s ... or once he has lain there for so long: the arms that break his fall push him along the floor
LIES = 0.45                 # s he lies there before he gets up ...
STIRS = (0.9, 1.0)          # ... and when he comes to in a heap: s, and how firmly he straightens himself out by their end
FALL_SEES, FALL_SURE = 0.2, 0.35    # s ahead that he feels where his trunk goes, and rad there that change his mind
FALL_HIPS = 0.6             # hips lower than this fraction of standing

# steps
STEP_OUT = 3.0              # px past the support that calls for a step
STEP_TIME = 0.17            # s of a recovery step
STEP_LIFT = 16.0            # px
STRIDE_MAX = 90.0           # px between the ankles
TURN_DELAY = 0.12           # s he goes backward before he turns the way he goes
WATCH_DELAY = 0.8           # s the cursor is behind him before he turns to it
KNEEL_WATCH_DELAY = 1.6     # ...and on his knees
TURN_GAP = 0.8              # s from a turn to the next, at least, to go another way
WATCH_GAP = 2.5             # ...and to watch the cursor
MAX_STUMBLE = 4             # recovery steps before he gives in
CALM = 0.5                  # s without a step that ends a stumble

# What he takes before he gives in and falls (see FALL_OUT, FALL_SPEED, MAX_STUMBLE, STEP_TIME, STRIDE_MAX). With nobody
# in there his body does nothing but keep its balance, so it is better at it: nothing startles it.
Balance = collections.namedtuple("Balance", "tilt out speed stumble step stride")
BALANCE = Balance(FALL_TILT, FALL_OUT, FALL_SPEED, MAX_STUMBLE, STEP_TIME, STRIDE_MAX)
BALANCE_EMPTY = Balance(math.radians(75), 100.0, 560.0, 12, 0.12, 115.0)

# How he gets from one state to the next. A state is the way he is now ("feet", "knees",
# "seat", "back", "front": see Motion._posture) or a phase he has finished (PHASES). From each,
# the next phase on the way to what he is after: to stand, to be on his knees, to crawl, to curl up,
# to sit, to lay himself down, or to drop from his knees; None: he is there. What leads down leads up the other
# way round, so he can change his mind anywhere. A front view has no depth to be on all fours in, so it props itself up
# sideways and gets a knee under it (tipped poses).
WAYS = {
    "side": {
        "stand": {"front": "prone", "prone": "fours", "cower": "fours", "fours": "lunge", "haunches": "fours",
                  "back": "gather", "ball": "gather", "gather": "sit",
                  "seat": "sit", "nurse": "sit", "sit": "heel", "heel": "lunge",
                  "knees": "lunge", "kneel": "lunge", "beg": "lunge",
                  "lunge": "rise", "feet": "rise"},
        "knees": {"front": "prone", "prone": "fours", "cower": "haunches", "fours": "haunches", "haunches": "kneel",
                  "back": "gather", "ball": "gather", "gather": "sit",
                  "seat": "sit", "nurse": "sit", "sit": "heel", "heel": "kneel",
                  "feet": "lunge", "rise": "lunge", "lunge": "kneel",
                  "knees": "beg", "kneel": "beg", "beg": "beg"},
        "crawl": {"back": "gather", "ball": "gather", "gather": "sit",
                  "seat": "sit", "nurse": "sit", "sit": "heel", "heel": "fours",
                  "feet": "lunge", "rise": "lunge", "lunge": "kneel",
                  "knees": "fours", "kneel": "fours", "beg": "fours", "haunches": "fours"},
        "curl": {"front": "cower", "prone": "cower", "cower": "cower", "fours": "cower", "haunches": "cower",
                 "back": "ball", "gather": "ball", "ball": "ball", "seat": "ball", "sit": "ball",
                 "nurse": "ball",
                 "heel": "cower",
                 "feet": "lunge", "rise": "lunge", "lunge": "kneel",
                 "knees": "cower", "kneel": "cower", "beg": "cower"},
        "sit": {"front": "prone", "prone": "fours", "cower": "haunches", "fours": "haunches", "haunches": "kneel",
                "back": "gather", "ball": "gather", "gather": "sit",
                "seat": "sit", "sit": "nurse", "nurse": "nurse",
                "feet": "lunge", "rise": "lunge", "lunge": "heel", "knees": "heel", "kneel": "heel", "beg": "heel",
                "heel": "sit"},
        "lie": {"feet": "lunge", "rise": "lunge", "lunge": "kneel", "knees": "fours", "kneel": "fours", "beg": "fours",
                "haunches": "fours", "heel": "fours", "fours": "lowered", "prone": "lowered", "seat": "laid", "sit": "laid", "nurse": "laid"},
        "drop": {"feet": "lunge", "rise": "lunge", "lunge": "kneel"},
    },
    "front": {
        "stand": {"front": "lie", "lie": "prop", "prop": "knee", "slump": "prop", "knees": "knee",
                  "knee": "up", "plead": "up", "feet": "up"},
        "knees": {"front": "lie", "lie": "prop", "prop": "knee", "slump": "prop", "knees": "knee",
                  "feet": "knee", "up": "knee", "knee": "plead", "plead": "plead"},
        "crawl": {"feet": "knee", "up": "knee"},
        "curl": {"feet": "knee", "up": "knee"},
        "sit": {"front": "lie", "lie": "prop", "prop": "slump", "slump": "slump", "knees": "knee",
                "feet": "knee", "up": "knee", "knee": "prop", "plead": "prop"},
        "lie": {"feet": "knee", "up": "knee", "knee": "prop", "plead": "prop"},
        "drop": {"feet": "knee", "up": "knee", "knee": "prop", "plead": "prop"},
    },
}
# The rest go by what is like them: a state left out of a way goes on as this one does ...
LIKE = {"fends": "nurse", "propped": "nurse", "one_knee": "lunge"}
# ... and a way that ends elsewhere is another one but for these
ENDS = {
    "side": {"fend": ("sit", {"sit": "fends", "nurse": "fends", "propped": "fends", "fends": "fends"}),
             "prop": ("sit", {"sit": "propped", "nurse": "propped", "propped": "propped", "fends": "propped"}),
             "knee": ("stand", {"lunge": "one_knee", "one_knee": "one_knee", "feet": "lunge", "rise": "lunge"})},
    "front": {"fend": ("sit", {}), "prop": ("sit", {}), "knee": ("knees", {})},
}
for _view, _ways in WAYS.items():
    for _way, (_from, _ends) in ENDS[_view].items():
        _ways[_way] = dict(_ways[_from], **_ends)
    for _table in _ways.values():
        for _state, _like in LIKE.items():
            if _like in _table:
                _table.setdefault(_state, _table[_like])
ON_HIS_BACK = ("back", "gather", "seat", "sit", "ball", "nurse", "fends", "propped")
WAY_OF = {"beg": "knees", "crawl_away": "crawl", "curl": "curl", "huddle": "curl", "kneel_down": "knees", "sit_down": "sit",
          "fend": "fend", "prop_up": "prop", "take_knee": "knee",
          "lie_down": "lie", "writhe": "lie", "shield": "lie", "fade": "drop", "roll": "drop"}     # intent -> way, else "stand"

# intent name -> (pose, speed px/s of walking in intent.direction, faces that way)
UPRIGHT_INTENTS = {
    "idle": (poses.STAND, 0.0, 0), "brace": (poses.BRACE, 0.0, 0), "flinch": (poses.FLINCH, 0.0, 0),
    "guard_head": (poses.GUARD_HEAD, 45.0, -1), "guard_body": (poses.GUARD_BODY, 45.0, -1),
    "hold_part": (poses.HOLD_PART, 0.0, 0), "back_away": (poses.BACK_AWAY, 80.0, -1),
    "flee": (poses.FLEE, 215.0, 1),
    "ward_off": (poses.WARD_OFF, 40.0, -1), "surrender": (poses.SURRENDER, 25.0, -1), "shrink": (poses.SHRINK, 35.0, 1),
    "double_over": (poses.DOUBLED, 0.0, 0), "stagger": (poses.STAGGER, 75.0, 0), "limp_off": (poses.STAGGER, 70.0, 1),
    "panic": (poses.PANIC, 200.0, 1), "burnt": (poses.BURNT, 0.0, 0),
}
WAITS_FOR = 0.3             # fear from which he does not stand at ease any more
HANGS = -40.0               # px: a hand further below its shoulder than this swings as he walks; higher he holds it up
WALK_SPEED = 90.0           # px/s (Motion.walk)
SIDESTEP_MAX = 145.0        # px/s: facing the player he can only shuffle sideways
SIDESTEP = 50.0             # px gained by one shuffle

# phases: name -> (pose, seconds at full strength, what he plants, what stays where it is on the
# floor from the start: the first of these that he has; none: his weight stays where it is)
PHASES = {
    "prone": (poses.PRONE, 0.45, (), ()),
    "fours": (poses.ALL_FOURS, 0.7, ("ha",), ()),
    "gather": (poses.GATHER, 0.3, (), ()),
    "haunches": (poses.HAUNCHES, 0.5, ("ha",), ("anL", "anR")),
    "laid": (poses.LIE_BACK, 0.9, (), ()),
    "lowered": (poses.LET_DOWN, 0.9, ("ha",), ()),
    "sit": (poses.SIT, 0.8, ("footR", "footL"), ()),
    "heel": (poses.ON_HEEL, 0.7, ("footR",), ()),
    "kneel": (poses.KNEEL, 0.55, (), ("anL", "anR")),
    "lunge": (poses.LUNGE, 0.65, ("footR",), ("anL",)),
    "rise": (poses.STAND, 0.7, ("footR", "footL"), ("anR", "anL")),
    "beg": (poses.BEG, 0.6, (), ("anL", "anR")),
    "kneel_flinch": (poses.KNEEL_FLINCH, 0.18, (), ("anL", "anR")),
    "kneel_guard_head": (poses.KNEEL_GUARD_HEAD, 0.3, (), ("anL", "anR")),
    "kneel_guard_body": (poses.KNEEL_GUARD_BODY, 0.3, (), ("anL", "anR")),
    "kneel_hold": (poses.KNEEL_HOLD, 0.4, (), ("anL", "anR")),
    "kneel_ward": (poses.KNEEL_WARD, 0.35, (), ("anL", "anR")),
    "kneel_surrender": (poses.KNEEL_SURRENDER, 0.5, (), ("anL", "anR")),
    "one_knee": (poses.ONE_KNEE, 0.6, ("footR",), ("anL",)),
    "cower": (poses.COWER, 0.6, (), ("anL", "anR")),
    "ball": (poses.BALL, 0.5, (), ()),
    "nurse": (poses.HUNCHED, 0.8, (), ()),
    "fends": (poses.FENDS, 0.45, (), ()),
    "propped": (poses.PROPPED, 0.7, (), ()),
    "lie": (poses.SIDE_LIE, 0.3, (), ()),
    "prop": (poses.SIDE_PROP, 0.6, ("hip",), ()),
    "knee": (poses.SIDE_KNEE, 0.75, ("knee", "lead"), ()),
    "up": (poses.SIDE_STAND, 0.7, ("footR", "footL"), ("anR", "anL")),
    "plead": (poses.SIDE_BEG, 0.6, ("knee", "lead"), ()),
    "cover": (poses.SIDE_COVER, 0.3, ("knee", "lead"), ()),
    "slump": (poses.SIDE_HUNCHED, 0.6, ("hip",), ()),
}
TIPPED = ("lie", "prop", "knee", "plead", "cover", "up", "slump")
# on his knees he can do these without getting up: intent -> phase, in place of the begging one
ON_KNEES = {
    "beg": {"flinch": "kneel_flinch", "guard_head": "kneel_guard_head",
            "guard_body": "kneel_guard_body", "hold_part": "kneel_hold", "kneel_down": "kneel_hold",
            "ward_off": "kneel_ward", "surrender": "kneel_surrender"},
    "plead": {"flinch": "cover", "guard_head": "cover", "guard_body": "cover", "hold_part": "plead", "kneel_down": "plead",
              "ward_off": "cover", "surrender": "plead"},
}
BEGGING = {phase: beg for beg, others in ON_KNEES.items() for phase in [beg] + list(others.values())}
STAYS = tuple(BEGGING) + ("cower", "ball", "nurse", "slump", "fends", "propped", "one_knee")     # he stays in these until he wants something else
# sat on the floor he can do these without getting up
ON_SEAT = ("flinch", "guard_head", "guard_body", "hold_part", "double_over", "burnt", "ward_off", "surrender")
SEATED = ("sit", "fend", "prop")        # the ways that end there

# lying hurt (mode "down"). draws: px he draws his feet up and pushes them out again; arch: deg his trunk and head bend to
# and fro; moves, rests: s one such move takes and s he stays so (papa.throes.Drift); gain: of his joint motors; least: of
# all that, when it hurts least; works: 0..1, how fast it tires him; tosses: each move goes to the other side; rolls: deg he rocks to and fro over his round back,
# to put the fire out
Lying = collections.namedtuple("Lying", "draws arch moves rests gain least works tosses rolls", defaults=(False, 0.0))
LYING = {
    "lie_down": Lying(18.0, 8.0, (0.5, 1.4), (0.8, 5.0), 0.6, 0.3, 0.1),
    "writhe": Lying(64.0, 28.0, (0.22, 0.6), (0.0, 0.6), 1.25, 0.65, 1.0, True),
    "shield": Lying(14.0, 5.0, (0.3, 0.8), (0.6, 3.0), 1.0, 0.6, 0.1),
    "fade": Lying(4.0, 3.0, (1.5, 3.0), (3.0, 12.0), 0.12, 0.0, 0.0),
    "roll": Lying(26.0, 10.0, (0.3, 0.5), (0.0, 0.12), 1.4, 0.8, 0.3, True, 42.0),
}
LIFTS_KNEE, SHIN_UP = 0.45, 0.9      # px a foot comes off the floor for every px it is drawn up; on his face, deg his shin does

ONE_ARM = 0.65              # of the speed of his crawl, with a hand on a wound

CRAWL_RATE = 2.9            # rad per s of the cycle of his crawl, two moves of an arm each
WALL_ROOM = 16.0            # px between a wall and all of him, as he gets up beside it
OFF_FLOOR = 10.0            # px: a limb that should be this far above the floor it lies on is lifted off it ...
PEEL = CONTACT_SLOP + 0.4    # px, in one step

# his hands on a wound (brain.nursing)
HANDS_LEFT = {"guard_head": 0, "flinch": 0, "brace": 0, "curl": 0, "burnt": 0, "panic": 0,
              "surrender": 0, "shrink": 0, "fend": 0, "shield": 0, "ward_off": 1,
              "guard_body": 1, "beg": 1, "back_away": 1, "flee": 1, "crawl_away": 1}   # intent -> hands free for it; else both
ARM_HOLDS = 0.25            # injury strength below which an arm cannot do it
HOLD_GAIN = 1.6             # the pull on the arm that does, over that on legs and torso
DRAWN_TURN = 0.018          # rad per step, at most, that its elbow bends while he lies or hangs: faster it would hurt itself
PALMS = 7.0                 # px from the wound along the part, each way, where two hands lie on it
LYING_OUT = 0.5             # ...lying, on top of it: his elbows have the floor under them
NEAR_OUT, FAR_OUT = 0.0, 0.75       # side view: how far toward the front of the part, as a share of half its width
FACE_OUT = 0.65             # ...and his face is in front of his head
LET_GO = (30.0, 12.0)       # px a hand comes off it to be looked at: forward, up
SWAT = 26.0                 # px a hand that beats out a fire goes off it
QUICK, AT_ONCE = (0.09, 0.2), (0.0, 0.06)       # s of one move of an arm that beats or flails, and s till the next
FOLD_RATE = 1.7             # per s: how fast he bends to bring a hand within reach
FOLD_WALKS, STEADY = 0.45, 25.0     # as far as he bends while he moves, faster than so many px/s: further he would pitch over
FOLD_ROOM = (3.0, 14.0)     # px of arm to spare: with less he bends on, with more he straightens up
CARRIED = 0.6               # strength an arm has while the other holds it, as a share of the other's
AT_IT = 24.0                # px: a hand this near its place is there
SHIVER = (1.7, 6.5)         # deg, Hz: cold with loss of blood ...
SHAKES = (0.7, 8.0)         # ... and with pain or fear, at their worst
ROCK = (15.0, 0.45)         # deg, Hz: sat or on his knees he rocks over it
SWAY = 14.0                 # deg: ...and so lying down
ACHES = (5.0, 11.0, 0.05, 9.0)      # on his feet, as the worst pain comes and goes: deg he leans, bends, px/px he sinks, deg he nods
SPARED = 0.5                # how far he takes his weight off a leg that hurts, as a share of the way to the other foot ...
LIMP = (0.45, 0.35, 20.0, 5.0)      # ... and walking on it: how much sooner the other foot is down, and nearer; px sooner he
                            # leaves it; deg he throws his trunk over it
SLOWED = 0.4                # of his speed, by the sorest leg
HANDLE = 0.1                # how far along an item, from the end out of him, he takes hold of it
TUG = 2.4e5                 # mass x px/s^2: his hardest pull on what is stuck in him ...
TUG_TIME = 0.8              # ... which he comes to in so many s
# phases that take two good legs: with one he goes between these two poses, trying
TRIES = {"lunge": (poses.KNEEL, poses.LUNGE), "rise": (poses.KNEEL, poses.LUNGE),
         "heel": (poses.SIT, poses.ON_HEEL), "up": (poses.SIDE_PROP, poses.SIDE_KNEE)}


_Hold = collections.namedtuple("_Hold", "bone t prop")        # as papa.distress.Hold


def _clamp(v, lo, hi):
    return lo if v < lo else hi if v > hi else v


class Motion(object):
    def __init__(self, arena, actor):
        self.arena = arena
        self.actor = actor          # body and brain change on respawn: read them from here
        self.hung = False           # fixed to the room by a pin or a taut rope
        self.walk = 0.0             # -1/0/+1: walk there when nothing else moves him

    def on_new_body(self):
        """The actor's body was just replaced."""
        self.measure = poses.Measure(self.actor.body)
        self.mode = "stand"
        self.swimmer = swimming.Swimmer(self)
        self.throes = throes.Throes(self)
        self.touching = []          # the Points that something holds up (_measure_state) ...
        self._slides = {}           # ... and how fast each goes along it, px/s
        self.t = 0.0                # s in this mode
        self.clock = 0.0
        self.pose = poses.STAND     # the pose his muscles aim at now (blends toward the next)
        self.feet = {}              # "L"/"R" -> x where that ankle is planted
        self.swing = None           # a foot in the air: side, from, to, time, duration, lift
        self.steps = 0              # recovery steps of this stumble
        self._calm = 0.0
        self._air = 0.0
        self._behind = 0.0          # s he has wanted to face the other way
        self._turned_at = -TURN_GAP
        self._look = 0.0
        self._goal = "stand"        # the way he is on (WAYS)
        self._phase = None
        self._came = "feet"         # the state he entered this phase from
        self._progress = 0.0        # 0..1 through it
        self._from, self._from_x = poses.STAND, 0.0     # pose and x of the hips it began with
        self._anchor = self._to_x = 0.0     # x of the hips now, and at its end
        self._on_back = False       # crawling: on his seat, not on his hands and knees
        self._cycle = 0.0
        self._taut = self._up = 0.0
        self._tip = 0               # front view getting up: the way his feet point, else 0
        self._tipped = 0.0          # s a limp trunk has been tipping over (_topple)
        self.hands = {}             # "L"/"R" -> (x, y): where that hand goes because of a wound
        self._fold = 0.0            # 0..1: how far he bends so that it gets there
        self._tugged = 0.0          # s he has pulled at what is stuck in him
        self._lain = 0.0            # s he has lain on the floor in this fall
        self._stirs = False         # down, and only just come to
        self._forward = True        # the way he falls (_falls_forward)
        self._tense = 0.0           # 0..1: how tense he went as he was knocked out

    # --- per frame ------------------------------------------------------------------------
    def before_frame(self, dt):
        """Once per frame: which parts are still his, and how strong each is."""
        body, injury = self.actor.body, self.arena.injury
        if self.arena.actor is not self.actor:
            injury = self.actor.injury
        self._willed = _clamp(self.actor.brain.effort, 0.0, 1.0)     # stun is in it already
        P = body.P
        points = {n: P[n] for n in self.measure.torso} if not body.halved else (
            {n: P[n] for n in ("chest", "neck", "shL", "shR")} | {"pelvis": body.trunk_end})
        power = {n: injury.strength("torso_upper") for n in points}
        self.joints = []        # (joint, strength)
        self.legs, self.arms = {}, {}
        self.shoulders = {}     # side -> the joint of that arm
        chains = [("head", ("head",), ("head",))]
        for s in "LR":
            chains.append((s, ("thigh_" + s, "shin_" + s, "foot_" + s), ("kn" + s, "an" + s, "ft" + s)))
            chains.append((s, ("upper_arm_" + s, "forearm_" + s, "hand_" + s),
                           ("el" + s, "wr" + s, "ha" + s)))
        for bone in body.bones:
            if bone.name.startswith("torso") and bone.joints:
                self.joints += [(j, injury.strength(bone.name)) for j in bone.joints]
        for side, names, keys in chains:
            worst, whole = 1.0, 0
            for name, key in zip(names, keys):
                bone = body.bone(name)
                if not body.connected(bone):
                    break
                whole += 1
                worst = min(worst, injury.strength(name))
                points[key] = bone.b
                power[key] = worst
                self.joints += [(j, worst) for j in bone.joints]
            if names[0].startswith("thigh"):
                self.legs[side] = worst if whole >= 2 else 0.0
            elif names[0].startswith("upper"):
                self.arms[side] = worst if whole >= 1 else 0.0
                if whole:
                    self.shoulders[side] = body.bone(names[0]).joints[0]
        self.points, self.power = points, power
        self._ready_hands()
        self.keys = {p: k for k, p in points.items()}
        self.joint_to = {self.keys[j.c]: (j, s) for j, s in self.joints if j.c in self.keys}
        # in the rig's order, never a set's: the same seed must give the same run
        self.all = list(dict.fromkeys(
            [p for b in body.bones if body.connected(b) for p in (b.a, b.b)]
            + list(body.torso_points)))
        self.grabbed = self.actor.brain.grabbed or self.arena.held in self.all      # not by a part cut off him
        self.will = self.actor.brain.will
        self.balance = BALANCE if self.will else BALANCE_EMPTY
        self.hung = self.arena.props.hangs(self.actor)
        if self.mode != "swim":
            self.swimmer.rest(dt)
        if not self.grabbed:
            self._up = 0.0
        for p in self.all:
            if p not in self.keys:
                self.keys[p] = None
        self.throes.before_frame(dt)

    def _ready_hands(self):
        """Which arms can do something about a wound: whole and strong enough, not tied and not held. And an arm that
        the other one holds is carried by it."""
        P, held = self.actor.body.P, self.arena.held
        tied = {end.bone.name[-1] for link in self.arena.props.links for end in link.ends()
                if end.bone is not None and end.bone.body is self.actor.body
                and end.bone.name.startswith(("upper_arm", "forearm", "hand"))}
        self.able = [s for s in "RL" if self.arms[s] >= ARM_HOLDS and "ha" + s in self.points and s not in tied
                     and not any(P[k + s] is held or P[k + s].pinned and not P[k + s].planted for k in ("el", "wr", "ha"))]
        hurt = self._cradled()
        other = "L" if hurt == "R" else "R"
        if hurt and other in self.hands and self.hand_off(other) < AT_IT:
            for k in ("el", "wr", "ha"):
                if k + hurt in self.points:
                    self.power[k + hurt] = max(self.power[k + hurt], CARRIED * self.arms[other])

    def after_frame(self, dt):
        """Once per frame, after the physics steps."""
        self.actor.brain.footing = self.mode == "stand"

    @property
    def can_stand(self):
        return len(self.legs) == 2 and min(self.legs.values()) >= LEG_CARRIES

    # --- per step -------------------------------------------------------------------------
    def before_step(self):
        body = self.actor.body
        self.clock += STEP
        self.t += STEP
        self.effort = self._willed      # a mode may hold some of it back for its step
        if self.hung and not self.will and self.mode != "stand":
            self.effort = 0.0           # fixed there, nobody kicks about or tries to get up
        clenched = self.throes.clenched()
        limp = clenched or self.effort <= 0.02
        if limp:
            self.hands = {}
        # no floor under a weightless or upside-down room: nothing to stand or lie on
        adrift = body.world.gravity <= 0.0
        if limp and self.mode != "limp":
            self._unplant()
            self._enter("limp")
            self._tense = self._stiffens()
        tone = self._tense * max(0.0, 1.0 - self.t / TENSE_FOR) if limp else 0.0
        body.go_limp(limp, held=not self._tip,      # to get a knee under him he bends freely
                     tone=max(tone, throes.CURRENT_TONE) if clenched else tone)
        if limp:
            self.throes.twitch()
            self.throes.step()
            self._unplant()
            self._measure_state()
            self._topple()
            return
        self._measure_state()
        if adrift:
            self.touching = []
        lost = adrift or self._hauled()
        swims = not lost and self.swimmer.out_of_depth()        # also with a hand on him
        if self.grabbed and not swims and (self.will or self.mode != "stand" or self._lifted()) or lost:
            self._unplant()
            if self.mode != "fall":
                self._enter("fall")
        elif swims:
            if self.mode != "swim":
                self._unplant()
                self._enter("swim")
        elif self.mode in ("limp", "swim"): # he comes to: where he lies already there is no fall to break
            lies = self.touching and self.tilt > FALL_TILT and math.hypot(self.vx, self.vy) < AT_REST
            self._enter("down" if lies else "fall")
            self._stirs = lies
        self.hands = {}
        self.throes.step()
        if body.halved:
            self._half()
            return
        getattr(self, "_" + self.mode)(body)
        self._tug()

    def _enter(self, mode):
        if mode != self.mode:
            self.mode = mode
            self.t = self._lain = 0.0
            self._stirs = False
            self.swing = None
            if mode not in ("rise", "crawl"):
                self._tip = 0
            if mode != "stand":
                self.feet = {}
            if mode in ("fall", "down", "limp"):
                self._unplant()

    def _stiffens(self):
        """How tense he goes as he is knocked out: half of those who faint fall stiffly, their legs straight, and
        half collapse. A dead brain, a cut cord and a blow that only takes his strength leave nothing."""
        rng = self.arena.rng
        out = self.actor.brain.state == "ko" and self.actor.body.has_head()
        return rng.uniform(0.5, 1.0) if out and rng.random() < TENSE else 0.0

    def _topple(self):
        """A limp body falls by its own weight and stays as it comes to rest: on its face or back,
        bent over its knees, slumped against a wall or over an item. Only one thing the flat picture
        gets wrong: limbs that can turn no further hold him up like rods, where in the room he would
        go over sideways. So a trunk that is still up tips the way it leans, or, on soles that carry all of
        him, over their nearer end; and feet or hands that keep his hips or shoulders up slip out from under them."""
        body = self.actor.body
        neck, pelvis = self.points["neck"], self.points["pelvis"]
        speed = math.hypot(self.vx, self.vy)
        if self.grabbed or not self.touching or body.world.gravity <= 0.0 or speed > THROWN:
            self._tipped = 0.0
            return
        if self._tipped >= TIPS_FOR:
            return
        up = pelvis.y - neck.y >= TRUNK_UP
        lies = pelvis.x - neck.x        # each slips away from the rest of him; sat upright, the way his knees bend
        out = body.facing if abs(lies) < TRUNK_UP else math.copysign(1.0, lies)
        rests = {(self.keys[p] or "")[:2] for p in self.touching}
        props = [(k, way) for held, high, limbs, others, way in (
            (pelvis, HIPS_UP, ("an", "ft"), {"kn", "hi", "pe"}, out),
            (neck, TRUNK_UP, ("wr", "ha"), {"el", "sh", "ne", "ch", "he"}, -out))
            if speed < AT_REST and body.world.bottom - held.y > high and not others & rests and self._carried(limbs) > CARRY
            for k in limbs if k in rests]
        if up or props:
            self._tipped += STEP
        if up:
            soles = rests <= {"an", "ft", "wr", "ha"}
            ends = [p.x for p in self.touching]
            ahead = 2.0 * self.cx - min(ends) - max(ends) if soles else neck.x - pelvis.x
            way = 1.0 if ahead >= 0.0 else -1.0
            falls = way * (neck.x - neck.px - pelvis.x + pelvis.px) / STEP > TIPS_OVER
            perched = rests <= {"an", "ft", "wr", "ha", "kn"}
            more = 0.0 if falls else 1.0 + (SQUAT_TIPS if perched else TIPS_MORE) * self._tipped
            for name, share in (("chest", more), ("neck", more), ("head", min(1.0, more))):    # his neck carries no more than it did
                if name in self.points:
                    self.points[name].ax += way * TIPS * share
        for k, way in props:
            for p in self.touching:
                if (self.keys[p] or "")[:2] == k:
                    sticks = _clamp(1.0 - way * self._slides[p] / AT_REST, 0.0, 1.0)
                    p.ax += way * (SLIPS + sticks * GRIP * p.load / STEP ** 2)      # past what the floor holds them with

    def _carried(self, limbs):
        """The share of his weight that the floor bore on these limbs in the last step."""
        borne = sum(p.load / p.inv_mass for p in self.touching if p.inv_mass and (self.keys[p] or "")[:2] in limbs)
        return borne / (self.mass * self.actor.body.world.gravity * STEP ** 2)

    def _measure_state(self):
        """Centre of mass, its speed, what holds him up (the floor, an item, another body), and the torso's tilt."""
        bears = self.arena.props.solver.bears
        floor = self.actor.body.world.bottom
        swung = self._foot_points(self.swing["side"]) if self.swing else ()
        m = mx = my = vx = vy = mv = 0.0
        touching = []
        for p in self.all:
            w = 1.0 / p.inv_mass if p.inv_mass else 0.0
            m += w
            mx += w * p.x
            my += w * p.y
            if p not in swung:
                vx += w * (p.x - p.px)
                vy += w * (p.y - p.py)
                mv += w
            if p.y >= floor - p.ry - CONTACT or p in bears:
                touching.append(p)
        self.mass = m
        self.cx, self.cy = mx / m, my / m
        self.vx, self.vy = vx / mv / STEP, vy / mv / STEP
        self.touching = touching
        was, new = self._slides, STEP / SKID_OVER
        self._slides = {}
        for p in touching:
            v = 0.0 if p.planted else (p.x - p.px) / STEP
            self._slides[p] = v if p.planted or p not in was else was[p] + (v - was[p]) * new
        self.height = max(40.0, floor - self.cy)
        neck, pelvis = self.points["neck"], self.points["pelvis"]
        self.tilt = abs(math.atan2(neck.x - pelvis.x, pelvis.y - neck.y))

    def _lifted(self):
        """The hand that holds him carries more than his weight, and not just for a jerk: it has him off his feet."""
        drag = self.arena.drag
        up = drag is not None and -drag.pull()[1] / STEP ** 2 > LIFTS * self.mass * self.actor.body.world.gravity
        self._up = self._up + STEP if up else 0.0
        return self._up > LIFTS_FOR

    def _hauled(self):
        """Something pulls harder than his planted feet and hands can hold (a rope): a leg
        is stretched, which standing, walking and blows never do."""
        body = self.actor.body
        taut = any(p.planted for p in self.points.values()) and any(
            math.hypot(b.b.x - b.a.x, b.b.y - b.a.y) - b.stick.length > HAUL
            for b in body.bones
            if b.name.startswith(("thigh", "shin")) and body.connected(b))
        self._taut = self._taut + STEP if taut else 0.0
        return self._taut > 0.05      # a blow's jolt is over sooner than that

    def _unplant(self):
        held = self.arena.held
        for p in self.actor.body.P.values():
            if p is held:
                p.planted = False       # the arena pins it now: leave the pin to it
            else:
                p.unplant()

    # --- shared muscle work -----------------------------------------------------------------
    def _targets(self, pose, anchor, feet=None, hands=None):
        """{key: (x, y)} in the room for pose, hips' centre at x = anchor."""
        f = self.actor.body.facing
        floor = self.actor.body.world.bottom
        local = poses.solve(self.measure, pose,
                            None if not hands else {s: ((x - anchor) * f, floor - y)
                                                    for s, (x, y) in hands.items()},
                            None if not feet else {s: ((x - anchor) * f, floor - y)
                                                   for s, (x, y) in feet.items()}, self._tip)
        return {k: (anchor + f * x, floor - up) for k, (x, up) in local.items()}

    def _anchor_under(self, pose):
        """x of the hips' centre that puts pose's centre of mass where his is now."""
        t = self._targets(pose, 0.0)
        return self.cx - self._mean(t)[0]

    def _mean(self, targets):
        m = x = y = 0.0
        for p in self.all:
            k = self.keys[p]
            w = 1.0 / p.inv_mass if p.inv_mass else 0.0
            tx, ty = targets[k] if k else (p.x, p.y)
            m += w
            x += w * tx
            y += w * ty
        return x / m, y / m

    def _arms_round(self, targets):
        """An arm far from its place goes there the way its shoulder turns, by ARM_TURN at a
        time: pulled straight there it would catch behind his head or back."""
        for side in "LR":
            keys = [k + side for k in ("el", "wr", "ha") if k + side in self.points]
            if not keys:
                continue
            shoulder, elbow = "sh" + side, "el" + side
            j = self.shoulders[side]
            middle = (j.lo + j.hi) / 2.0
            (nx, ny), (sx, sy), (ex, ey) = targets["neck"], targets[shoulder], targets[elbow]
            there = math.atan2(ey - sy, ex - sx) - math.atan2(sy - ny, sx - nx)
            there = _clamp(wrap(there - middle), j.lo - middle, j.hi - middle)
            left = there - wrap(rel_angle(j.a, j.b, j.c) - middle)
            back = left - _clamp(left, -ARM_TURN, ARM_TURN)
            if back:
                c, s = math.cos(-back), math.sin(-back)
                for k in keys:
                    dx, dy = targets[k][0] - sx, targets[k][1] - sy
                    targets[k] = (sx + dx * c - dy * s, sy + dx * s + dy * c)

    def _pull(self, targets, lo, hi, ax, up, quick=(), brace=0.0, stiff=SWING_STIFF):
        """The muscles for one step on the ground: every point pulled toward targets (the
        internal part), plus the ground's force: ax sideways and up (>= 0) against gravity,
        both accelerations of the whole body. lo, hi: the outermost contacts. quick: keys of
        a foot swung through the air, pulled `stiff` times harder. brace: px of floor he can twist
        against even where less than that touches it (low on the ground, where a limb moved
        an inch finds a new hold)."""
        self._arms_round(targets)
        g = self.actor.body.world.gravity
        effort = self.effort
        free = []       # (point, mass, ax, ay, lifted)
        floor = self.actor.body.world.bottom
        resting = set(self.touching)
        # what the pose puts on the floor keeps its weight too, so that it gets down there
        resting.update(p for k, p in self.points.items() if targets[k][1] >= floor - p.ry - CONTACT)
        sm = sax = say = sw = down = 0.0
        vx, vy = self.vx, self.vy
        for p in self.all:
            if p.pinned or not p.inv_mass:
                continue
            k = self.keys[p]
            m = 1.0 / p.inv_mass
            s = effort * (self.power[k] if k else 0.0)
            qx = qy = 0.0
            if s > 0.0:
                qx, qy = self._muscle(p, k, targets[k], s, vx, vy, stiff if k in quick else 1.0)
            # the floor itself holds what rests on it (and that stays down); a dead limb
            # hangs; the legs' push holds the rest
            power = 0.0 if p in resting else (self.power[k] if k else 0.0)
            if p in resting:
                down += m
            free.append((p, m, qx, qy, power))
            sm += m
            sax += m * qx
            say += m * qy
            sw += m * power
        if not sw:
            return
        mx, my = sax / sm, say / sm
        # a foot cannot twist the floor harder than his weight at the edge of the contact
        cx = sum(m * p.x for p, m, _, _, _ in free) / sm
        cy = sum(m * p.y for p, m, _, _, _ in free) / sm
        torque = inertia = 0.0
        for p, m, qx, qy, _ in free:
            rx, ry = p.x - cx, p.y - cy
            torque += m * (rx * (qy - my) - ry * (qx - mx))
            inertia += m * (rx * rx + ry * ry)
        most = self.mass * g * max(brace, hi - lo) * 0.5 * effort
        alpha = (torque - _clamp(torque, -most, most)) / inertia if inertia else 0.0
        lift = max(0.0, up * sm - down * g) / sw
        push = ax * self._grips(ax) * self.mass / sm
        for p, m, qx, qy, power in free:
            rx, ry = p.x - cx, p.y - cy
            p.muscled = True
            p.ax += qx - mx + alpha * ry + push
            p.ay += qy - my - alpha * rx - lift * power

    def _grips(self, ax):
        """0..1: how much of a push ax the ground can give him. It pushes by what it holds: not the way that this slides
        already, or he would glide along with whatever he kneels or lies on."""
        way = 1.0 if ax > 0.0 else -1.0
        slowest = min((slide * way for slide in self._slides.values()), default=SKIDS)
        return _clamp(1.0 - slowest / SKIDS, 0.0, 1.0)

    def _muscle(self, p, k, target, s, vx, vy, stiff=1.0):
        """The pull of strength s on one point toward its target, damped against (vx, vy)."""
        arm = k[:2] in ("el", "wr", "ha")
        s *= self.throes.grips.get(k, 1.0)
        gain = s * (stiff if stiff != 1.0 else 1.0 if not arm else HOLD_GAIN if k[2:] in self.hands else ARM_SOFT)
        kd = KD * math.sqrt(gain)
        qx = (target[0] - p.x) * KP * gain - ((p.x - p.px) / STEP - vx) * kd
        qy = (target[1] - p.y) * KP * gain - ((p.y - p.py) / STEP - vy) * kd
        if arm:
            rx, ry = (p.x - p.px) / STEP - vx, (p.y - p.py) / STEP - vy
            fast = math.hypot(rx, ry)
            if fast > ARM_FAST[0]:
                qx, qy = -rx * (1.0 - ARM_FAST[0] / fast) * BRAKES, -ry * (1.0 - ARM_FAST[0] / fast) * BRAKES
        if arm and self._meets_floor(k):
            qy = min(qy, (SETS_DOWN - (p.y - p.py) / STEP) * BRAKES)
        most = PULL_MAX * self.actor.body.world.gravity * s * min(stiff, SWING_MOST)
        size = math.hypot(qx, qy)
        return (qx * most / size, qy * most / size) if size > most else (qx, qy)

    def _push_up(self, targets):
        """The muscles for one step of a tipped phase: what he turns about is held by the
        floor, and the floor takes the whole push, so nothing has to balance."""
        self._arms_round(targets)
        g = self.actor.body.world.gravity
        for k, p in self.points.items():
            s = self.effort * self.power[k]
            if s <= 0.0 or p.pinned or p.planted:
                continue
            qx, qy = self._muscle(p, k, targets[k], s, 0.0, 0.0)
            p.muscled = True
            p.ax += qx
            p.ay += qy - (0.0 if p in self.touching else g * min(1.0, s * 1.5))

    def _lift(self, target_height):
        """Upward acceleration the legs give to hold the centre of mass at target_height."""
        g = self.actor.body.world.gravity
        up = g + HEIGHT_P * (target_height - self.height) + HEIGHT_D * self.vy
        return _clamp(up, 0.0, MAX_LIFT * g * (0.4 + 0.6 * self.effort))

    def _motors(self, pose, gain=1.0, arms=1.0, hands=None):
        """Joint motors toward pose, for when nothing holds him: they bend him and keep his
        momentum, so he cannot right himself in the air. arms: their gain over the rest. hands: places in the
        room for some of his hands (_reach_for), whatever the pose says."""
        t = self._targets(pose, 0.0)
        placed = self._draw_hands(hands) if hands else {}
        keys = self.keys
        meets = [s for s in "LR" if self._meets_floor("ha" + s)] if arms > 1.0 else ()
        for j, strength in self.joints:
            a, b, c = keys.get(j.a), keys.get(j.b), keys.get(j.c)
            k = self.effort * strength * gain * self.throes.grips.get(c, 1.0)
            if k <= 0.0 or a is None or b is None or c is None:
                continue
            drawn = c in placed
            if drawn and c[:2] == "el":     # the shoulder goes with the hand
                continue
            at = placed if drawn else t
            (ax, ay), (bx, by), (cx, cy) = at[a], at[b], at[c]
            # both from the middle of the joint's range, so that it goes to the nearest end of it, and never through the gap
            middle = (j.lo + j.hi) / 2.0
            want = wrap(math.atan2(cy - by, cx - bx) - math.atan2(by - ay, bx - ax) - middle)
            want = _clamp(want, j.lo - middle, j.hi - middle)
            rel = rel_angle(j.a, j.b, j.c)
            turn = wrap(rel - prev_rel_angle(j.a, j.b, j.c))
            most = MOTOR_MAX
            if drawn:
                k, most = self.effort * strength, DRAWN_TURN
            elif c[:2] in ("el", "wr", "ha"):
                k *= arms
                if c[2:] in meets:
                    d = _clamp(-turn, -most, most)
                    angle_correct(self._lever(j), j.b, j.c, d, carry_prev=False)
                    continue
            d = _clamp((want - wrap(rel - middle)) * MOTOR_P * k - turn * MOTOR_D * min(k, 2.0), -most, most)
            if c[:2] in ("el", "wr"):
                d = _clamp(d, min(0.0, -ARM_FAST[1] - turn), max(0.0, ARM_FAST[1] - turn))
            angle_correct(self._lever(j), j.b, j.c, d, carry_prev=False)

    def _meets_floor(self, key):
        p = self.points.get(key)
        return p is not None and 0.0 <= self.actor.body.world.bottom - p.ry - p.y < (p.y - p.py) / STEP * MEETS

    def _draw_hands(self, hands):
        """Nothing holds him: draw the hands straight to their places, against the weight of his trunk, and let the elbows
        go where there is room for them (the floor is in the way of an elbow behind him); _motors bends them, since a
        straight arm drawn along itself would stay straight. Returns _arms_to(hands)."""
        placed = self._arms_to(hands)
        trunk = [self.points[k] for k in ("neck", "shL", "shR", "chest") if k in self.points]
        g = self.actor.body.world.gravity
        vx, vy = ((sum(p.x - p.px for p in trunk) / len(trunk)) / STEP, (sum(p.y - p.py for p in trunk) / len(trunk)) / STEP)
        fx = fy = 0.0
        for side in hands:
            for k in ("el" + side, "wr" + side, "ha" + side):
                p = self.points.get(k)
                s = self.effort * self.power.get(k, 0.0)
                if p is None or p.pinned or not p.inv_mass or s <= 0.0:
                    continue
                qx, qy = self._muscle(p, k, placed[k], s, vx, vy) if k[:2] != "el" else (0.0, 0.0)
                qy -= g * s
                p.ax += qx
                p.ay += qy
                fx += qx / p.inv_mass
                fy += qy / p.inv_mass
        free = [p for p in trunk if p.inv_mass and not p.pinned]
        mass = sum(1.0 / p.inv_mass for p in free)
        for p in free:
            p.ax -= fx / mass
            p.ay -= fy / mass
        return placed

    def _lever(self, j):
        """The point a motor pushes against. Where the joint's own segment is a stub (neck to
        shoulder), the correction would turn the stub and leave the limb, so it takes the far
        end of the torso."""
        ax, ay, bx, by = j.a.x, j.a.y, j.b.x, j.b.y
        if math.hypot(ax - bx, ay - by) >= 0.7 * math.hypot(j.c.x - bx, j.c.y - by):
            return j.a
        ends = [self.points[k] for k in ("neck", "pelvis") if k in self.points]
        return max(ends + [j.a], key=lambda p: math.hypot(p.x - bx, p.y - by))

    def _blend(self, pose, rate=9.0):
        self.pose = poses.mix(self.pose, pose, rate * STEP)

    # --- standing ---------------------------------------------------------------------------
    def _foot_points(self, side):
        return [self.points[k] for k in ("an" + side, "ft" + side) if k in self.points]

    def _soles(self, side):
        """How high over the floor his ankle and the end of his foot are as he stands on that leg: on its stump if the foot is off."""
        body, points = self.actor.body, self._foot_points(side)
        if body.connected(body.bone("foot_" + side)):
            return [max(height, p.ry) for p, height in zip(points, (self.measure.ankle, self.measure.toe))]
        return [p.ry for p in points[:1]]

    def _plant_foot(self, side, x=None):
        """Plant side's foot where it is (or with its ankle at x)."""
        floor = self.actor.body.world.bottom
        points = self._foot_points(side)
        dx = 0.0 if x is None else x - points[0].x
        for p, height in zip(points, self._soles(side)):
            if p is not self.arena.held:
                p.x, p.y = p.x + dx, floor - height
                p.plant()
        self.feet[side] = points[0].x

    def _flat(self, side):
        """That foot is flat on the floor, or nearly: a heel or a toe in the air comes down
        first (planted before, it would wrench his ankle, and that throws him)."""
        floor = self.actor.body.world.bottom
        return all(floor - height - p.y < FLAT for p, height in zip(self._foot_points(side), self._soles(side)))

    def _support(self):
        """(lo, hi) x of the floor under his planted feet, or None."""
        f = self.actor.body.facing
        xs = []
        for side in self.feet:
            points = self._foot_points(side)
            if self.swing and self.swing["side"] == side:
                continue
            # with nobody in there a foot that slides still carries him: he does not mind where it goes
            if not points[0].planted and (self.will or not any(p in self.touching for p in points)):
                continue
            heel = points[0].x - HEEL * f
            toe = points[-1].x + TOE * f * (1 if len(points) > 1 else 0)
            if not self.measure.side:
                heel, toe = points[0].x - HEEL, points[0].x + HEEL
            xs += [heel, toe]
        return (min(xs), max(xs)) if xs else None

    def _intent(self):
        brain = self.actor.brain
        intent = brain.intent
        name = intent.name
        if name == "idle" and brain.nursing and not self.walk:
            name = "hold_part"
        if name in UPRIGHT_INTENTS:
            pose, speed, face = UPRIGHT_INTENTS[name]
            pose = poses.mix(poses.STAND, pose, intent.strength) if name != "idle" else pose
        else:
            pose, speed, face = poses.STAND, 0.0, 0
        direction = intent.direction
        if name == "idle":
            mind = self.actor.mind
            pose = poses.mix(pose, poses.UNEASY, _clamp((mind.fear - WAITS_FOR) / (1.0 - WAITS_FOR), 0.0, 1.0) if brain.will else 0.0)
        speed *= 0.5 + 0.5 * intent.strength
        if not speed and name == "idle" and self.walk:
            pose, speed, face, direction = poses.WALK, WALK_SPEED, 1, self.walk
        return name, pose, speed * direction, face * direction

    def _stand(self, body):
        floor = body.world.bottom
        name, goal, speed, face = self._intent()
        if not self.measure.side:
            speed = _clamp(speed, -SIDESTEP_MAX, SIDESTEP_MAX)
        if name in WAY_OF:              # he gets down first
            self._leave_feet(name)
            return
        if not self.can_stand or self.effort < STAND_EFFORT:
            self._enter("fall")
            return

        # feet: keep them planted; a blow frees one, which plants again if it can
        for side in "LR":
            points = self._foot_points(side)
            if self.swing and self.swing["side"] == side:
                continue
            if side not in self.feet or not points[0].planted:
                slow = abs(points[0].x - points[0].px) < 3.0 * STEP * 60.0
                if slow and self._flat(side) and any(p in self.touching for p in points):
                    self._plant_foot(side)
        aim = self._swing_step()
        support = self._support()
        hips = floor - (self.points["hipL"].y + self.points["hipR"].y) / 2.0
        if support is None:
            held = self.grabbed and not self.will
            self._air += STEP
            if self._air > (0.5 if held else 0.1):
                self._enter("fall")
            elif held:                      # the hand has him for a moment: his legs stay under him
                self._motors(self.pose)
            return
        self._air = 0.0
        lo, hi = support
        tau = math.sqrt(self.height / body.world.gravity)
        xc = self.cx + self.vx * tau
        out = xc - hi if xc > hi else xc - lo if xc < lo else 0.0
        # thrown faster or backward, this is no longer walking: balance takes over
        walking = speed != 0.0 and -90.0 < self.vx * math.copysign(1.0, speed) < abs(speed) + 110.0
        reached = out
        if self.swing:      # the foot on its way will carry him too
            to = self.swing["to"]
            a, b = min(lo, to - HEEL), max(hi, to + HEEL)
            reached = xc - b if xc > b else xc - a if xc < a else 0.0
        # bent over because he wants to be is not falling
        bent = math.radians(self.pose.lean + self.pose.bend * 0.5) + FALL_PAST if self.measure.side else 0.0
        if (self.tilt > max(self.balance.tilt, bent) or hips < self.measure.hip_height * FALL_HIPS
                or (not walking and (abs(reached) > self.balance.out or abs(self.vx) > self.balance.speed
                                     or self.steps > self.balance.stumble))):
            self._enter("fall")
            return

        # where to stand and how: the pose of what he wants, plus the small signs of life
        self._face(face, TURN_DELAY if face else WATCH_DELAY)
        f = body.facing
        breath = self.actor.injury.breathing.heave
        deep = 0.004 if self.measure.side else 0.009    # a front view has no chest to bow
        slow = 1.6 * self.throes.drift("sways", (1.5, 4.0), (0.0, 2.0))
        goal = goal._replace(lean=goal.lean + 0.8 * slow, bend=goal.bend + 1.6 * breath,
                             hip=goal.hip + deep * breath - 0.004 * abs(slow),
                             head=goal.head + self._gaze() - 1.2 * breath,
                             hands=tuple((h[0], h[1] + 2.5 * slow * (1 - 2 * i), h[2] + 1.2 * breath)
                                         for i, h in enumerate(goal.hands)))
        if speed:
            goal = self._arm_swing(goal)
        if name == "panic":
            goal = self._flail(goal)
        elif name in ("stagger", "limp_off"):
            goal = goal._replace(lean=goal.lean + 7.0 * self.throes.drift("lean", (0.3, 0.9), (0.0, 0.5)),
                                 bend=goal.bend + 5.0 * self.throes.drift("bend", (0.3, 0.9), (0.0, 0.7)))
        goal = self._aches(goal, walking)
        hands = self._reach_for(name)
        steady = not speed and not self.swing and abs(self.vx) < STEADY
        goal = self._bend_to(self._cradle(goal), hands, poses.FOLDED, 1.0 if steady else FOLD_WALKS)
        self._blend(goal)

        anchor = self._anchor_under(self.pose)
        # a foot left in the air (a step that fell short) is put down, not held up there
        feet = {s: (p[0].x, p[0].y if p[0].planted else floor - self._soles(s)[0])
                for s, p in ((s, self._foot_points(s)) for s in "LR")}
        quick = ()
        if aim:
            side = self.swing["side"]
            feet[side] = aim
            quick = ("an" + side, "ft" + side)
        targets = self._targets(self._stoops(self.pose), anchor, feet=feet, hands=hands)
        height = floor - self._mean(targets)[1]

        g = body.world.gravity
        if walking:
            speed *= 1.0 - SLOWED * max(self.throes.sore.values())
            ax = _clamp(7.0 * (speed - self.vx), -0.7 * g, 0.7 * g)
            self._gait(speed)
            self.steps = 0
        else:
            mid = (lo + hi) / 2.0 - f * 0.06 * (hi - lo) + 3.0 * slow + self._spares_leg()
            cop = _clamp(xc + BALANCE_P * (xc - mid), lo, hi)
            ax = (self.cx - cop) / (tau * tau)
            self._recover(lo, hi, xc, out, tau, speed)
        self._pull(targets, lo, hi, ax, self._lift(height), quick)

    def _aches(self, pose, walking):
        """On his feet, hurt: he starts at a stab of it, gives way and gathers himself again as it comes and goes, shakes, and
        throws his trunk over a sore leg while he stands on it."""
        th = self.throes
        ache, start = th.ache, th.start
        if not ache and not start:
            return pose
        lean, bend, sink, nod = ACHES
        bad = ache * th.wave()
        lean = lean * ache * th.drift("ache lean", (0.5, 1.6), (0.2, 3.0))
        if walking and self.swing:
            lean += LIMP[3] * th.sore["L" if self.swing["side"] == "R" else "R"]
        return self._shiver(pose._replace(
            lean=pose.lean + lean, bend=pose.bend + bend * bad, hip=pose.hip - sink * bad - throes.DIPS * start,
            head=pose.head + nod * ache * th.drift("ache head", (0.3, 1.2), (0.2, 3.0))))

    def _stoops(self, pose):
        """pose, as a start bends him in it: at once, where _blend would be slow."""
        bend, nod = self.throes.stoop
        return pose._replace(bend=pose.bend + bend, head=pose.head + nod) if bend or nod else pose

    def _spares_leg(self):
        """px that his weight goes toward the foot of the leg that hurts less."""
        left, right = (self.throes.sore[s] for s in "LR")
        if left == right or len(self.feet) < 2:
            return 0.0
        return SPARED * (right - left) * (self.feet["L"] - self.feet["R"]) / 2.0

    def _leave_feet(self, name):
        """An intent that is not done standing: he gets down on his knees, and goes on from there."""
        if not self.can_stand:
            self._unplant()
            self._enter("fall")
            return
        if name == "crawl_away":        # head first, that way
            way = self.actor.brain.intent.direction or -self.actor.body.facing
            if self.measure.side:
                self._turn(way)
            else:
                self._tip = -way
        self._goal = WAY_OF[name]
        self._start_rise("feet")

    def _face(self, face, patience):
        """Turn to face +1/-1 (0: whoever he watches) once he has wanted to for `patience` s.
        Only for a man upright on his feet or knees: to turn is to mirror him, on the spot."""
        body = self.actor.body
        gap = TURN_GAP
        if not face:
            seen = self._seen()
            behind = (seen is not None and abs(self.vx) < 40.0
                      and (seen[0] - self.cx) * body.facing < -60.0)
            face, gap = -body.facing if behind else body.facing, WATCH_GAP
        self._behind = self._behind + STEP if face != body.facing else 0.0
        if (self._behind < patience or self.clock - self._turned_at < gap or self.swing
                or self.arena.props.holds(self.actor)):
            return
        self._turn(face)

    def _turn(self, face):
        """Look the other way, on the spot: his feet keep the place they stand on, and he keeps
        his momentum."""
        support = self._support()
        axis = (support[0] + support[1]) / 2.0 if support else self.points["pelvis"].x
        if not self.actor.body.turn(face, axis):
            return
        for p in self.all:
            p.add_velocity(2.0 * self.vx, 0.0)
        self._behind = 0.0
        self._turned_at = self.clock
        for side in list(self.feet):
            self._plant_foot(side)
        self._anchor, self._from_x, self._to_x = (
            2.0 * axis - x for x in (self._anchor, self._from_x, self._to_x))     # on his knees

    def _seen(self):
        """(x, y) of what he watches, or None."""
        if not self.arena.will:
            return None
        return self.arena.watch or self.arena.cursor

    def _gaze(self):
        """Degrees his head nods toward what he watches, when it is in front of him."""
        nursing, seen, want = self.actor.brain.nursing, self._seen(), 0.0
        if nursing and nursing.look:
            seen = self._spot(nursing.holds[0])
        if seen is not None and "head" in self.points:
            head, f = self.points["head"], self.actor.body.facing
            ahead = (seen[0] - head.x) * f
            if ahead > 0.0:
                want = _clamp(math.degrees(math.atan2(seen[1] - head.y, ahead + 40.0)), -30.0, 34.0)
        self._look += (want - self._look) * 5.0 * STEP
        return self._look

    # --- his hands on his wounds --------------------------------------------------------------
    def _spot(self, hold, near=True, along=0.0):
        """Where in the room a palm goes for a Hold (papa.distress): the wound, toward the side of the part he can
        see, or the handle of what is stuck there. near: that hand, not the far one; along: px beside the wound."""
        bone, f = hold.bone, self.actor.body.facing
        a, b = bone.a, bone.b
        dx, dy = b.x - a.x, b.y - a.y
        n = math.hypot(dx, dy) or 1.0
        s = _clamp(hold.t * n + along, 0.0, n)
        x, y = a.x + dx / n * s, a.y + dy / n * s
        if hold.prop is not None:
            return self._handle(hold.prop, x, y)
        if self.measure.side:
            out = bone.width * 0.5 * (LYING_OUT if self.mode == "down" else NEAR_OUT if near else FAR_OUT)
            if bone.name == "head":         # it points up from his neck, the rest of him down
                f, out = -f, bone.width * 0.5 * FACE_OUT
            x, y = x + f * dy / n * out, y - f * dx / n * out
        return x, y

    def _handle(self, prop, x, y):
        """Where he takes hold of an item that is stuck in him at (x, y): by the end that is out of him, or as near
        to it as his arms are long."""
        ends = [prop.to_room(*prop.at(k, 0.5)) for k in (HANDLE, 1.0 - HANDLE)]
        far = max(ends, key=lambda e: math.hypot(e[0] - x, e[1] - y))
        for k in (1.0, 0.8, 0.6, 0.4):
            spot = x + (far[0] - x) * k, y + (far[1] - y) * k
            if all(self._short(s, spot) < 0.0 for s in self.able):
                break
        return spot

    def _short(self, side, spot):
        """px by which that arm is too short to have its palm at spot (< 0: so much to spare)."""
        sh = self.points["sh" + side] if "sh" + side in self.points else self.actor.body.P["sh" + side]
        upper, fore, hand = self.measure.arm[side]
        return math.hypot(spot[0] - sh.x, spot[1] - sh.y) - (upper + fore + hand * poses.GRIP)

    def palm(self, side):
        """(x, y) of the middle of that hand."""
        wr, ha = self.actor.body.P["wr" + side], self.actor.body.P["ha" + side]
        return wr.x + (ha.x - wr.x) * poses.GRIP, wr.y + (ha.y - wr.y) * poses.GRIP

    def hand_off(self, side):
        """px from that hand to where it goes because of a wound (self.hands)."""
        (x, y), (px, py) = self.hands[side], self.palm(side)
        return math.hypot(px - x, py - y)

    def _reach_for(self, name, busy=()):
        """{side: (x, y)}: the places of the hands that see to a wound, while he does `name`. busy: hands that
        carry him. Nothing holds the wounded arm but the other one, and a leg is held by its own side first."""
        nursing = self.actor.brain.nursing
        holds = nursing.holds if nursing else ()
        target = self.actor.brain.intent.target
        if not holds and name == "hold_part" and target:       # a blow he has just felt
            bone = self.actor.body.bone(target)
            holds = (_Hold(bone, 0.5, None),)
        self.hands = {}
        left = HANDS_LEFT.get(name, 2)
        free = [s for s in self.able if s not in busy]
        for i, hold in enumerate(holds):
            bone = hold.bone
            if len(self.hands) >= left or not self.actor.body.connected(bone):
                continue
            own = bone.name[-1] if bone.name[-2:] in ("_L", "_R") else None
            arm = own and bone.name.startswith(("upper_arm", "forearm", "hand"))
            sides = [s for s in free if s not in self.hands and not (arm and s == own)]
            if not sides:
                continue
            side = own if own in sides and not self.measure.side else sides[0]
            both = sum(h.bone is bone for h in holds) > 1
            x, y = self._spot(hold, side == "R", (0.0 if not both else PALMS if i else -PALMS))
            if nursing and hold.prop is None and (nursing.off or nursing.swat):
                away, up = LET_GO
                if nursing.swat:
                    away, up = SWAT * abs(self.throes.drift("swat%d" % i, QUICK, AT_ONCE, True)), 0.0
                x += (self.actor.body.facing if self.measure.side else 1 if side == "L" else -1) * away
                y -= up
            self.hands[side] = x, y
        return self.hands

    def _cradled(self):
        """The side of the arm he holds with the other, or None."""
        nursing = self.actor.brain.nursing
        if nursing and not nursing.off:
            for hold in nursing.holds:
                if hold.prop is None and hold.bone.name.startswith(("upper_arm", "forearm", "hand")):
                    return hold.bone.name[-1]
        return None

    def _cradle(self, pose):
        """pose, with the arm he holds bent up before him, where the other one can carry it."""
        side = self._cradled()
        if side is None or not self.hands and not self.able:
            return pose
        i = self._nth(side)
        at, x, up = poses.CRADLED
        c, s = math.cos(math.radians(pose.lean)), math.sin(math.radians(pose.lean))
        held = at, x * c + up * s, up * c - x * s       # before his chest, however far he bends
        return pose._replace(hands=tuple(held if j == i else h for j, h in enumerate(pose.hands)))

    def _nth(self, side):
        """Which of a pose's hands is that side's: 0 the near one, 1 the far one."""
        return (0 if (side == "L") == (self._tip < 0) else 1) if self._tip else "RL".index(side)

    def _bend_to(self, pose, hands, folded, limit=1.0):
        """pose, bent toward `folded` (at most `limit` of the way) as far as it takes to bring every wound within reach of
        the hand that goes there.
        It goes by his own shoulders and stops in a band of FOLD_ROOM, so it settles."""
        short = max([self._short(s, spot) for s, spot in hands.items()] or [-1e9])
        least, most = FOLD_ROOM
        step = FOLD_RATE * STEP
        bends = short > -least and self._fold < limit
        self._fold = _clamp(self._fold + (step if bends else -step if short < -most or self._fold > limit + step else 0.0), 0.0, 1.0)
        return poses.mix(pose, folded._replace(hands=pose.hands), self._fold) if self._fold else pose

    def _arms_to(self, hands):
        """{key: (x, y)} in the room for the arms whose hands go to `hands`, from where his shoulders are now, with
        the neck and shoulders they hang from."""
        out = {k: (p.x, p.y) for k, p in self.points.items() if k[:2] in ("ne", "sh")}
        for side, (x, y) in hands.items():
            sh = self.points["sh" + side]
            sign = None if self.measure.side else 1.0 if side == "L" else -1.0
            f = self.actor.body.facing if self.measure.side else 1
            arm = poses.arm_at(self.measure, side, (0.0, 0.0), ((x - sh.x) * f, sh.y - y), sign)
            out.update((k, (sh.x + ax * f, sh.y - up)) for k, (ax, up) in arm.items())
        return out

    def _flail(self, pose):
        """Alight: his arms fly about over his head."""
        a, b, c, d = self._thrash()
        (_, x0, up0), (_, x1, up1) = pose.hands
        if not self.measure.side:       # seen from the front an elbow does not bend up beside him: nearly straight, they swing
            return pose._replace(hands=(("sh", 90.0 + 70.0 * a, 74.0 + 8.0 * b), ("sh", 90.0 - 70.0 * c, 74.0 + 8.0 * d)),
                                 head=pose.head + 10.0 * b)
        return pose._replace(hands=(("sh", x0 + 34.0 * a, up0 + 38.0 * b), ("sh", x1 - 30.0 * c, up1 + 34.0 * d)),
                             head=pose.head + 10.0 * b)

    def _thrash(self, moves=QUICK, rests=AT_ONCE):
        """Four values within -1..1: where his limbs are flung now, each by itself."""
        return [self.throes.drift("thrash%d" % i, moves, rests, True) for i in range(4)]

    def _tug(self):
        """He pulls at what is stuck in him, harder and harder, the way it came in; what he braces against is the
        part it is in, so he pulls himself nowhere. papa.blades says when it gives."""
        nursing = self.actor.brain.nursing
        prop = nursing.pull if nursing else None
        hands = [s for s in self.hands if self.hand_off(s) < AT_IT] if prop is not None else ()
        if not hands or prop.stuck is None:
            self._tugged = 0.0
            return
        self._tugged += STEP
        hold = nursing.holds[0]
        dx, dy = prop.stuck.way_out()
        most = TUG * min(1.0, self._tugged / TUG_TIME) * self.effort * max(self.arms[s] for s in hands)
        fx, fy = most * dx, most * dy
        prop.wake()
        for p in prop.points:
            p.ax += fx / prop.mass
            p.ay += fy / prop.mass
        ends = [p for p in (hold.bone.a, hold.bone.b) if p.inv_mass and not p.pinned]
        mass = sum(1.0 / p.inv_mass for p in ends)
        for p in ends:
            p.ax -= fx / mass
            p.ay -= fy / mass

    def _arm_swing(self, pose):
        """Arms opposite to the legs."""
        if len(self.feet) < 2 or not self.measure.side:
            return pose
        apart = (self._foot_points("R")[0].x - self._foot_points("L")[0].x) * self.actor.body.facing
        near, far = (0.0 if h[0] != "sh" or h[2] > HANGS else 0.6 * apart for h in pose.hands)
        return pose._replace(hands=tuple((h[0], h[1] + by, h[2]) for h, by in zip(pose.hands, (-near, far))))

    # --- steps ------------------------------------------------------------------------------
    def _start_swing(self, side, to, duration, lift):
        points = self._foot_points(side)
        for p in points:
            p.unplant()
        L, _, R, _ = self.actor.body.world.bounds
        to = _clamp(to, L + 45.0, R - 45.0)
        self.swing = {"side": side, "from": points[0].x, "to": to, "t": 0.0, "T": duration,
                      "lift": lift, "y": points[0].y}

    def _swing_step(self):
        """The foot in the air: where on its arc it should be now ((x, y) of the ankle), or
        None once it is down (planted) again."""
        s = self.swing
        if not s:
            return None
        s["t"] += STEP
        k = min(1.0, s["t"] / s["T"])
        e = k * k * (3.0 - 2.0 * k)
        points = self._foot_points(s["side"])
        if self.arena.held in points:
            self.swing = None
            return None
        floor = self.actor.body.world.bottom
        down = any(p in self.touching for p in points)
        if k >= 1.0 and (down and self._flat(s["side"]) or s["t"] > 2.0 * s["T"]):
            if down:
                self._plant_foot(s["side"])
            self.swing = None
            return None
        rest = floor - self._soles(s["side"])[0]
        return (s["from"] + (s["to"] - s["from"]) * e,
                s["y"] + (rest - s["y"]) * e - s["lift"] * math.sin(math.pi * k))

    def _recover(self, lo, hi, xc, out, tau, speed):
        """Step to get the feet back under the capture point, or to bring them together."""
        if self.swing:
            return
        self._calm += STEP
        if self._calm > CALM:
            self.steps = 0
        if len(self.feet) < 2:
            return
        xs = {s: self._foot_points(s)[0].x for s in "LR"}
        stands = [s for s in "LR" if self._foot_points(s)[0].planted]
        if not stands:
            return
        f = self.actor.body.facing
        if abs(out) > STEP_OUT:
            d = 1.0 if out > 0 else -1.0
            side = min("LR", key=lambda s: xs[s] * d)      # the rear foot
            other = "L" if side == "R" else "R"
            if other not in stands:         # that one is in the air already: it is the one to step with
                side, other = other, side
            edge = hi if d > 0 else lo
            then = edge + (xc - edge) * math.exp(self.balance.step / tau)      # the capture point as it lands
            to = then + d * 10.0 - f * (12.0 if self.measure.side else 0.0)
            to = xs[other] + _clamp(to - xs[other], -self.balance.stride, self.balance.stride)
            self.steps += 1
            self._calm = 0.0
            self._start_swing(side, to, self.balance.step, STEP_LIFT)
        elif not speed and self._calm > 0.35 and abs(self.vx) < 40.0:
            # settle: feet back to a natural stance under him
            want = {s: self.cx + dx for s, dx in self._stance(f).items()}
            side = max("LR", key=lambda s: abs(xs[s] - want[s]))
            if abs(xs[side] - want[side]) > 22.0:
                other = "L" if side == "R" else "R"
                to = want[side]
                if other in stands and abs(to - xs[other]) < 80.0:
                    self._start_swing(side, to, 0.28, 8.0)
                    self._calm = 0.0

    def _stance(self, f):
        """Ankle x of each foot from the centre of mass, standing at ease."""
        if self.measure.side:
            return {"R": 4.0 * f - 4.0, "L": -16.0 * f + 4.0 * (f - 1)}
        hip = abs(self.measure.torso["hipL"][0]) + 8.0
        return {"R": -hip, "L": hip}

    def _gait(self, speed):
        """Walking: swing the rear foot ahead each time he has passed over the front one."""
        if not self.measure.side:
            self._sidestep(speed)
            return
        if self.swing or len(self.feet) < 2:
            return
        d = 1.0 if speed > 0 else -1.0
        fast = abs(speed) > 150.0
        xs = {s: self._foot_points(s)[0].x for s in "LR"}
        rear = min("LR", key=lambda s: xs[s] * d)
        front = "L" if rear == "R" else "R"
        sooner, nearer, leaves, _ = LIMP
        sore = self.throes.sore[front]          # a sore leg carries him for as short as it can
        if (self.cx - xs[front]) * d < (-26.0 if fast else -18.0) - leaves * sore:
            return
        stride = 70.0 if fast else 54.0
        hurt = min(self.legs.values())
        duration = _clamp(stride / abs(speed), 0.16, 0.5) / (0.5 + 0.5 * hurt) * (1.0 - sooner * sore)
        self._start_swing(rear, max(xs[front] * d, self.cx * d) * d + d * stride * (0.6 + 0.4 * hurt) * (1.0 - nearer * sore),
                          max(0.14, duration), (24.0 if fast else 14.0) * (1.0 - 0.5 * self.throes.sore[rear]))

    def _sidestep(self, speed):
        """Front view: the foot on that side steps out, then the other closes up to it, so his
        legs never cross."""
        if self.swing or len(self.feet) < 2:
            return
        d = 1.0 if speed > 0 else -1.0
        lead, trail = ("L", "R") if d > 0 else ("R", "L")
        xs = {s: self._foot_points(s)[0].x for s in "LR"}
        apart = abs(self._stance(1.0)["L"]) * 2.0
        hurt = 0.6 + 0.4 * min(self.legs.values())
        duration = _clamp(0.45 * SIDESTEP / abs(speed), 0.15, 0.4) / hurt
        if (xs[lead] - xs[trail]) * d > apart + 10.0:
            self._start_swing(trail, xs[lead] - d * apart, duration, 12.0)
        elif (self.cx - (xs[lead] + xs[trail]) / 2.0) * d > -4.0:
            self._start_swing(lead, xs[trail] + d * (apart + SIDESTEP * hurt), duration, 12.0)

    # --- falling and lying -------------------------------------------------------------------
    def _fall(self, body):
        f = body.facing
        speed = math.hypot(self.vx, self.vy)
        airborne = not self.touching
        pose = poses.FALL_REACH if self._falls_forward() else poses.FALL_BACK
        if airborne and speed > 1100.0:
            pose = poses.TUCK
        elif self.grabbed or airborne and self.t < FLAIL:    # left hanging, he tires
            a, b, c, d = self._thrash((0.12, 0.35), (0.0, 0.15))
            pose = pose._replace(
                hands=tuple((h[0], h[1] * 0.3 + 46.0 * (a if i else b), h[2] + 40.0 * (c if i else d))
                            for i, h in enumerate(pose.hands)),
                feet=((28.0 * b, 24.0 + 22.0 * a), (-28.0 * c, 24.0 + 22.0 * d)))
        self._blend(pose, 14.0)
        # arms are thrown out fast: they have the floor to meet
        hangs = self.grabbed or self.hung
        self._motors(self.pose, 0.5 if self.grabbed else 1.0, 1.0 if self.grabbed else 4.0,
                     self._reach_for("fall") if hangs else None)       # the others have the floor to meet
        if self.grabbed:
            return
        # still on his feet after all (a small drop, a hop): catch himself
        if (self.t > 0.12 and self.effort >= RECOVER_EFFORT and abs(self.vx) < 90.0
                and abs(self.vy) < 140.0 and self._on_his_feet()):
            self._stand_up()
        self._lain = self._lain + STEP if not airborne and self.tilt > FALL_TILT and abs(self.vy) < AT_REST else 0.0
        if self.mode == "fall" and not airborne and (speed < AT_REST and self.t > 0.25 or self._lain >= LAIN):
            self._enter("down")

    def _falls_forward(self):
        """Whether he goes over forward: by the way his trunk leans and turns, and once he has thrown his arms out one
        way, only for a clear reason the other."""
        neck, pelvis = self.points["neck"], self.points["pelvis"]
        dx, dy = neck.x - pelvis.x, pelvis.y - neck.y
        turn = (dy * (neck.x - neck.px - pelvis.x + pelvis.px) + dx * (neck.y - neck.py - pelvis.y + pelvis.py)) / (
            (dx * dx + dy * dy or 1.0) * STEP)
        over = (math.atan2(dx, dy) + turn * FALL_SEES) * self.actor.body.facing
        if self.t <= STEP or abs(over) > FALL_SURE:
            self._forward = over >= 0.0
        return self._forward

    def _swim(self, body):
        self.swimmer.step()

    def _half(self):
        """Cut in two, and awake: he lies there, and his arms and his head are all that moves."""
        self._unplant()
        a, b, c, d = self._thrash((0.4, 1.3), (0.2, 2.5))
        pose = poses.FALL_REACH
        self._blend(pose._replace(hands=tuple((h[0], h[1] * 0.4 + 30.0 * (a if i else b), h[2] + 30.0 * (c if i else d))
                                              for i, h in enumerate(pose.hands))), 6.0)
        self._motors(self.pose, 0.5)

    def _on_his_feet(self):
        """Both feet on the floor under upright hips, so that he can simply stand."""
        if not self.can_stand or self.tilt > 0.35:
            return False
        hips = (self.points["hipL"].y + self.points["hipR"].y) / 2.0
        x = (self.points["hipL"].x + self.points["hipR"].x) / 2.0
        return (self.actor.body.world.bottom - hips > self.measure.hip_height * 0.75
                and all(any(p in self.touching for p in self._foot_points(s))
                        and abs(self.points["an" + s].x - x) < 55.0 for s in "LR"))

    def _stand_up(self):
        self._enter("stand")
        self._goal = "stand"
        self.feet = {}
        self.steps = 0
        lowest = max("LR", key=lambda s: self.points["an" + s].y)
        for side in "LR":       # one that is still in the air is put down first (_stand)
            if side == lowest or self._flat(side):
                self._plant_foot(side)

    def _down(self, body):
        name = self.actor.brain.intent.name
        posture = self._posture()
        self._tip = 0
        if name in LYING:
            squats = self.measure.side and posture in ("knees", "seat") and self._on_soles()
            if squats and WAY_OF[name] == "lie" and self.t >= LIES and self.effort >= STAND_EFFORT:
                self._set_out(posture)      # he came down on his feet: the rest of the way is his to go
            else:
                self._lie(LYING[name], posture)
            return
        curls = WAY_OF.get(name) == "curl"      # over his head, or round what hurts
        covers = curls or name in ("beg", "guard_head", "guard_body", "flinch")
        curled = (poses.CURL if not self.measure.side else
                  poses.BALL if posture in ON_HIS_BACK else poses.COWER)
        self._blend(curled if covers else poses.STAND, 4.0)
        lies, firm = (STIRS[0], STIRS[1] * min(1.0, self.t / STIRS[0]) ** 2) if self._stirs else (LIES, 0.25)
        self._motors(self._stoops(self.pose), 0.6 if curls else firm, hands=self._reach_for(name))
        if not self.touching:
            self._enter("fall")
        elif curls:
            if self.measure.side and self.effort > STAND_EFFORT:
                self._set_out(posture)
        elif self.effort >= RISE_EFFORT and self.t >= lies:
            self._set_out(posture)

    def _lie(self, how, posture):
        """Hurt, where he lies (LYING): by his joints alone, so what he does moves him no more than it would."""
        side, back = self.measure.side, posture in ON_HIS_BACK
        if not side:            # his forward is away from his head
            self._tip = -1 if self.points["neck"].x >= self.points["pelvis"].x else 1
        pose = poses.LIE_SIDE if not side else poses.LIE_BACK if back else poses.LIE_FRONT
        nursing, th = self.actor.brain.nursing, self.throes
        spares = th.spares()
        size = (how.least + (1.0 - how.least) * th.wave()) * th.tire(how.works)       # it comes and goes, and he tires
        pace = 0.5 + 0.5 * size
        if how is LYING["shield"]:
            pose = pose._replace(hands=poses.COVER_BACK if back or not side else poses.COVER_FRONT)
        if back or not side:
            pose = poses.mix(pose, (poses.BALL if side else poses.CURL)._replace(hands=pose.hands), spares.bends)
        drawn = []              # each leg by itself: how far it is drawn up now, 0..1
        for i, (x, up) in enumerate(pose.feet):
            still = spares.own if self._leg_of(i) == th.side else spares.legs
            drawn.append(size * still * (0.5 + 0.5 * th.drift("leg%d" % i, how.moves, how.rests, how.tosses, pace)))
        if back or not side:    # his heel goes along the floor to him and pushes out again ...
            feet = tuple((x - how.draws * k, up + how.draws * LIFTS_KNEE * k) for (x, up), k in zip(pose.feet, drawn))
        else:                   # ... but on his face the thigh stays down, and the shin comes up
            thigh, shin = self.measure.leg["R"]
            bent = [math.radians(8.0 + SHIN_UP * how.draws * k) for k in drawn]
            feet = tuple((-thigh - shin * math.cos(v), shin * math.sin(v)) for v in bent)
        trunk = size * spares.trunk * how.arch * th.drift("trunk", how.moves, how.rests, how.tosses, pace)
        sways = nursing.rock * SWAY * th.beat("rock", ROCK[1]) if nursing and nursing.rock else 0.0
        head = size * how.arch * 0.7 * th.drift("head", how.moves, how.rests, how.tosses, pace)
        pose = pose._replace(bend=pose.bend + trunk + sways + 1.6 * self.actor.injury.breathing.heave, head=pose.head + head, feet=feet)
        if how.rolls and side:
            pose = poses.BALL._replace(lean=poses.BALL.lean + how.rolls * trunk / how.arch, hands=pose.hands)
        hands = self._reach_for(self.actor.brain.intent.name)
        self._blend(self._bend_to(pose, hands, poses.BALL if back or not side else poses.COWER), 12.0)
        self._motors(self._stoops(self._shiver(self.pose)), how.gain, hands=hands)
        self._lift_limbs(hands)
        if not self.touching:
            self._enter("fall")

    def _lift_limbs(self, hands):
        """A limb that rests on the floor stays there until something moves it more than CONTACT_SLOP in a step, which no
        joint motor does: what should be well above it now is pushed off it."""
        targets = self._targets(self.pose, 0.0)
        targets.update(self._arms_to(hands) if hands else {})
        self._peel(targets, ("kn", "an", "ft", "el", "wr", "ha"))

    def _peel(self, targets, limbs):
        for k, p in self.points.items():
            if p in self.touching and k[:2] in limbs and not p.pinned:
                if p.y - targets[k][1] > OFF_FLOOR and self.effort * self.power[k] > 0.2:
                    p.y -= PEEL

    def _leg_of(self, i):
        """The side of a pose's foot i: _nth backwards."""
        return "RL"[i] if not self._tip or self._nth("R") == 0 else "LR"[i]

    def _shiver(self, pose):
        """Cold with loss of blood he shivers; in pain or fear he shakes."""
        size, hz = SHIVER if self._cold() else SHAKES
        if hz == SHAKES[1]:
            mind, brain = self.actor.mind, self.actor.brain
            size *= max(self.throes.ache, mind.fear, brain.adrenaline) ** 2 if brain.will else 0.0
        if size < 0.05:
            return pose
        a = size * self.throes.beat("shakes%d" % hz, hz)
        return pose._replace(bend=pose.bend + a, head=pose.head - 2.0 * a)

    def _cold(self):
        nursing = self.actor.brain.nursing
        return bool(nursing and nursing.shiver)

    def _way(self):
        """Which way (WAYS) his intent sends him. On his knees he can also cover himself."""
        name = self.actor.brain.intent.name
        stays = (self._goal == "knees" and name in ON_KNEES["beg"] and "knees"
                 or self._goal in SEATED and name in ON_SEAT and self._goal)
        return WAY_OF.get(name, stays or "stand")

    def _set_out(self, at):
        """From the state `at`, on the ground, to what he is after now."""
        self._goal = self._way()
        legless = max(self.legs.values()) < LEG_CARRIES
        crawls = self._goal == "crawl" or legless and self._goal == "stand"
        if crawls and not self.arena.will:
            return                  # to drag himself along takes somebody who wants to get away
        # over his feet to all fours is a way out ahead of him only; else he goes on his back
        ahead = self.can_stand and self._way_out() == self.actor.body.facing
        if crawls and not (at in ON_HIS_BACK and ahead):
            if max(self.arms.values()) >= LEG_CARRIES:
                self._start_crawl()
        elif self.mode == "rise":
            self._next(at)
        else:
            self._start_rise(at)

    def _posture(self):
        """The way he is down, as a state of WAYS."""
        neck, pelvis = self.points["neck"], self.points["pelvis"]
        if self.tilt < 0.7:
            ankles = [self.points[n].x for n in ("anL", "anR") if n in self.points]
            ahead = (sum(ankles) / len(ankles) - pelvis.x) * self.actor.body.facing if ankles else 0.0
            return "seat" if self.measure.side and ahead > 10.0 else "knees"
        if not self.measure.side:
            return "front"
        ahead = (neck.x - pelvis.x) * self.actor.body.facing
        if neck.y - pelvis.y > HEAD_DOWN and ahead > -HEAD_DOWN:
            return "cower"      # on his head: he comes down on his knees
        if ahead <= 0.0 and pelvis.y - neck.y > PROPPED:
            return "seat"       # leant back on his hands
        return "front" if ahead > 0.0 else "back"

    def on_face(self):
        """He lies on his face, or kneels on it."""
        return self.mode in ("down", "rise") and self._posture() in ("front", "cower")

    def _way_out(self):
        """The direction he crawls: as he wants, or away from the cursor, or as he faces."""
        cursor = self.arena.cursor
        return self.actor.brain.intent.direction or (
            self.actor.body.facing if cursor is None else 1 if self.cx >= cursor[0] else -1)

    def _push_balanced(self, targets, lo, hi, x, height, xc, tau, quick=()):
        """Push off the floor between lo and hi so that his weight goes to (x, height)."""
        g = self.actor.body.world.gravity
        pad = min(8.0, (hi - lo) / 2.0)
        cop = _clamp(xc + BALANCE_P * (xc - _clamp(x, lo + pad, hi - pad)), lo, hi)
        ax = _clamp((self.cx - cop) / (tau * tau), -FRICTION * g, FRICTION * g)
        self._pull(targets, lo, hi, ax, self._lift(height), quick, GROUND_BRACE, LIFT_STIFF)

    # --- getting up ----------------------------------------------------------------------------
    def _pose_now(self, like):
        """The pose his body is in, its hands tied as in `like`."""
        f, x0 = self.actor.body.facing, self._hips_x()
        floor = self.actor.body.world.bottom
        at = {k: ((p.x - x0) * f, floor - p.y) for k, p in self.points.items()}
        return poses.read(self.measure, at, like, self._tip)

    def _hips_x(self):
        return (self.points["hipL"].x + self.points["hipR"].x) / 2.0

    def _start_rise(self, at):
        """Set out on the way to self._goal from the state he is in."""
        self._enter("rise")
        self._phase = None
        self._next(at)

    def _next(self, at):
        """Go on with the phase that follows the state `at` on his way."""
        to = WAYS[self.actor.body.view][self._goal].get(BEGGING.get(at, at))
        if to in ON_KNEES:
            to = ON_KNEES[to].get(self.actor.brain.intent.name, to)
        if to is None:
            if self._goal == "crawl":
                self._start_crawl()
            else:
                self._enter("down")
            return
        if to != self._phase:
            self._begin(to, at)

    def _begin(self, to, at):
        """Start the phase `to`, coming from the state `at`."""
        goal, _, plants, stays = PHASES[to]
        self._set_tip(to)
        if self._phase is None:     # his muscles start from the way he is
            self._from, self._from_x = self._pose_now(goal), self._hips_x()
        else:                       # they go on from where they were aiming
            self._from = poses.read(self.measure, poses.solve(self.measure, self.pose, tip=self._tip),
                                    goal, self._tip)
            self._from_x = self._anchor
        self.pose, self._anchor = self._from, self._from_x
        self._came, self._phase, self._progress, self.t = at, to, 0.0, 0.0
        self._to_x = self._anchor_under(goal)
        places = self._targets(goal, 0.0)
        held = [n for n in stays if n in self.points
                and ("foot" + n[2] not in plants or self.points[n].planted)]
        if "footR" in plants and "anR" in self.points and self.points["anR"].planted:
            held.insert(0, "anR")
        for n in held + self._pivot(plants):
            self._to_x = self.points[n].x - places[n][0]
            break
        self._to_x += self._off_wall([x + self._to_x for x, _ in places.values()])

    def _on_soles(self):
        """Nothing but his feet is on the floor."""
        return bool(self.touching) and all((self.keys[p] or "")[:2] in ("an", "ft") for p in self.touching)

    def _on_seat(self):
        return any(self.points[n] in self.touching for n in ("hipL", "hipR", "pelvis"))

    def _off_wall(self, xs):
        """px he has to go to one side, so that what would be at xs has room between the walls."""
        left, _, right, _ = self.actor.body.world.bounds
        return max(0.0, left + WALL_ROOM - min(xs)) - max(0.0, max(xs) - right + WALL_ROOM)

    def _rise(self, body):
        floor = body.world.bottom
        intent = self.actor.brain.intent.name
        if self.effort < STAND_EFFORT:
            self._enter("fall")
            return
        begging = BEGGING.get(self._phase)
        if self._way() != self._goal:
            # he turns back to where he came from, or goes on from where he is nearly
            there = self._progress >= 0.5 and (self._phase != "sit" or self._on_seat())
            self._set_out(self._phase if there else self._came)
            if self.mode != "rise":
                return
        elif begging and ON_KNEES[begging].get(intent, begging) != self._phase:
            self._next(begging)
        name = self._phase
        goal, duration, plants, _ = PHASES[name]
        if name == "sit" and self._goal in SEATED:      # to stay there, not on his way up
            goal = goal._replace(hip=poses.HUNCHED.hip)
        pace = self.effort * (0.45 + 0.55 * max(self.legs.values()))
        trying = not self.can_stand and name in TRIES and (self._goal == "stand" or name == "heel")
        if trying:      # he tries, sinks back, rests, and tries again, weaker each time
            up = 0.5 + 0.5 * self.throes.drift("tries", (0.7, 1.6), (0.2, 2.2), True)
            goal = poses.mix(*TRIES[name], up * self.throes.tire(0.3 * up))
            plants = ()
            self.t = min(self.t, duration)
        k = self._progress = min(1.0, self.t * pace / duration)
        ease = k * k * (3.0 - 2.0 * k)
        pose = poses.mix(self._from, goal, ease)
        self._anchor = self._from_x + (self._to_x - self._from_x) * ease
        # feet that travel are lifted on the way
        moved = (self._to_x - self._from_x) * body.facing
        travels = [abs(b[0] + moved - a[0]) > 20.0 for a, b in zip(self._from.feet, goal.feet)]
        lift = (LIFT if self.measure.side else 16.0) * math.sin(math.pi * ease)
        pose = pose._replace(feet=tuple((x, up + (lift if far else 0.0))
                                        for (x, up), far in zip(pose.feet, travels)))
        quick = [k + s for s, far in zip("RL", travels) if far and ease < 1.0 for k in ("an", "ft")]
        self.pose = pose
        if name in STAYS:
            breath, nursing, th = self.actor.injury.breathing.heave, self.actor.brain.nursing, self.throes
            rock = ROCK[0] * nursing.rock * th.beat("rock", ROCK[1]) if nursing and nursing.rock else 0.0
            sags, nods = (th.ache * a * d for a, d in ((ACHES[1], th.wave()), (ACHES[3], th.drift("ache head", (0.3, 1.2), (0.2, 3.0)))))
            pose = pose._replace(head=pose.head + self._gaze() * 0.5 - 1.2 * breath + nods, lean=pose.lean + rock,
                                 bend=pose.bend + 1.6 * breath + sags)

        # hands that this phase puts on the floor carry him
        hands = self._reach_for(intent, [s for s in "LR" if goal.hands[self._nth(s)][0] == "floor"])
        if name in STAYS:
            pose = self._stoops(self._shiver(
                self._bend_to(self._cradle(pose), hands, pose._replace(lean=pose.lean + 34.0, bend=pose.bend + 30.0))))
        contacts = [p for p in self.touching if self.keys[p] is not None]
        if not contacts:
            self._air += STEP
            if self._air > 0.15:
                self._enter("fall")
            return
        self._air = 0.0
        lo = min(p.x - p.rx for p in contacts)
        hi = max(p.x + p.rx for p in contacts)
        targets = self._targets(pose, self._anchor, hands=hands)
        self._hold_down(plants, targets, k)
        # his arms do not carry him where he stays; and his back comes up before his feet do, or they would go up instead
        self._peel(targets, ("el", "wr", "ha") if name in STAYS else ("he", "ne", "sh", "ch"))
        mx, my = self._mean(targets)
        g = body.world.gravity
        tau = math.sqrt(self.height / g)
        xc = self.cx + self.vx * tau
        if abs(self.vx) > FALL_SPEED or (name in ("rise", "up") and k > 0.6 and self.tilt > 1.2):
            self._enter("fall")
            return
        height = floor - my
        if self.measure.side and (xc - hi if body.facing > 0 else lo - xc) > CATCH:
            # pitching over his knees: onto his hands, and nothing holds him up till they are down
            if (name == "kneel" or begging) and max(self.arms.values()) >= LEG_CARRIES:
                self._begin("fours", "prone")
                return
            if name == "fours":
                height = 0.0
        seated = self._goal not in SEATED or goal.hip > SEAT or self._on_seat()
        if not seated:
            height = 0.0        # his legs do not hold him up over a seat he is going to sit on
        if self._tip:
            self._push_up(targets)
        else:
            self._push_balanced(targets, lo, hi, mx, height, xc, tau, quick)

        error = sum(math.hypot(p.x - targets[key][0], p.y - targets[key][1])
                    for key, p in self.points.items()) / len(self.points)
        if name in BEGGING and k >= 1.0 and self.measure.side:
            self._face(0, KNEEL_WATCH_DELAY)
        if trying or name in STAYS or k < 1.0 or ((error >= 16.0 or not seated) and self.t * pace <= duration * 1.8):
            return
        if name in ("rise", "up"):
            if self._on_his_feet():
                self._stand_up()
            else:
                self._enter("fall")
            return
        self._next(name)

    def _set_tip(self, phase):
        """Tipped phases keep one forward from start to end: away from his head."""
        if phase not in TIPPED or self.measure.side:
            self._tip = 0
        elif not self._tip:
            self._tip = -1 if self.points["neck"].x >= self.points["pelvis"].x else 1

    def _pivot(self, plants):
        """The joint of the leg underneath that a tipped phase turns about, on the floor."""
        low = "R" if self._tip > 0 else "L"
        names = {"hip": "hip" + low, "knee": "kn" + low}
        return [names[w] for w in plants if w in names and names[w] in self.points]

    def _hold_down(self, plants, targets, k):
        """Plant the hands or feet this phase stands on, once they are down where they go. A
        foot is planted whole: by the toe alone he would pivot on it, heel in the air."""
        hands = [n for n in ("haL", "haR") if "ha" in plants and n in self.points]
        lead = "L" if self._tip > 0 else "R"
        pivot = self._pivot(plants)
        feet = [s for s in "LR" if "an" + s in self.points
                and ("foot" + s in plants or ("lead" in plants and s == lead))]
        keep = {self.points[n] for n in hands + pivot}
        for side in feet:
            keep.update(self._foot_points(side))
        for p in self.all:
            if p.planted and p not in keep:
                p.unplant()
        floor = self.actor.body.world.bottom
        for n in pivot:
            p = self.points[n]
            if not p.pinned and p.y >= floor - p.ry - CONTACT:
                p.plant()
        if k < 0.6:
            return

        def down(n, height, reach, near):
            p = self.points[n]
            return (not p.pinned and floor - max(height, p.ry) - p.y < reach
                    and abs(p.x - p.px) < 1.0 and abs(p.x - targets[n][0]) < near)

        for n in hands:
            if down(n, 0.0, CONTACT, 34.0):
                p = self.points[n]
                p.y = floor - p.ry
                p.plant()
        for side in feet:
            # a foot only once it has finished its way: planted short, it would be behind him
            if k >= 0.95 and self._flat(side) and down("an" + side, self._soles(side)[0], FLAT, 20.0):
                self._plant_foot(side)

    # --- crawling ----------------------------------------------------------------------------
    def _start_crawl(self):
        self._on_back = self._posture() in ("back", "seat")
        self._unplant()
        self._enter("crawl")
        if self.measure.side:
            self.pose = self._pose_now(self._crawl_pose())

    def _crawl_pose(self):
        """What he crawls in, side view: on his seat, dragging dead legs, or on all fours."""
        legless = max(self.legs.values()) < LEG_CARRIES
        return poses.SCOOT if self._on_back else poses.DRAG if legless else poses.ALL_FOURS

    def _crawl(self, body):
        intent = self.actor.brain.intent
        legless = max(self.legs.values()) < LEG_CARRIES
        arms = max(self.arms.values())
        if arms < LEG_CARRIES or self.effort < STAND_EFFORT or not self.arena.will:
            self._enter("down")
            return
        if intent.name != "crawl_away" and (not legless or intent.name in WAY_OF):
            if self.measure.side and self.effort >= RISE_EFFORT:
                flat = any(self.points.get(n) in self.touching for n in ("head", "neck", "chest", "pelvis", "hipL", "hipR"))
                self._set_out("seat" if self._on_back else self._posture() if flat else "fours")    # on from where he is
            else:
                self._enter("down")
            return
        direction = self._way_out()
        L, _, R, _ = body.world.bounds
        moving = L + 90.0 < self.cx + 60.0 * direction < R - 90.0
        held = self._reach_for("crawl_away") if min(self.arms.values()) >= LEG_CARRIES else None     # it takes one arm
        rate = CRAWL_RATE * self.effort * arms * (ONE_ARM if held else 1.0) if moving else 0.0
        self._cycle += STEP * rate
        a, b = math.sin(self._cycle), math.cos(self._cycle)
        if self.measure.side:
            forward = direction * body.facing
            base = self._crawl_pose()
            reach = 18.0 if self._on_back else 48.0 if legless else 34.0
        else:
            self._set_tip("prop")
            forward = direction * self._tip
            base, reach = poses.SIDE_DRAG, 30.0
        hands = tuple((w, x + reach * s * a, up + max(0.0, forward * s * b) * 34.0)
                      for (w, x, up), s in zip(base.hands, (1.0, -1.0)))
        feet = base.feet if legless else tuple(
            (x - 30.0 * s * a, up + max(0.0, -forward * s * b) * 14.0)
            for (x, up), s in zip(base.feet, (1.0, -1.0)))
        self._blend(base._replace(hands=hands, feet=feet), 12.0)
        contacts = [p for p in self.touching if self.keys[p] is not None]
        if not contacts:
            self._motors(self.pose)
            return
        # as fast as the hand and knee that are down go back under him: they stay where they are on the floor
        speed = direction * reach * rate * abs(b)
        if self._tip:
            hips = self._hips_x()
            self._anchor = _clamp(self._anchor + speed * STEP, hips - 25.0, hips + 25.0)
            self._push_up(self._targets(self.pose, self._anchor, hands=held))
            return
        lo = min(p.x - p.rx for p in contacts)
        hi = max(p.x + p.rx for p in contacts)
        targets = self._targets(self.pose, self._anchor_under(self.pose), hands=held)
        g = body.world.gravity
        ax = _clamp(9.0 * (speed - self.vx), -g, g)
        my = self._mean(targets)[1]
        self._pull(targets, lo, hi, ax, self._lift(body.world.bottom - my), brace=GROUND_BRACE,
                   quick=[k + s for s in "LR" if not held or s not in held for k in ("ha", "wr")])
