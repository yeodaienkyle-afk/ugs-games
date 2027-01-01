"""A scene: the room as it stands, saved in a file and built again later.

Pure simulation (no Ren'Py).
    data = capture(arena)       # plain JSON values
    restore(arena, data)        # the room is that scene now, the hand lets go; SceneError: nothing changed
    save(folder, title(arena), data), names(folder), load(folder, name), delete(folder, name)

There is no list of what belongs to a scene: capture walks from the arena over everything it reaches, so what a system
adds tomorrow comes along by itself. Not copied are
- the tables and functions of papa's modules, the rig and his flesh map: they are written as names ("items.ITEMS/knife");
- what a class names in its NOT_IN_SCENE (a tuple of attributes): a loaded thing has there what a new one has. The arena
  keeps what it had, so no scene takes back his memory (papa.memory).
What cannot be data (a lambda, a thing of the engine) becomes None; tests/test_scene.py fails when it finds one.
An attribute that is newer than the scene gets what a new thing has there.

Nothing in a file is ever run: it can only name papa's own tables, functions and classes. It is built aside and has to run
for a moment before the room becomes it, so a bad or outdated one changes nothing.
"""
import collections
import copy
import functools
import json
import os
import random
import sys
import types
import zlib

from papa import arena as arena_
from papa.memory import Memory

APART = ("scene", "console", "console_lore", "extraction", "names", "speech", "story")     # modules no room is made of
PLAIN = frozenset((type(None), bool, int, float, str))
# What a thing is written as: [tag, values]; a value that is not PLAIN is [i]: thing i, and thing 0 is the arena.
ROWS = (("l", list), ("t", tuple), ("s", set), ("z", frozenset))
FIXED_ROWS = {"t": tuple, "z": frozenset}       # they cannot change once they are made
BYTES = {"b": bytes, "B": bytearray}
ROOM = 1280.0, 632.0        # of the rooms new things are taken from ...
POOL = 300.0, 200.0         # ... and the water in the second
TRIAL = 3                   # frames a scene must run
SUFFIX = ".scene"


class SceneError(ValueError):
    """It is no scene, or none for this version of the game."""


def capture(arena, rigs=None, lost=None):
    """rigs: {view: RigSpec} (default: only the arena's). lost: a list that gets a line for all that became None."""
    fixed = _fixed(arena, rigs)
    found, place = [arena], {id(arena): 0}      # what is found lives until the end: its id is its own

    def put(v):
        if type(v) in PLAIN:
            return v
        if id(v) not in place:
            place[id(v)] = len(found)
            found.append(v)
        return [place[id(v)]]

    things = []
    for v in found:                             # it grows on the way
        thing = _written(v, put, fixed)
        if thing is None and lost is not None:
            lost.append("%s in %s" % (type(v), [type(x).__name__ for x, t in zip(found, things) if [place[id(v)]] in _values(t)]))
        things.append(thing or ["?"])
    return {"view": arena.rig_spec.view, "things": things}


def restore(arena, data, rigs=None):
    fixed = _fixed(arena, rigs)
    kept = {n: arena.__dict__[n] for n in arena.NOT_IN_SCENE}
    old, dying = dict(arena.__dict__), [a.mind for a in arena.actors]
    try:
        trial = object.__new__(arena_.Arena)
        _build(trial, data, fixed, dict(kept, memory=Memory(), paused=False, events=[]))
        for sheet in [s for a in trial.actors for s in a.body.flesh.sheets]:
            if len(sheet.flesh) != sheet.map.w * sheet.map.h:
                raise SceneError("his body was drawn anew")
        trial.hand.drop()
        for _ in range(TRIAL):
            trial.update(1.0 / 60.0)
        _build(arena, data, fixed, dict(kept, events=[]))
    except Exception as e:                      # whatever is wrong in there, it is the scene's fault
        arena.__dict__.clear()
        arena.__dict__.update(old)
        raise SceneError("not a scene for this version") from e
    for mind in dying:                          # one that died a moment ago did die
        mind.note_death()
    arena.hand.drop()


# --- what is fixed ----------------------------------------------------------------------------------
Fixed = collections.namedtuple("Fixed", "names things classes new")
Fixed.__doc__ = "names: id of a thing or class -> its name; things, classes: and back; new: class -> a new one (_new)."


def _fixed(arena, rigs):
    rigs = dict(rigs or {}, **{arena.rig_spec.view: arena.rig_spec})
    modules = {n[5:]: m for n, m in sys.modules.items() if n.startswith("papa.") and n[5:] not in APART and m is not None}
    return _find_fixed(tuple(sorted(modules.items())), tuple(sorted(rigs.items(), key=lambda pair: pair[0])))


