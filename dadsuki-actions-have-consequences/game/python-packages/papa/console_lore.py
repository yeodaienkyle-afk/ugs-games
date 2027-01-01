"""What the admin console (papa.console) says about people who are not here, files that do nothing and
commands that only talk. Words only: nothing in this file can do anything to the room.

The voice: a program after the end of the story. Short, dry, real Ren'Py, Python or shell output where there is one.
It states a result; it never jokes, explains the story or speaks for a character.
The world: there is one, overwritten so that papa was never in it, and locked. This room is outside it. So those
who live there exist but cannot be touched (denied), and what is not defined is papa.

To add some: a row in PEOPLE, FILES or TALK. Natsuki is not one of the PEOPLE: papa.console answers for her
itself, before it looks at anything else.
"""


def denied(path):
    """Python's own words for a file that is locked."""
    return "PermissionError: [Errno 13] Permission denied: '%s'" % path


def undefined(name):
    return "NameError: name '%s' is not defined" % name


NO_REPLY = "request timed out."

# name -> {command: its answer}; "" answers for every other command. All of them live in the world, and are left alone.
PEOPLE = {
    "monika": {
        "": denied("monika.chr"),
        "whois": "monika. president, literature club.",
        "ping": "reply from monika: time=0ms",          # the only one who does
    },
    "sayori": {
        "": denied("sayori.chr"),
        "whois": "sayori. vice president, literature club.",
        "ping": NO_REPLY,
    },
    "yuri": {
        "": denied("yuri.chr"),
        "whois": "yuri. member, literature club.",
        "ping": NO_REPLY,
    },
    "mc": {
        "": denied("mc"),
        "whois": "mc. member, literature club.",
        "ping": NO_REPLY,
    },
    "mom": {
        "": denied("mom"),
        "whois": "mom. married. one daughter.",
        "ping": NO_REPLY,
    },
    "dad": {
        "": denied("dad"),
        "whois": "dad. married. one daughter.",
        "ping": NO_REPLY,
    },
    "officer": {
        "": denied("officer"),
        "whois": "officer. on duty.",
        "ping": NO_REPLY,
    },
    "boss": {
        "": denied("boss"),
        "whois": "boss. office manager.",
        "ping": NO_REPLY,
    },
    "player": {
        "": undefined("player"),
        "whois": "player. administrator.",
        "ping": "reply from 127.0.0.1: time<1ms",
    },
}

# What the commands that only talk say of him.
PAPA = {
    "whois": (undefined("papa") + " 1 local copy found.",),
    "ping": ("reply from papa: time<1ms",),
}

# cause of death (papa.mind.Mind.note_death) -> the word for it, where it is not the cause itself
DEATHS = {"blood": "blood loss", "air": "suffocation", "water": "drowning", "head": "decapitation", "worn": "exhaustion"}

# file -> what is in it
FILES = {
    "papa.chr": "3 lines. end of file.",
    "soul.lock": "locked by admin.",
    "room.rpy": "label room: jump room",
    "traceback.txt": "I'm sorry, but an uncaught exception occurred. " + undefined("papa"),
    "notebook.txt": "no further entries.",
    "monika.chr": denied("monika.chr"),
    "sayori.chr": denied("sayori.chr"),
    "yuri.chr": denied("yuri.chr"),
}

# command -> (help line, its answers in turn)
TALK = {
    "ps": ("lists what is running.", ("pid 1: papa. running.",)),
    "worlds": ("lists the worlds.", ("1 world. read only.",)),
    "exits": ("lists the exits.", ("0 found.",)),
    "feed": ("status of the feed.", ("region 7: live.",)),
    "mail": ("checks his messages.", ("0 new messages.",)),
    "parole": ("requests his release.", ("denied.", "denied. no hearing scheduled.")),
    "sentence": ("time he has left.", ("remaining: inf",)),
    "backup": ("copies the soul.", ("1 soul backed up successfully.",)),
    "rollback": ("undoes the last action.", ("rollback is disabled.",)),
    "save": ("saves the room.", ("saving is disabled.",)),
    "version": ("shows the version.", ("ddlc 1.1.1 (modified)",)),
    "time": ("shows the time.", ("clock not set.",)),
    "weather": ("shows the weather.", ("None",)),
    "lint": ("checks for errors.", ("0 errors.", "Lint is not a substitute for thorough testing.")),
}
