"""The hidden admin console: the command table, reading a typed line, suggestions, history, running.

Pure logic (no Ren'Py). The Ren'Py layer (playground/pg_console.rpy) draws a Console, feeds it keys and
gives it the game's Powers. Typed text is only ever compared with the names in the tables here, never run.

A new command is one row in COMMANDS: its arguments name a kind (KINDS), which supplies their suggestions
and checks what was typed. Nothing can act on natsuki: Console.enter finds her name before it looks at
anything else, and then runs nothing. The other people who are not here, and the commands that only talk,
are words in papa.console_lore. All of that belongs to the story: without it (papa.story) there are only the
commands that do something, and nobody has a name but him.
"""
import collections
import difflib
import re
import textwrap
import unicodedata

from papa import console_lore, damage, story
from papa.arena import MAX_BODIES
from papa.items import ITEMS
from papa.onlooker import Onlooker
from papa.serums import SERUMS
from papa.tools import GRAVITY_MODES, TOOL_BY_ID, gravity_mode
from papa.traps import SIZES, TRAPS

TYPED = frozenset(map(chr, range(32, 127))) - set("%{|}~")     # what can be typed: the font lacks these
MOST = 36                   # letters of a line: what fits in the box beside the prompt
COLUMNS = 37                # letters of a line of an answer
ROWS = 6                    # lines of answers under the input
CHOICES = 8                 # suggestions shown at once
CLOSE = 0.6                 # how alike a typo and a name must be to ask "did you mean"
DEATHS_SHOWN = 3            # causes named by the command deaths
TRAP_GAP = 40.0             # px between the middle of him and a trap set in front of him

PAPA = "papa"
ALL = "all"
NATSUKI = "natsuki"
NATSUKI_ANSWER = "she is not here."

Arg = collections.namedtuple("Arg", "name kind optional", defaults=(False,))
Reading = collections.namedtuple("Reading", "her feel actors", defaults=(False, None, ()))
Reading.__doc__ = """What a line says to the one who reads along (papa.onlooker): her: natsuki's name is in it;
feel: how he takes the command (a key of onlooker.FEELS) if it can be run as it stands; actors: those it is aimed at."""
Absent = collections.namedtuple("Absent", "name answers")          # one of console_lore.PEOPLE: no command runs on them
Suggestion = collections.namedtuple("Suggestion", "text line")     # what the list shows, and the input once taken


class Command(collections.namedtuple("Command", "name args help run natsuki feel aliases secret",
                                     defaults=(None, None, (), False))):
    """run(console, *values) does it and returns the answer. natsuki: the answer if it is aimed at her
    (None: NATSUKI_ANSWER). feel: see Reading. secret: never suggested nor listed."""
    __slots__ = ()

    @property
    def names(self):
        return (self.name,) + self.aliases

    @property
    def usage(self):
        return " ".join((self.name,) + tuple(placeholder(a) for a in self.args))


def placeholder(arg):
    return ("[%s]" if arg.optional else "<%s>") % arg.name


def plain(text):
    """text as it is compared: small letters, single spaces, no underscores."""
    return " ".join(text.lower().replace("_", " ").split())


def matching(typed, names):
    """The names that begin with what was typed, then those that have it inside."""
    typed = plain(typed)
    return [n for n in names if n.startswith(typed)] + [n for n in names if typed in n and not n.startswith(typed)]


def nearest(typed, names):
    return next(iter(difflib.get_close_matches(plain(typed), names, 1, CLOSE)), None)


# --- the kinds of argument ----------------------------------------------------------------------
class Kind(object):
    """what: the word for one of them; options(console): {text: value} of all that fit there now."""

    def __init__(self, what, options):
        self.what, self.options = what, options

    def read(self, rest, console):
        """(value, what is left of rest) of the longest option that rest begins with, or None."""
        options = self.options(console)
        for text in sorted(options, key=len, reverse=True):
            if rest == text or rest.startswith(text + " "):
                return options[text], rest[len(text):].strip()
        return None


