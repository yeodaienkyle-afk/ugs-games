"""What is in the tray.

Pure simulation (no Ren'Py, no sound). Every tool takes the papa.arena.Arena as ctx. How the
Ren'Py layer drives them, by kind:
- "item": tool.spawn(ctx) puts one in the room, spawn(ctx, x, y) at a spot. That is all: the hand
  (papa.hand) then grips, swings and triggers it like anything else;
- "mode": the cursor works for the tool until the mode is left: on_press(ctx, x, y),
  on_drag(ctx, x, y) and on_release(ctx) from the mouse. A trap is placed once, `once` is set. With `right`
  set the left button stays the hand's, and the right one works for the tool: on_right(ctx, x, y), and
  cancel(ctx) when it is put away;
- "admin": instant, activate(ctx).
- "body": something for one of the bodies (papa.serums): give(ctx, actor); with only one in the room there is nothing to
  choose, else the cursor picks him.
category groups the tray (CATEGORIES); one without is not in the tray and has a key instead. Tools keep no state of their own (all of it lives on the
arena), so TOOLS is safe to share. `sound` is a papa.sounds id for its use: a gun's
shot, a fuse (see papa.sounds.event_sound).
"""
from papa import items
from papa.arena import Arena
from papa.items import ITEMS, Gun
from papa.physics import GRAVITY
from papa.serums import SERUMS
from papa.traps import TRAPS

CATEGORIES = items.CATEGORIES + ("traps", "powers", "body")

SPAWN_UP = 326.0            # px over the floor: where a new item appears, to fall into place
SPAWN_CLEAR = 60.0          # px between a new item and him, or what lies about
SPAWN_SPOTS = 17

GRAVITY_MODES = (("normal", GRAVITY), ("off", 0.0), ("flipped", -GRAVITY), ("heavy", GRAVITY * 2.2))


class Tool(object):
    """Base tool: every hook does nothing."""
    kind = "mode"
    category = None
    once = False
    right = False

    def __init__(self, tool_id, label, sound=None):
        self.id = tool_id
        self.label = label
        self.sound = sound

    def on_press(self, ctx, x, y):
        """False: there was nothing for it at (x, y)."""

    def on_drag(self, ctx, x, y):
        pass

    def on_release(self, ctx):
        pass

    def on_right(self, ctx, x, y):
        pass

    def cancel(self, ctx):
        pass


class Item(Tool):
    """Anything in papa.items."""
    kind = "item"

    def __init__(self, tool_id):
        spec = ITEMS[tool_id]
        Tool.__init__(self, tool_id, spec.label, spec.sound)
        self.category = spec.category

    def spawn(self, ctx, x=None, y=None):
        """One more of it at (x, y), or where there is room near him."""
        if x is None:
            x, y = free_spot(ctx, ITEMS[self.id])
        return ctx.props.spawn(self.id, x, y)


def free_spot(ctx, spec):
    """(x, y) in the air, as near to the middle of what the player sees as it goes without the item
    touching him or landing on another one."""
    left, top, right, bottom = ctx.world.bounds
    if ctx.seen is not None:
        left, top, right, bottom = max(left, ctx.seen[0]), max(top, ctx.seen[1]), min(right, ctx.seen[2]), min(bottom, ctx.seen[3])
    side = ctx.around((left + right) / 2.0)             # not into the glass of the water tank
    if min(right, side[1]) - max(left, side[0]) > spec.w + 40.0:
        left, right = max(left, side[0]), min(right, side[1])
    half = spec.w * 0.5
    y = max(top + spec.h * 0.5, bottom - SPAWN_UP)
    taken = []
    for actor in ctx.actors:
        xs = [p.x for p in actor.body.P.values()]
        taken.append((min(xs), max(xs)))
    taken += [(p.x - p.spec.w * 0.5, p.x + p.spec.w * 0.5) for p in ctx.props.items]
    span = right - left - spec.w - 40.0
    spots = [left + half + 20.0 + span * i / (SPAWN_SPOTS - 1) for i in range(SPAWN_SPOTS)]

    def clear(x):
        return min([SPAWN_CLEAR] + [max(a - x - half, x - half - b) for a, b in taken])
    return max(spots, key=lambda x: (clear(x), -abs(x - (left + right) / 2.0))), y


class PlaceTrap(Tool):
    category = "traps"
    once = True

    def on_press(self, ctx, x, y):
        ctx.traps.place(self.id, x, y)


class Rope(Tool):
    """Two right clicks lay a rope from one spot to the other, or to what the hand holds."""
    right = True

    def on_right(self, ctx, x, y):
        """What papa.props.Props.rope_point says of it."""
        return ctx.props.rope_point(x, y)

    def cancel(self, ctx):
        ctx.props.rope_from = None


class Pin(Tool):
    """Click a spot of him or an item to fix it in place; click the pin to take it out."""

    def on_press(self, ctx, x, y):
        ctx.props.pin(x, y)


class Admin(Tool):
    """Instant: activate(ctx) calls run(ctx)."""
    kind = "admin"
    category = "powers"

    def __init__(self, tool_id, label, run, **kw):
        Tool.__init__(self, tool_id, label, **kw)
        self.run = run

    def activate(self, ctx):
        self.run(ctx)


class Give(Tool):
    """A row of papa.serums.SERUMS."""
    kind = "body"
    category = "body"
    once = True

    def give(self, ctx, actor):
        actor.serums.use(self.id)

    def works_in(self, ctx, actor):
        """Whether it is a lasting one that is in him now."""
        return actor.serums.on(self.id)

    def on_press(self, ctx, x, y):
        actor = ctx.actor_at(x, y)
        if actor is None:
            return False
        self.give(ctx, actor)


def toggle_pause(ctx):
    ctx.paused = not ctx.paused


def gravity_mode(ctx):
    """The name in GRAVITY_MODES of the room's gravity now."""
    return next((name for name, g in GRAVITY_MODES if g == ctx.world.gravity), GRAVITY_MODES[0][0])


def next_gravity(ctx):
    names = [name for name, _ in GRAVITY_MODES]
    ctx.world.gravity = GRAVITY_MODES[(names.index(gravity_mode(ctx)) + 1) % len(names)][1]


def clear_room(ctx):
    """An empty room: no items, ropes, traps, stains or extra bodies. The body last touched
    stays as he is, with what is in him."""
    ctx.hand.drop()
    ctx.props.clear()
    ctx.traps.clear()
    ctx.fire.clear()
    ctx.explosives = []
    keep = ctx.actor
    for actor in list(ctx.actors):
        if actor is not keep:
            ctx.remove_actor(actor)
    ctx.effects.clear()


def add_body(ctx):
    ctx.add_actor(ctx.free_place())


TOOLS = [Item(kind) for kind, spec in ITEMS.items() if spec.category in CATEGORIES] + [
    Rope("rope", "Rope"),
    Pin("pin", "Pin"),
] + [PlaceTrap(kind, label) for kind, label in TRAPS.items()] + [
    Admin("respawn", "Respawn", Arena.respawn),
    Admin("slowmo", "Slow-mo", Arena.toggle_slowmo),
    Admin("pause", "Pause", toggle_pause),
    Admin("gravity", "Gravity", next_gravity),
    Admin("clear", "Clear", clear_room),
    Admin("add_body", "Add dad", add_body),
] + [Give(name, serum.label) for name, serum in SERUMS.items()]
TOOL_BY_ID = {t.id: t for t in TOOLS}
