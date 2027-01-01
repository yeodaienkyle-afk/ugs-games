"""The words on the status card: what he is doing (the title) and how he feels (the mood).

Pure simulation (no Ren'Py). Each is a key worked out from the actor, and each key has several
ways to say it: Words picks one when the key comes up and keeps it, so the card does not flicker.
"""
import random

from papa import story

HOLD = 0.6                  # s a word stays at least, unless his brain changes state
SORE = 25.0                 # pain from which his mood turns to its worse words
WEAK_LEG = 0.5              # injury strength of a leg below which he limps
HURTING = 60.0              # pain from which he only just stands
SHORT_AIR = 0.8             # air left below which he fights for it
COUGHS = 0.1                # water in his lungs above which he coughs it up
FRANTIC = 0.7               # how hard he works under water that is a fight for his life (papa.swimming)
FAINT_BLOOD = 0.31          # blood left below which being out cold is worse than that ...
FAINT_SHOCK = 0.75          # ... and shock (papa.shock) above which it is
IN_SHOCK = 0.5              # shock from which that is all he is doing

# at most 16 letters each: the title is one line of the card
TITLES = {
    "headless": ("Headless",),
    "broken": ("Broken", "Gone", "Nobody home", "Lifeless", "An empty shell"),
    "dead.brain": ("Lights out", "Brain dead", "Gone at once"),
    "dead.heart": ("Heart stopped", "Flatlined", "No pulse"),
    "dead.neck": ("Neck broken", "Snapped"),
    "dead.blood": ("Bled out", "Bled dry"),
    "dead.air": ("Suffocated", "Out of breath"),
    "dead.water": ("Drowned", "Full of water"),
    "dead.burns": ("Burnt up", "Burnt to death"),
    "dead.command": ("Stopped", "Switched off", "By command"),
    "empty": ("Empty", "No soul in him"),
    "ko": ("Out cold", "Knocked out", "Unconscious"),
    "arrest": ("Heart stopping", "Flatlining", "No heartbeat"),
    "drowning": ("Drowning", "Going under"),
    "holding": ("Under water", "Holding breath"),
    "frantic": ("Fighting for air", "Panicking", "Thrashing"),
    "coughing": ("Coughing", "Coughing it up"),
    "choking": ("Can't breathe", "Gasping", "Choking"),
    "faint": ("Barely alive", "Slipping away", "Fading"),
    "shock": ("In shock", "Shaking, pale", "Far gone"),
    "grabbed": ("In your grip", "Dangling", "At your mercy"),
    "stunned": ("Stunned", "Seeing stars", "Dazed"),
    "limp": ("Limp", "Going down", "Floored"),
    "fall": ("Falling", "Losing balance"),
    "hung": ("Hanging there", "Strung up", "Stuck"),
    "down": ("On the floor", "Down"),
    "rise": ("Getting up", "Struggling up"),
    "crawl": ("Crawling away", "Dragging himself"),
    "swim": ("Treading water", "Keeping afloat"),
    "beg": ("Begging", "On his knees"),
    "curl": ("Curled up", "In a ball"),
    "guard": ("Covering up", "Shielding"),
    "ward": ("Keeping you off", "Arm out"),
    "surrender": ("Hands up", "Giving up"),
    "shrink": ("Turning away", "Shrinking back"),
    "fend": ("Fending you off", "Holding you off"),
    "shield": ("Head covered", "Hands over head"),
    "flinch": ("Flinching", "Bracing"),
    "nurse": ("Nursing it", "Holding the hurt"),
    "back": ("Backing away", "Edging away"),
    "flee": ("Running", "Getting away"),
    "double": ("Doubled over", "Bent double"),
    "stagger": ("Staggering", "Reeling"),
    "alight": ("On fire", "Burning"),
    "burnt": ("Burnt raw", "Not touching it"),
    "sunk": ("On his knees", "Brought down"),
    "one_knee": ("On one knee", "Getting his wind"),
    "propped": ("Propped up", "On one arm"),
    "sat": ("Sat with it", "Nursing it"),
    "laid": ("Lying hurt", "Clutching it"),
    "writhe": ("Writhing", "In agony"),
    "fade": ("Shivering", "Going cold"),
    "limping": ("Limping", "Barely standing"),
    "hurting": ("Barely standing", "Swaying"),
    "stand": ("On his feet", "Standing"),
}
INTENT_TITLES = {"beg": "beg", "curl": "curl", "crawl_away": "crawl", "guard_head": "guard", "guard_body": "guard",
                 "flinch": "flinch", "brace": "flinch", "hold_part": "nurse", "back_away": "back", "flee": "flee",
                 "double_over": "double", "stagger": "stagger", "limp_off": "limping", "panic": "alight", "roll": "alight",
                 "burnt": "burnt", "kneel_down": "sunk", "take_knee": "one_knee", "sit_down": "sat", "prop_up": "propped",
                 "ward_off": "ward", "surrender": "surrender", "shrink": "shrink", "fend": "fend", "shield": "shield",
                 "lie_down": "laid", "huddle": "curl", "writhe": "writhe",
                 "fade": "fade"}