class Number(Kind):
    """A whole number from lo to hi. (No command takes one yet: the dials of part 8a will.)"""

    def __init__(self, lo, hi):
        Kind.__init__(self, "number from %d to %d" % (lo, hi), lambda console: {})
        self.lo, self.hi = lo, hi

    def read(self, rest, console):
        word, _, left = rest.partition(" ")
        if not re.fullmatch("-?[0-9]{1,9}", word) or not self.lo <= int(word) <= self.hi:
            return None
        return int(word), left


class CommandName(Kind):
    """A command: the open ones are suggested, a secret one is known by those who know its name."""

    def __init__(self):
        Kind.__init__(self, "command", lambda console: {c.name: c for c in console.commands if not c.secret})

    def read(self, rest, console):
        word, _, left = rest.partition(" ")
        command = console.command(word)
        return command and (command, left)


class Text(Kind):
    """The rest of the line, whatever it is."""

    def __init__(self):
        Kind.__init__(self, "text", lambda console: {})

    def read(self, rest, console):
        return rest, ""


def bodies(console):
    """{papa, papa 2...: (the Actor,)}"""
    return {PAPA + (" %d" % (i + 1) if i else ""): (a,) for i, a in enumerate(console.arena.actors)}


ABSENT = {name: Absent(name, answers) for name, answers in console_lore.PEOPLE.items()}


def absent():
    """{name: what stands for them}: the people who are not here."""
    return dict({NATSUKI: ()}, **ABSENT) if story.TOLD else {}


def one_of_them(console):
    return dict(bodies(console), **absent())


def who(console):
    return dict(bodies(console), **{ALL: tuple(console.arena.actors)}, **absent())


def named(table):
    """{the name as typed: id} of a table whose keys are ids."""
    return {plain(i): i for i in table}


KINDS = {
    "who": Kind("person", who),
    "one": Kind("person", one_of_them),
    "item": Kind("item", lambda console: named(ITEMS)),
    "trap": Kind("trap", lambda console: named(TRAPS)),
    "level": Kind("level", lambda console: named(damage.VIOLENCE)),
    "gravity": Kind("gravity", lambda console: named(dict(GRAVITY_MODES))),
    "view": Kind("view", lambda console: named(console.powers.views)),
    "switch": Kind("setting", lambda console: {"on": True, "off": False}),
    "effect": Kind("effect", lambda console: named([i for i in SERUMS if i != "heal"])),       # heal has its own command
    "command": CommandName(),
    "file": Kind("file", lambda console: console_lore.FILES),
    "text": Text(),
}


# --- what the commands do -----------------------------------------------------------------------
class Powers(object):
    """What a command can do to a bare arena. The game puts its own in place of whatever has a button,
    a sound or a saved setting."""
    views = ()
    view = None             # the one in use

    def __init__(self, arena):
        self.arena = arena

    def use(self, tool_id):
        """What a click on it in the tray does."""
        tool = TOOL_BY_ID[tool_id]
        if tool.kind == "item":
            tool.spawn(self.arena)
        elif tool.kind == "body":
            tool.give(self.arena, self.arena.actor)
        else:
            tool.activate(self.arena)

    def done(self, tool_id=None):
        """The arena was changed directly, in the way of this tool."""

    def set_level(self, level):
        self.arena.set_level(level)

    def set_view(self, view):
        self.view = view


def called(console, actors):
    if len(actors) > 1:
        return "every papa"
    return next(name for name, (a,) in bodies(console).items() if a is actors[0])


def each(console, actors, act):
    """act() with each of them as the arena's current one."""
    arena = console.arena
    was = arena.actor
    for a in actors:
        arena.actor = a
        act()
    arena.actor = was


def in_turn(console, key, answers):
    """The next of these answers each time key asks, then from the first again."""
    at = console.asked[key]
    console.asked[key] += 1
    return answers[at % len(answers)]


