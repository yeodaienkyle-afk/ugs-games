"""Sound ids -> files, which sound an arena event makes and how loud, and how often one sound
may repeat. The one home for sfx names; playback code asks mix() for an id and volume, lets a
SoundGate allow it, then pick()s a file and plays the path.

Few on purpose (the owner, 2026-12-28): blades, breaking bones, guns, explosives, the chains, his heart, and the
whoosh of what is swung or thrown fast. All else is silent.
Paths are forward-slash and relative to game/. An id with no entry is silent (pick returns None)."""


def _files(name, n, ext="ogg"):
    return ["mod_assets/sfx/%s_%d.%s" % (name, i, ext) for i in range(1, n + 1)]


SOUNDS = {
    "knife": _files("knife", 2),
    "bone_snap": _files("bone_snap", 3, "wav"),
    "gunshot": _files("gunshot", 3, "wav"),
    "shotgun": _files("shotgun", 3, "wav"),
    "explosion": _files("explosion", 3),
    "fuse": _files("fuse", 1),
    "grenade_pin": _files("grenade_pin", 3),
    "whoosh": _files("whoosh", 3, "wav"),
    # synthesised by tools/make_sfx.py
    "chain_shoot": _files("chain_shoot", 1, "wav"),
    "chain_latch": _files("chain_latch", 3, "wav"),
    "chain_strain": _files("chain_strain", 4, "wav"),
    "heartbeat": _files("heartbeat", 1, "wav"),     # no event: it follows papa.heart (pg_draw_fx.rpy)
}


def pick(sound_id, rng):
    """A random variant of sound_id, or None if the id is unknown."""
    files = SOUNDS.get(sound_id)
    return rng.choice(files) if files else None


# Arena event name -> sound id; one that is not here is silent. A tool's own "shot" or "start" is its own sound.
EVENT_SOUNDS = {
    "hit_sharp": "knife",
    "pull_out": "knife",
    "detach": "bone_snap",
    "fracture": "bone_snap",
    "explosion": "explosion",
    "swing": "whoosh",
    "soul_pull": "chain_shoot",
    "chain_shoot": "chain_shoot",
    "chain_latch": "chain_latch",
    "chain_strain": "chain_strain",
    "chain_snap": "chain_shoot",
}
STRAIN = (150.0, 1100.0)    # px/s of a chain's jerk: quieter than the first is silent, the second is full
SOFTEST = 0.25              # volume of the gentlest jerk that is heard
SWING_SOFTEST, SWING_FULL = 0.55, 4000.0    # volume of the slowest swing that is heard; px/s of one at full volume
HIT_SOFTEST = 0.5           # volume of a cut that does no damage
HIT_FULL = 30.0             # damage of a cut at full volume


def event_sound(name, tool):
    """Sound id for an arena event named name, caused by tool (papa.tools.Tool or None), or None: silent."""
    if name in ("shot", "start"):
        return tool.sound if tool is not None else None
    return EVENT_SOUNDS.get(name)


def mix(event, tool):
    """(sound id, volume 0..1) for an arena Event caused by tool (or None): event_sound(), louder the harder it
    was. (None, 0.0) when it is silent."""
    sid = event_sound(event.name, tool)
    if sid is None:
        return None, 0.0
    if event.name == "chain_strain":
        low, full = STRAIN
        if event.strength < low:
            return None, 0.0
        return sid, SOFTEST + (1.0 - SOFTEST) * min(1.0, (event.strength - low) / (full - low))
    if event.name == "swing":
        return sid, max(SWING_SOFTEST, min(1.0, event.strength / SWING_FULL))
    if event.name == "hit_sharp":
        return sid, HIT_SOFTEST + (1.0 - HIT_SOFTEST) * min(1.0, event.strength / HIT_FULL)
    return sid, 1.0


SAME_SOUND_GAP = 0.07       # s before one sound id may start again
PAUSES = {"knife": 0.5, "whoosh": 0.25}     # s without it before it may start again: a blade drawn through him is one cut
                                            # to the ear, and a swing that ends in a throw is one swing


class SoundGate(object):
    """Keeps identical sounds from piling up into noise (a swing through five bones is one
    hit to the ear)."""

    def __init__(self, gap=SAME_SOUND_GAP):
        self.gap = gap
        self._at = {}       # sound id -> when it last started, or was last asked for if it is one of PAUSES

    def allow(self, sound_id, now):
        """True if sound_id may start at time now (s), which then counts as its start."""
        pause = PAUSES.get(sound_id)
        allowed = now - self._at.get(sound_id, float("-inf")) >= (pause or self.gap)
        if allowed or pause:
            self._at[sound_id] = now
        return allowed