# done on the ground: these say more than that he is down there
ON_THE_GROUND = ("beg", "curl", "crawl_away", "fend", "shield", "kneel_down", "take_knee", "sit_down", "prop_up", "lie_down", "huddle", "writhe", "fade", "roll")
MODE_TITLES = {"fall": "fall", "down": "down", "rise": "rise", "crawl": "crawl", "swim": "swim"}     # papa.motion's modes

MOODS = {                   # each of behaviour.MOODS, and the same in pain
    "arrogant": ("arrogant", "smug", "unimpressed"), "arrogant.sore": ("furious", "outraged", "offended"),
    "wary": ("wary", "uneasy", "watchful"), "wary.sore": ("rattled", "on edge", "shaken"),
    "scared": ("scared", "frightened", "nervous"), "scared.sore": ("terrified", "panicking", "trembling"),
    "pleading": ("pleading", "desperate", "tearful"), "pleading.sore": ("in agony", "hysterical", "sobbing"),
    "hollow": ("hollow", "numb", "resigned"), "hollow.sore": ("far away", "past caring", "defeated"),
    "none": ("none", "blank", "silent"),      # nobody is there to feel anything
    "elsewhere": ("elsewhere", "far from here") + (("watching her",) if story.TOLD else ()),     # his soul was taken (papa.extraction)
}


def title_key(actor):
    """The key of TITLES for what he is doing now."""
    body, brain, injury = actor.body, actor.brain, actor.injury
    if not body.has_head():
        return "headless"
    if brain.empty and brain.state != "broken":
        return "empty"
    if brain.state == "broken":
        return "dead." + injury.cause if injury.cause else "broken"
    if injury.organs.stopped is not None:
        return "arrest"
    if brain.state == "ko":
        return "faint" if injury.blood < FAINT_BLOOD or injury.shock.level >= FAINT_SHOCK else "ko"
    breathing = injury.breathing
    if breathing.under:
        if actor.motion.mode == "swim" and actor.motion.swimmer.work >= FRANTIC:
            return "frantic"
        return "holding" if breathing.doing == "holds" else "drowning"
    if brain.state == "grabbed":
        return "grabbed"
    if breathing.water > COUGHS:
        return "coughing"
    if breathing.doing == "chokes" or injury.organs.air < SHORT_AIR:
        return "choking"
    if brain.stun > 0.0:
        return "stunned"
    if injury.shock.level >= IN_SHOCK:
        return "shock"
    if actor.motion.hung and actor.motion.mode in ("fall", "limp"):
        return "hung"
    if brain.state == "limp":
        return "limp"
    intent = brain.intent.name
    if intent in ON_THE_GROUND:
        return INTENT_TITLES[intent]
    if actor.motion.mode in MODE_TITLES:
        return MODE_TITLES[actor.motion.mode]
    if intent in INTENT_TITLES:
        return INTENT_TITLES[intent]
    if min(injury.strength("thigh_L"), injury.strength("thigh_R"),
           injury.strength("shin_L"), injury.strength("shin_R")) < WEAK_LEG:
        return "limping"
    return "hurting" if brain.pain >= HURTING else "stand"


def mood_key(actor):
    """The key of MOODS for how he feels now."""
    brain = actor.brain
    if brain.empty or brain.state in ("broken", "ko"):
        return "none"
    if not brain.will:
        return "elsewhere"
    return actor.mind.mood + (".sore" if brain.pain >= SORE else "")


class Words(object):
    """What the card says, kept from one frame to the next."""

    def __init__(self, seed=None):
        self.rng = random.Random(seed)      # its own: it must not change what the game does next
        self._shown = {}                    # table's name -> (key, word, clock)
        self._state = None

    def read(self, actor, now):
        """(title, mood) at clock now (s)."""
        fresh = (actor, actor.brain.state) != self._state
        self._state = (actor, actor.brain.state)
        return (self._pick("title", TITLES, title_key(actor), now, fresh),
                self._pick("mood", MOODS, mood_key(actor), now, fresh))

    def _pick(self, name, table, key, now, fresh):
        was, word, at = self._shown.get(name, (None, None, 0.0))
        if key != was and (fresh or was is None or not 0.0 <= now - at < HOLD):
            word = self.rng.choice(table[key])
            self._shown[name] = (key, word, now)
        return word