def helped(console, command=None):
    """All names do not fit the box at once: each help shows the next page of them."""
    if command is None:
        names = textwrap.wrap(" ".join(c.name for c in console.commands if not c.secret), COLUMNS)
        size = ROWS - 1
        pages = [" ".join(names[i:i + size]) for i in range(0, len(names), size)]
        if len(pages) == 1:
            return pages[0]
        return in_turn(console, "help", ["%s (%d/%d)" % (p, i + 1, len(pages)) for i, p in enumerate(pages)])
    also = " also: %s." % ", ".join(command.aliases) if command.aliases else ""
    return "%s - %s%s" % (command.usage, command.help, also)


def heal(console, actors):
    each(console, actors, lambda: console.powers.use("heal"))
    return "%s healed successfully." % called(console, actors)


def apply(console, effect, actors):
    """A lasting one is taken away again if all of them have it."""
    word, who = plain(effect), called(console, actors)
    removing = all(a.serums.on(effect) for a in actors)
    each(console, tuple(a for a in actors if a.serums.on(effect) == removing), lambda: console.powers.use(effect))
    return ("%s removed from %s." if removing else "%s applied to %s.") % (word, who)


def respawn(console, actors):
    each(console, actors, lambda: console.powers.use("respawn"))
    return "%s respawned successfully." % called(console, actors)


def kill(console, actors):
    # one whose soul is not back in him yet has nothing to lose
    alive = tuple(a for a in actors if a.brain.state != "broken" and not a.brain.empty)
    if not alive:
        return "%s is already dead." % called(console, actors)
    each(console, alive, lambda: console.arena.injury.die("command"))
    for a in alive:
        a.mind.note_death()     # now, for `deaths`: a paused room has no next frame
    console.powers.done()
    left = tuple(a for a in alive if a.brain.state != "broken")
    if left:                    # papa.serums: there is something in him
        return "%s cannot die." % called(console, left)
    return "%s killed successfully." % called(console, alive)


def give(console, item):
    console.powers.use(item)
    return "%s given successfully." % plain(item)


def set_trap(console, trap):
    """Right in front of him, as near as it fits."""
    body = console.arena.body
    x, y = body.torso_centre()
    TOOL_BY_ID[trap].on_press(console.arena, x + body.facing * (SIZES[trap][0] / 2.0 + TRAP_GAP), y)
    console.powers.done(trap)
    return "%s set successfully." % plain(trap)


def clear(console):
    console.powers.use("clear")
    return "room cleared successfully."


def clone(console):
    if len(console.arena.actors) >= MAX_BODIES:
        return "limit reached: %d bodies." % MAX_BODIES
    console.powers.use("add_body")
    return "%s added successfully." % called(console, (console.arena.actors[-1],))


def remove(console, actors):
    if len(console.arena.actors) < 2:
        return "cannot remove the last one."
    name = called(console, actors)
    console.arena.remove_actor(actors[0])
    console.powers.done("clear")
    return "%s removed successfully." % name


def switch(tool_id, words, is_on):
    """A command that sets what a tray button toggles."""
    def run(console, on):
        state = "on" if on else "off"
        if is_on(console.arena) == on:
            return "%s is already %s." % (words, state)
        console.powers.use(tool_id)
        return "%s is %s." % (words, state)
    return run


def gravity(console, mode):
    if gravity_mode(console.arena) == mode:
        return "gravity is already %s." % mode
    console.arena.world.gravity = dict(GRAVITY_MODES)[mode]
    console.powers.done("gravity")
    return "gravity set to %s successfully." % mode


def setting(words, now, change):
    """A command that sets one of the pause menu's choices."""
    def run(console, value):
        if now(console) == value:
            return "%s is already %s." % (words, plain(value))
        change(console, value)
        return "%s set to %s successfully." % (words, plain(value))
    return run


def restrain(console):
    chained = [a for a in console.arena.actors if a.soul.restrain()]
    console.powers.done()
    return "soul restrained successfully." if chained else "no loose soul found."


def release(console):
    freed = [a for a in console.arena.actors if a.soul.let_go()]
    console.powers.done()
    return "soul released successfully." if freed else "no restrained soul found."


def close(console):
    console.close()
    return ""