@functools.lru_cache(maxsize=2)
def _find_fixed(modules, rigs):
    names, things, classes = {}, {}, {}
    todo = collections.deque(("rig." + view, spec) for view, spec in rigs)
    for name, module in modules:
        for k, v in vars(module).items():
            if isinstance(v, type) and _ours(v):
                classes[v.__module__[5:] + "." + v.__name__] = v
            elif not k.startswith("__"):
                todo.append((name + "." + k, v))
    while todo:
        path, v = todo.popleft()
        if type(v) in PLAIN or id(v) in names or type(v) is tuple and all(type(x) in PLAIN for x in v):
            continue                            # (such a tuple is no table: the same numbers may stand elsewhere)
        if isinstance(v, types.FunctionType):
            inside = ()
        elif isinstance(v, dict):
            inside = v.items()
        elif isinstance(v, (list, tuple)) and not hasattr(v, "_fields"):
            inside = enumerate(v)
        elif isinstance(v, (set, frozenset, bytes)):
            inside = ()
        elif _ours(type(v)):
            inside = [(n, getattr(v, n)) for n in _attributes(v)]
        else:
            continue
        if isinstance(v, types.FunctionType) and not v.__module__.startswith("papa."):
            continue
        names[id(v)] = path
        things[path] = v
        todo.extend(("%s/%s" % (path, k), x) for k, x in inside if type(x) not in PLAIN)    # (most are numbers)
    names.update((id(c), n) for n, c in classes.items())
    return Fixed(names, things, classes, {})


def _ours(cls):
    return cls.__module__.startswith("papa.")


def _attributes(thing, skip=()):
    """The names of what it has now."""
    if isinstance(thing, tuple):
        return thing._fields
    slots = [s for c in type(thing).__mro__ for s in c.__dict__.get("__slots__", ()) if hasattr(thing, s)]
    return [n for n in slots + list(getattr(thing, "__dict__", ())) if n not in skip]


# --- writing ----------------------------------------------------------------------------------------
def _written(v, put, fixed):
    """The thing as a list, or None: it cannot be data."""
    t = type(v)
    if id(v) in fixed.names:
        return ["=", fixed.names[id(v)]]
    if id(t) in fixed.names:
        return ["o", fixed.names[id(t)], {n: put(getattr(v, n)) for n in _attributes(v, getattr(t, "NOT_IN_SCENE", ()))}]
    if t is random.Random:
        version, state, gauss = v.getstate()
        return ["r", version, gauss] + list(state)
    if t is collections.deque:
        return ["q", v.maxlen] + [put(x) for x in v]
    if t is functools.partial:
        return ["p", put(v.func), put(v.args), put(v.keywords)]
    if t is types.MethodType:
        return ["m", put(v.__self__), v.__name__]
    if t in BYTES.values():
        return ["b" if t is bytes else "B", v.decode("latin-1")]
    if isinstance(v, dict) and t.__module__ != "collections":       # (in .rpy files it is the engine's own kind)
        return ["d"] + [put(x) for pair in v.items() for x in pair]
    for tag, kind in ROWS:
        if isinstance(v, kind):
            return [tag] + _each(put, v)
    return None


def _each(do, values):
    """do(x) for each; most rows are long and only numbers, which stay as they are."""
    return list(values) if PLAIN.issuperset(map(type, values)) else [do(x) for x in values]


def _values(thing):
    return thing[2].values() if thing and thing[0] == "o" else thing or ()


# --- reading ----------------------------------------------------------------------------------------
def _build(arena, data, fixed, kept):
    """Make the arena what is in the data, everything in it new, and `kept`."""
    things, made, todo = data["things"], {0: arena}, [0]

    def get(v):
        return v if type(v) is not list else made[v[0]] if v[0] in made else make(v[0])

    def make(i):
        tag, *values = things[i]
        if tag == "=":
            v = fixed.things[values[0]]
        elif tag == "o" and issubclass(fixed.classes[values[0]], tuple):
            v = fixed.classes[values[0]](**{n: get(x) for n, x in values[1].items()})
        elif tag in FIXED_ROWS:
            v = FIXED_ROWS[tag](_each(get, values))
        elif tag in BYTES:
            v = BYTES[tag](values[0].encode("latin-1"))
        elif tag == "p":
            v = functools.partial(get(values[0]), *get(values[1]), **get(values[2]))
        elif tag == "m":
            v = types.MethodType(getattr(type(get(values[0])), values[1]), get(values[0]))
        elif tag == "r":
            v = random.Random(0)
            v.setstate((values[0], tuple(values[2:]), values[1]))
        elif tag == "?":
            v = None
        else:                                   # what may lead back to itself: empty first
            v = (object.__new__(fixed.classes[values[0]]) if tag == "o" else collections.deque(maxlen=values[0]) if tag == "q"
                 else {"l": list, "s": set, "d": dict}[tag]())
            todo.append(i)
        made[i] = v
        return v

    if things[0][:2] != ["o", fixed.names[id(arena_.Arena)]]:
        raise SceneError("not a room")
    arena.__dict__.clear()
    arena.__dict__.update(kept)
    whole = []
    for i in todo:                              # it grows on the way
        v, (tag, *values) = made[i], things[i]
        if tag == "o":
            for n, x in values[1].items():
                setattr(v, n, get(x))
            whole.append(v)
        elif tag == "d":
            v.update(zip(map(get, values[::2]), map(get, values[1::2])))
        elif tag == "s":
            v.update(_each(get, values))
        else:
            v.extend(_each(get, values[1:] if tag == "q" else values))
    _fill(whole, arena, fixed)


