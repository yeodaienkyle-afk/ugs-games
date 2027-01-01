"""The Stats page: what is counted of what happens in the room, and what the page says.

    persistent... = count(persistent..., event)     # every arena event
    rows(...)                                       # [(label, value)] for the page

Pure (no Ren'Py). What was saved may be missing or damaged: that counts as nothing.
"""
EVENTS = {"fracture": "bones", "detach": "parts", "shot": "shots", "explosion": "blasts"}     # arena event -> what it adds to
KINDS = (("bones", "Bones broken"), ("parts", "Parts cut or torn off"), ("shots", "Shots fired"), ("blasts", "Explosions"))

# cause of death (papa.mind.Mind.note_death) -> the word for it
DEATHS = {"brain": "His brain", "heart": "His heart", "neck": "A broken neck", "blood": "Blood loss", "air": "Suffocation",
          "water": "Drowning", "burns": "Fire", "head": "Losing his head", "command": "The console", "worn": "Exhaustion"}
NOTHING = "Nothing yet"


def _whole(value):
    return int(value) if isinstance(value, (int, float)) and not isinstance(value, bool) and 0 < value < 1e12 else 0


def count(counts, event):
    """counts ({kind: times}, or None) with one more arena event of this name in it."""
    kind = EVENTS.get(event)
    if kind is None:
        return counts
    counts = dict(counts) if hasattr(counts, "items") else {}
    counts[kind] = _whole(counts.get(kind)) + 1
    return counts


def _most(amounts, names):
    """The name of the greatest of amounts ({id: number}) that has one, or None."""
    if not hasattr(amounts, "items"):
        return None
    known = [(value, key) for key, value in amounts.items() if key in names and isinstance(value, (int, float)) and value > 0]
    return names[max(known)[1]] if known else None


def rows(time, respawns, damage, counts, memory, tools):
    """time: in words; respawns, damage: numbers; counts: count()'s; memory: papa.memory.Memory.save()'s; tools: {id: name}."""
    memory = memory if hasattr(memory, "items") else {}
    counts = counts if hasattr(counts, "items") else {}
    deaths = memory.get("deaths")
    died = sum(_whole(n) for n in deaths.values()) if hasattr(deaths, "items") else 0
    return ([("Time in the playground", time), ("Damage done to him", "{:,}".format(_whole(damage))),
             ("Times he died", "{:,}".format(died)), ("Times he was brought back", "{:,}".format(_whole(respawns)))]
            + [(label, "{:,}".format(_whole(counts.get(kind)))) for kind, label in KINDS]
            + [("What kills him most", _most(deaths, DEATHS) or NOTHING),
               ("What he fears most", _most(memory.get("dread"), tools) or NOTHING)])