def talk(name):
    """A command that only talks (console_lore.TALK)."""
    help_line, answers = console_lore.TALK[name]
    return Command(name, (), help_line, lambda console: in_turn(console, name, answers),
                   feel="parole" if name == "parole" else None)


def about(name):
    """...and one that says something of him (console_lore.PAPA)."""
    return lambda console, actors: in_turn(console, name, console_lore.PAPA[name])


def uptime(console):
    minutes = int(console.arena.memory.seconds // 60)
    return "up %d h %d min." % divmod(minutes, 60)


def deaths(console):
    memory = console.arena.memory
    if not memory.died:
        return "0 recorded."
    most = sorted(memory.deaths.items(), key=lambda d: -d[1])[:DEATHS_SHOWN]
    return "%d recorded. top causes: %s." % (memory.died, ", ".join("%s %d" % (console_lore.DEATHS.get(cause, cause), times)
                                                                     for cause, times in most))


WHO, ONE = (Arg("who", "who"),), (Arg("who", "one"),)
ON_OFF = (Arg("on/off", "switch"),)

WORKING = (                 # these do something
    Command("help", (Arg("command", "command", True),), "lists the commands, or explains one.", helped),
    Command("heal", WHO, "mends the body where it lies.", heal, "natsuki is not here. she is safe where she is.", "heal"),
    Command("apply", (Arg("effect", "effect"), Arg("who", "who")), "changes a body. again to undo it.", apply,
            "she stays as she is."),
    Command("respawn", WHO, "builds a new body.", respawn,
            "she does not need it.", "respawn"),
    Command("kill", WHO, "kills the body.", kill, "no.", "kill"),
    Command("give", (Arg("item", "item"),), "adds an item to the room.", give, aliases=("spawn",)),
    Command("trap", (Arg("trap", "trap"),), "sets a trap in front of him.", set_trap, feel="trap"),
    Command("clear", (), "empties the room.", clear),
    Command("clone", (), "adds another body.", clone, feel="clone"),
    Command("remove", ONE, "removes a body.", remove, "she was never in this room.", "remove"),
    Command("slowmo", ON_OFF, "slows time down.", switch("slowmo", "slow motion", lambda arena: arena.time_scale < 1.0)),
    Command("pause", ON_OFF, "pauses the room.", switch("pause", "pause", lambda arena: arena.paused)),
    Command("gravity", (Arg("mode", "gravity"),), "sets the gravity.", gravity),
    Command("level", (Arg("level", "level"),), "sets the violence level. resets him.",
            setting("level", lambda c: c.arena.level, lambda c, v: c.powers.set_level(v))),
    Command("view", (Arg("view", "view"),), "sets the side he is seen from.",
            setting("view", lambda c: c.powers.view, lambda c, v: c.powers.set_view(v))),
    Command("restrain", (), "chains a loose soul.", restrain),
    Command("release", (), "releases a chained soul.", release),
    Command("uptime", (), "time spent in this room.", uptime),
    Command("deaths", (), "counts his deaths by cause.", deaths),
    Command("close", (), "closes the console.", close, aliases=("exit",)),
)
LORE = (                    # these only answer, and belong to the story
    # --- not in any list
    Command("delete", WHO, "deletes a character.", lambda console, actors: "the soul is protected.", "no.", "delete",
            secret=True),
    Command("forgive", WHO, "undocumented.", lambda console, actors: "NotImplementedError",
            "she did nothing wrong.", "forgive", secret=True),
    Command("whoami", (), "shows the current user.", lambda console: "admin.", secret=True),
    # --- in the list
    Command("whois", WHO, "looks up a person.", about("whois"), "no record in this room."),
    Command("ping", WHO, "checks for a reply.", about("ping"), "let her be."),
    Command("ls", (), "lists the files.", lambda console: " ".join(console_lore.FILES)),
    Command("cat", (Arg("file", "file"),), "prints a file.", lambda console, text: text),
) + tuple(talk(name) for name in console_lore.TALK) + (
    Command("echo", (Arg("text", "text"),), "prints the text.", lambda console, text: text),
    Command("sudo", (Arg("text", "text", True),), "runs a command as admin.",
            lambda console, text="": "already running as admin."),
    Command("python", (Arg("text", "text", True),), "runs code.",
            lambda console, text="": "python is disabled."),
    # --- not in any list
    Command("just", (Arg("text", "text", True),), "undocumented.",
            lambda console, text="": "just monika.", secret=True),
    Command('os.remove("characters/monika.chr")', (), "deletes a file.",
            lambda console: console_lore.denied("characters/monika.chr"), secret=True),
)
COMMANDS = WORKING + LORE


# --- the console --------------------------------------------------------------------------------
class Console(object):
    """One line of input with its suggestions, the lines run before, and the answers. spot: (x, y) of the
    middle of its box in the room, where he looks."""

    def __init__(self, powers, spot, commands=None):
        self.powers = powers
        self._commands = commands       # None: those of this version of the game
        self.onlooker = Onlooker(powers.arena, *spot)
        self.open = False
        self.history = []
        self.asked = collections.Counter()      # in_turn's: key -> times
        self._reset()

    arena = property(lambda self: self.powers.arena)
    commands = property(lambda self: self._commands or (COMMANDS if story.TOLD else WORKING))

    def _reset(self):
        self.text = ""
        self.ran = False            # text is the line just run: the next key starts a new one
        self.answers = []           # newest first
        self.picked = 0             # of suggestions()
        self._walk = None           # index into history while walking it

    def start(self):
        self._reset()
        self.open = True
        self.onlooker.start()

    def close(self):
        if self.open:
            self.open = False
            self.onlooker.stop()

    # --- typing ---------------------------------------------------------------------------
    def type(self, letters):
        """Letters that are not TYPED are left out. One with an accent counts without it: where the console's key
        is an accent, it lands on the first letter typed."""
        letters = "".join(unicodedata.normalize("NFD", c)[0] for c in letters)
        letters = "".join(c for c in letters if c in TYPED)
        if letters:
            self._edit((("" if self.ran else self.text) + letters).lstrip()[:MOST])

    def erase(self):
        self._edit("" if self.ran else self.text[:-1])

    def _edit(self, text, walk=None):
        self.text, self._walk = text, walk
        self.ran, self.picked = False, 0
        self.onlooker.read(self.reading())

    def complete(self, index=None):
        """Take a suggestion: the chosen one, or the one at index."""
        found = self.suggestions()
        index = self.picked if index is None else index
        if 0 <= index < len(found):
            self._edit(found[index].line[:MOST])

    def move(self, step):
        """Up (-1) or down (1): the suggestions, or on an empty line the history."""
        found = self.suggestions()
        if found:
            self.picked = (self.picked + step) % len(found)
        elif self._walk is not None or self.ran or not self.text:
            last = len(self.history)
            at = (last if self._walk is None else self._walk) + step
            if at >= last:
                if self._walk is not None:
                    self._edit("")
            elif last:
                self._edit(self.history[max(0, at)], max(0, at))

    # --- reading a line -------------------------------------------------------------------
    def command(self, name):
        """The command of this name, open or secret, or None."""
        return next((c for c in self.commands if plain(name) in c.names), None)

    def parse(self, text):
        """(command, its values, what is wrong) of a line; the first and the last can be None."""
        name, _, rest = plain(text).partition(" ")
        command = self.command(name)
        if command is None:
            near = nearest(name, [n for c in self.commands if not c.secret for n in c.names])
            return None, (), 'no such command: "%s".%s' % (name, ' did you mean "%s"?' % near if near else "")
        values, usage = [], "usage: " + command.usage
        for arg in command.args:
            if not rest:
                return command, values, None if arg.optional else usage
            kind, typed = KINDS[arg.kind], rest
            got = kind.read(rest, self)
            if got is None or (got[1] and arg is command.args[-1]):
                near = nearest(typed, list(kind.options(self)))
                hint = ' did you mean "%s"?' % near if near and near != typed else " " + usage
                return command, values, 'no such %s: "%s".%s' % (kind.what, typed, hint)
            values.append(got[0])
            rest = got[1]
        return command, values, usage if rest else None

    def reading(self):
        """The line as he reads it."""
        if names_her(self.text):
            return Reading(True)
        command, values, wrong = self.parse(self.text)
        if wrong or command.feel is None:
            return Reading()
        aimed = [v for arg, v in zip(command.args, values) if arg.kind in ("who", "one")]
        if any(isinstance(v, Absent) for v in aimed):
            return Reading()
        return Reading(False, command.feel, aimed[0] if aimed else (self.arena.actor,))

    def suggestions(self):
        """What the word being typed could become."""
        if self.ran or self._walk is not None or not self.text:
            return []
        name, space, rest = self.text.partition(" ")
        if not space:
            return [Suggestion(usage, line) for usage, line in self._commands_like(name) if line != name]
        command = self.command(name)
        if command is None or command.secret:
            return []
        before, rest = self.text[:len(self.text) - len(rest)], rest.lstrip()
        for i, arg in enumerate(command.args):
            kind, more = KINDS[arg.kind], i + 1 < len(command.args)
            got = kind.read(plain(rest), self)
            if more and got and (got[1] or rest.endswith(" ")):
                before, rest = before + rest[:len(rest) - len(got[1])].rstrip() + " ", got[1]
                continue
            return [Suggestion(v, before + v + (" " if more else ""))
                    for v in matching(rest, list(kind.options(self))) if v != plain(rest)]
        return []

    def _commands_like(self, typed):
        """[(usage, line)]: a command shows under the first of its names that matches."""
        found = []
        for c in self.commands:
            for name in () if c.secret else c.names:
                if name in matching(typed, [name]):
                    found.append((not name.startswith(plain(typed)), name + c.usage[len(c.name):], name + (" " if c.args else "")))
                    break
        return [f[1:] for f in sorted(found, key=lambda f: f[0])]

    def ghost(self):
        """What is still to be typed after the text, as placeholders."""
        name, space, rest = self.text.partition(" ")
        command = self.command(name)
        if self.ran or command is None or command.secret:
            return ""
        rest = plain(rest)
        for i, arg in enumerate(command.args):
            if not rest:
                words = " ".join(placeholder(a) for a in command.args[i:])
                return words if self.text.endswith(" ") else " " + words
            got = KINDS[arg.kind].read(rest, self)
            if got is None:
                return ""
            rest = got[1]
        return ""

    # --- running --------------------------------------------------------------------------
    def enter(self):
        """Run the line."""
        line = " ".join(self.text.split())
        if self.ran or not line:
            return
        if self.history[-1:] != [line]:
            self.history.append(line)
        self.text, self.ran, self._walk = line, True, None
        self.answers.insert(0, self._answer(line))
        del self.answers[ROWS:]
        if self.open:
            self.onlooker.ran()

    def _answer(self, line):
        if names_her(line):         # before anything else: no command can act on her
            command = self.command(line.partition(" ")[0])
            return command and command.natsuki or NATSUKI_ANSWER
        command, values, wrong = self.parse(line)
        if wrong:
            return wrong
        absent = next((v for v in values if isinstance(v, Absent)), None)
        if absent:                  # nor on anybody else who is not here
            return absent.answers.get(command.name) or absent.answers[""]
        return command.run(self, *values)

    # --- what the box shows ---------------------------------------------------------------
    def lines(self):
        """The answers, newest first, as lines that fit the box; one that does not fit whole is left out."""
        out = []
        for answer in self.answers:
            wrapped = textwrap.wrap(answer, COLUMNS)
            if len(out) + len(wrapped) > ROWS:
                break
            out += wrapped
        return out

    def choices(self):
        """(index of the first, the suggestions shown): the part of the list around the chosen one."""
        found = self.suggestions()
        first = max(0, min(self.picked - CHOICES // 2, len(found) - CHOICES))
        return first, found[first:first + CHOICES]


def names_her(text):
    return story.TOLD and NATSUKI in re.findall("[a-z]+", text.lower())