def _fill(whole, arena, fixed):
    """Give the loaded things what new ones have and they do not."""
    new = fixed.new
    if not new:
        new.update(_new(arena))
    tables = {id(x): x for x in fixed.things.values()}
    for v in whole:
        like = new.get(type(v))
        lacks = [n for n in _attributes(like) if not hasattr(v, n)] if like is not None else ()
        if lacks:                               # what hangs on the new one hangs on the loaded one then
            memo = {id(new[arena_.Arena]): arena, id(like): v}
            memo.update((id(getattr(like, n)), getattr(v, n)) for n in _attributes(like)
                        if n not in lacks and _ours(type(getattr(like, n))))
            memo = collections.ChainMap(memo, tables)
            for n in lacks:
                setattr(v, n, copy.deepcopy(getattr(like, n), memo))


def _new(arena):
    """{class: one of it} of what is in a new room with one thing of each kind in it."""
    room = arena_.Arena(ROOM[0], ROOM[1], arena.rig_spec, arena.level, seed=0)
    room.props.spawn("knife", 100.0, 100.0)
    room.traps.place("saw", 200.0, 100.0)
    wet = arena_.Arena(ROOM[0], ROOM[1], arena.rig_spec, arena.level, seed=0, pool=POOL)
    new, seen, todo = {}, set(), [wet, room]    # the last first: a scene from before there was water gets none
    while todo:
        v = todo.pop()
        if type(v) in PLAIN or id(v) in seen:
            continue
        seen.add(id(v))
        if _ours(type(v)):
            new.setdefault(type(v), v)
            todo.extend(getattr(v, n) for n in _attributes(v))
        elif isinstance(v, dict):
            todo.extend(v.values())
        elif isinstance(v, (list, tuple, set, collections.deque)) and not PLAIN.issuperset(map(type, v)):
            todo.extend(v)
    return new


# --- names and files --------------------------------------------------------------------------------
def _tied(arena, slack):
    return any(ln.slack == slack and getattr(end, "bone", None) is not None for ln in arena.props.links for end in ln.ends())


TITLES = (                  # the first that is so
    ("In pieces", lambda arena: any(b.piece for b in arena.body.bones) or arena.body.gone),
    ("Pinned", lambda arena: _tied(arena, False)),
    ("Hanging", lambda arena: _tied(arena, True) and arena.actor.motion.hung),
    ("Tied", lambda arena: _tied(arena, True)),
    ("Stabbed", lambda arena: arena.props.stuck),
    ("Standing", lambda arena: arena.body.upright()),
    ("Lying", lambda arena: True),
)


def title(arena):
    """What a scene of the room is called."""
    return next(name for name, so in TITLES if so(arena))


def names(folder):
    """The scenes in the folder, the newest first."""
    try:
        with os.scandir(folder) as found:
            files = [(f.stat().st_mtime_ns, f.name[:-len(SUFFIX)]) for f in found if f.name.endswith(SUFFIX)]
    except OSError:                             # there is no folder before the first scene
        return []
    return [name for _at, name in sorted(files, reverse=True)]


def save(folder, name, data):
    """Returns the name it got: with a number if there is one of that name. OSError if it cannot be written."""
    taken, n, free = names(folder), 1, name
    while free in taken:
        n += 1
        free = "%s %d" % (name, n)
    os.makedirs(folder, exist_ok=True)
    path = _path(folder, free)
    with open(path + ".part", "wb") as f:       # moved there when it is whole
        f.write(zlib.compress(json.dumps(data, separators=(",", ":")).encode("ascii"), 3))
    os.replace(path + ".part", path)
    return free


def load(folder, name):
    try:
        with open(_path(folder, name), "rb") as f:
            return json.loads(zlib.decompress(f.read()))
    except (OSError, ValueError, zlib.error) as e:
        raise SceneError("the file is damaged") from e


def delete(folder, name):
    os.remove(_path(folder, name))


def _path(folder, name):
    return os.path.join(folder, name + SUFFIX)
