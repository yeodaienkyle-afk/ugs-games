"""Everything he says in his speech bubbles. Only words: change, add or delete lines freely, then start the game again.

- One line is "words", with the quotes and the comma. Leave the names (like "hit.afraid") as they are.
- A group with nothing in it, "woke": (), is silence. An empty tool group leaves the word to "aim" and "raised".
- Up to about 60 letters a line; no line twice in a group.
- The part after the dot is his mood: .proud (at first), .afraid (once he is scared), .hollow (given up).

SPEECH: in the room. CONSOLE: while the hidden console is open and he reads along. STORY: added to SPEECH once the
story is in the game (papa.story), and not said before."""
from papa import story

# The owner cut and rewrote the lines himself on 2026-12-29: few, plain and loud. New ones follow his.
# What he says, by cause. "<cause>.proud" (arrogant, wary), ".afraid" (scared, pleading) and
# ".hollow" go by mood; a cause without them sounds the same in any mood until he is hollow,
# when "hollow" stands in for whatever has no hollow lines of its own.
# "<pool>@<stage>" (papa.memory.STAGE_NAMES) takes the place of a pool in that stage of his madness,
# and "@<stage>" is for whatever else he would say in it.
SCREAMS = (                     # on fire there are no words, and nobody gets used to it
    "AAAAAAAH!",
    "AAAGH! AAAAGH!",
    "GAAAAAAH!",
    "Aah! Aah! AAAAAH!",
    "NNNGH- AAAAAAAH!",
    "UAAAAAAGH!",
    "AAAAH! HAAAAH! AAAAAAAAH!",
    "Hah- hah- AAAAAAAAAH!",
    "AAA- AAAA- AAAAAAAH!",
    "RAAAAAAAGH!",
    "NNNNNGH! NGAAAAAAH!",
    "AAAAAAAAAAAAAH!",
    "Ghh- GHAAAAAAAH!",
    "AAAAAAGH! AAAAAAAAGH! AAAAAAAAAAGH!",
    "Aaah- aaaah- AAAAAAAAH!",
    "WAAAAAAAH!",
    "HAAAAAAAGH- hhh- AAAAAH!",
    "AAH! AAH! AAH! AAAAAAAAAH!",
)

