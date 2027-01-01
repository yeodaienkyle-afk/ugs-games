"""Soul Extraction, what is said when his soul has been dragged out of the room, and when it is back
(papa.arena.Arena.take_souls and give_souls_back do the dragging, playground/pg_scene.rpy shows this in the text box).

To change the words: a talk is a list of lines, each (HIM, "what he says") or (YOU, "what you say"). Add, remove or
rewrite them freely, up to 150 plain letters a line, then start the game again. The demo leaves all of it out (papa.story).

What the talk is about: the body stays with the player and he goes on feeling it; the soul has to watch Natsuki live
well in the overwritten world, in what was his house, with the man who is her dad there. Nobody says so: he says what
he sees, in pieces, and the player answers in a few plain words, never a clever one."""

HIM, YOU = "him", "you"

# the first time his soul is taken
FIRST = (
    (HIM, "What- what was that? Why is it so cold?"),
    (HIM, "That's me. That's... that's my back."),
    (HIM, "Hey. Hey! Where are you taking me?!"),
    (YOU, "Out."),
    (HIM, "Put me back. Put me back in there!"),
    (YOU, "The body stays."),
    (HIM, "Stop. Stop pulling, I can still feel it. I can feel the floor."),
    (YOU, "I know."),
    (HIM, "...Wait. Is this my house?"),
    (YOU, "Look."),
    (HIM, "That's my kitchen. Who is that? Who is that man?"),
    (YOU, "Keep looking."),
    (HIM, "Natsuki? Natsuki!"),
    (YOU, "She can't hear you."),
    (HIM, "What's she laughing at? What did he say to her?"),
    (HIM, "No. No, please. Take me back. Do whatever you want to me, just take me back!"),
    (YOU, "I will."),
    (HIM, "Wait. Wait, please, don't leave me h-"),
)

# every time after that, one of these in turn
AGAIN = (
    ((HIM, "No- no, not there. Please, not there again."),
     (YOU, "Hold still."),
     (HIM, "I don't want to see it! I don't want to s-")),
    ((HIM, "How long this time? Just tell me how long."),
     (YOU, "I don't know yet."),
     (HIM, "...Please.")),
    ((HIM, "He sits in my chair."),
     (YOU, "It's his chair."),
     (HIM, "...That's my chair.")),
    ((HIM, "I could feel it. The whole time I was there, I could feel what you were doing."),
     (YOU, "I know."),
     (HIM, "Then leave me in there! Just leave me in the b-")),
    ((HIM, "I called her. She looked right at me."),
     (YOU, "There was nobody there."),
     (HIM, "I was there! I was right th-")),
)

# back in his body
BACK = (
    ((HIM, "They were about to eat."),
     (YOU, "And?"),
     (HIM, "...Nothing. Forget it.")),
    ((HIM, "Hh... hah... my hands. I've got my hands."),
     (YOU, "You're back."),
     (HIM, "Don't do that again. Please don't do that again.")),
    ((HIM, "Okay. Okay, I'm... what did you do to me while I was gone?"),
     (YOU, "You'd know.")),
)

# back, and his body died while he was away
BACK_DEAD = (
    ((HIM, "Let me in. Why can't I get in?"),
     (YOU, "It's dead."),
     (HIM, "Then where do I go? Where am I supposed to go?!")),
    ((HIM, "That's... no. Is that me?"),
     (YOU, "It was."),
     (HIM, "...I felt it stop.")),
)


def taken(time):
    """The talk of the time-th extraction (0: the first)."""
    return FIRST if time == 0 else AGAIN[(time - 1) % len(AGAIN)]


def returned(time, dead):
    """The talk once he is back from the time-th extraction. dead: he has no living body to go into."""
    talks = BACK_DEAD if dead else BACK
    return talks[time % len(talks)]


class Scene(object):
    """A talk while it is held. `line`: (HIM or YOU, text), or None once it is over."""

    def __init__(self, lines):
        self.lines = lines
        self._at = 0

    @property
    def line(self):
        return self.lines[self._at] if self._at < len(self.lines) else None

    def advance(self):
        self._at += 1