SPEECH = {
    "greet": (                  # the first time ever
        "Hey. You. Is anyone in charge here?",
        "This isn't funny. Where am i?",
    ),
    "restored": (               # made whole, without having died
        "What just happened?",
    ),
    "returned": (               # back from the dead, or from the time the game was closed
        "How long was that? Please dont do that again!",
    ),
    "returned.hollow": (),
    "aim.proud": (
        "You don't even know how to hold it.",
        "Give me that before you hurt somebody.",
        "Look at my face when you do that.",
    ),
    "aim.afraid": (
        "I'm not moving. See? Not moving.",
        "I didn't do anything!",
        "Wait please! We can talk about this!",
    ),
    "raised.proud": (
        "You think that makes you big?",
        "You won't. I can see it on you.",
        "Go on, then. Go on.",
    ),
    "raised.afraid": (
        "I said sorry. I said it already!",
        "Just tell me first! At least tell me why!?",
    ),
    "hit.proud": (
        "Agh!",
        "Ngh- you little-",
        "Do that again and- agh.",
        "Who the hell raised you?!",
        "Is that- ngh- is that all?",
        "I'll remember that. You hear me?",
    ),
    "hit.afraid": (
        "Ah- okay, you've made your point, you-",
        "Not so hard. Not so h- aagh!",
        "Wait, wait- agh!",
        "Not that side, I just- aah!",
        "What did I say? Was it what I said?",
        "Why are you doing this to me!"
    ),
    "miss": (
        "Did that- am I hit? Am I?",
        "I felt the wind on that",
        "Whoa-! Watch where you- what the hell?!",
    ),
    "held.proud": (
        "Put me down!",
        "Watch the shirt kiddo.",
        "Let go you little prick!",
        "Hands off me!",
    ),
    "held.afraid": (
        "You'll drop me! Please hold tight!",
        "Not so high. Not so high.",
        "Let go- no, don't let go!",
    ),
    "held.hollow": (
        "Is this high enough?",
        "Just get it done with...",
        "...Going up.",
    ),
    "bomb": (
        "Kick it! Kick it over there!",
        "That's not real. Is that real?",
        "Thats not a toy you know!"
    ),
    "wound.proud": (),
    "wound.afraid": (
        "I can't look. How bad- no, don't say.",
        "Why's it so warm?",
        "Is there supposed to be that much?",
    ),
    "wound.hollow": (
        "Are you done yet?",
        "Again?",
        "...Made a mess again.",
    ),
    "burning": SCREAMS,
    "burning.hollow": SCREAMS,
    "air": (                    # he has some again, or not enough
        "Hah- hah- don't- hah- don't do that-",
        "It won't go in- hh- it won't go down-",
    ),
    "air.hollow": (
        "Almost...",
    ),
    "stuck.proud": (),
    "stuck.afraid": (
        "Dont touch it! ill get it myself!",
        "Is it out the back? Look at the back.",
        "Oh gosh- OH GOSH!",
    ),
    "stuck.hollow": (
        "Aim for the head next time...",
        "Missed the vital parts...",
    ),
    "pull": (                   # he pulls it out
        "On three. One- nngh-",
        "Come on, you- get- out-",
        "Don't look, don't look- aagh!",
    ),
    "pull.hollow": (
        "Stings- but whatever...",
    ),
    "fade": (                   # hardly any life left in him
        "...mm... it was sunny...",
        "...mmh... dad's old car...",
        "...that song... how'd it go...",
        "...we had a dog once...",
        "...mama...?",
        "...smells like... rain...",
        "...the lake... that summer...",
        "...hah... that stupid hat...",
        "...mm... wanna go home...",
        "...I was good at... something...",
        "...nngh... so quiet...",
        "...mhm... mm...",
    ),
    "fade.hollow": (),
    "beg": (
        "Ill do anything! please just stop!",
        "Im on my knees, please just please!",
        "I can't do another one. I know I can't.",
    ),
    "bargain": (
        "I've got money. Not a lot. I've got some.",
        "You take the car. Keys are in my coat.",
        "Say it was an accident. I'll say it too.",
        "Everybody wants something. What is it?",
        "I wont tell anybody, please ill do anything!",
    ),
    "dazed": (
        "...what happened?...",
        "Mm... I'm up... I'm up...",
        "Where's... my glasses...",
        "...I had something in my hand, or did i?...",
        "...Where am i?...",
    ),
    "woke": (),
    "alone.proud": (
        "Hey! lil buddy! I know you can hear me!",
        "There's always a door. Always.",
        "Fine. I can stand here all day.",
        "I have work in the morning.",
        "People are going to ask where I am.",
    ),
    "alone.afraid": (
        "...You're still there. I can tell.",
        "What did I do? Just give me a hint.",
        "If I stay in the corner, is that okay?",
        "I just need to sit down a minute.",
        "Is that it for today?",
        "Okay. Breathe. In first, then out.",
    ),
    "alone.hollow": (
        "...",
        "Do you want me over there?",
        "Did I do it wrong last time?",
    ),
    "hollow": (
        "Like this?",
        "I didn't shout this time.",
        "Sorry. I moved.",
        "I'll keep still for you.",
        "...hh.",
        "Was that better?",
        "Don't stop because of me.",
    ),
    "tool.punch": (
        "With your hands? Haha!",
        "You'll break your thumb like that.",
        "Watch the hand there buddy! Haha!",
    ),
    "tool.bat": (),
    "tool.frying_pan": (),
    "tool.hammer": (
        "What are you fixing?",
        "Lets not play with that...",
    ),
    "tool.sledgehammer": (
        "Heh... i dont see anything needing a sledgehammer here...",
        "Could we not use that? Please?"
    ),
    "tool.knife": (
        "That belongs in a kitchen.",
        "That looks sharp, could you not do that?",
        "Oh god...",
        "Please... PLEASE NO!",
    ),
    "tool.katana": (
        "What. The. Fuck!",
        "Just make it quick, anything but that!",
        "Jesus Christ!",
    ),
    "tool.axe": (
        "Oh God have mercy on my soul!",
        "That is overkill, anything but this!",
        "Jesus...",
        "At least make it quick!"
    ),
    "tool.chainsaw": (
        "You are SICK!",
        "WHAT THE FUCK!",
        "Please, anything but this, PLEASE!",
    ),
    "tool.pistol": (),
    "tool.shotgun": (),
    "tool.smg": (),
    "tool.sniper": (),
    "tool.flamethrower": (
        "Are you OUT OF YOUR MIND!?",
        "OH GOSH!",
        "JESUS!",
        "Please! PLEASE STOP!"
    ),
    "tool.taser": (),
    "tool.grab": (),
    "tool.rope": (),
    "tool.pin": (),
}


# By feel; "<feel>.<mood>" takes its place in that mood. He never says her name.
CONSOLE = {
    "kill": ("Uhm...", "What does that do?", "Is that real?"),
    "kill.hollow": (),
    "remove": ("Will that set me free?", "Finally..."),
    "trap": (),
    "delete": ("Yes finally!", "Please tell me that works!"),
    "respawn": (),
    "clone": (),
    "heal": (),
    "forgive": ("Forgive? for what?", "Huh? who?"),
    "parole": (),
    "relief": (),
}

STORY = {
    "alone.hollow": (
        "...I can hear her",
    ),
}


def lines_of(table):
    """{pool: its lines}: ("One line.") without a comma is a line too. An empty pool is silence; one that is not there
    leaves the word to a more general one."""
    return {pool: (lines,) if isinstance(lines, str) else tuple(lines) for pool, lines in table.items()}


def bubbles():
    """{pool: his lines}, in this version of the game."""
    more = lines_of(STORY) if story.TOLD else {}
    return {pool: lines + more.get(pool, ()) for pool, lines in lines_of(SPEECH).items()}
