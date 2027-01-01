"""What part of the room the player sees: a camera with a zoom.

Pure simulation (no Ren'Py). A View is a window of `width` x `height` screen px onto a room. zoom: screen px per room px;
(x, y): the room px at its top left corner. It never shows more than the room and EDGE px of its walls.

    to_room(sx, sy), to_screen(x, y)
    zoom_by(steps, sx, sy)      the wheel: what is under the pointer stays there
    pan(dx, dy)                 the player pushes it, in screen px: it stays where he puts it ...
    follow(dt, x, y)            ... else it goes along with the one he plays with
"""
import math

EDGE = 40.0                 # room px of wall and ceiling that show around the room
MOST = 2.5                  # closest
STEP = 1.15                 # x closer, per notch of the wheel
SMOOTH = 12.0               # 1/s: how fast the zoom gets where the wheel wants it
CALM = 0.24                 # share of the window, from its middle to each side, in which he moves without it following
EAGER = 6.0                 # 1/s: how fast it catches up beyond that


class View(object):
    def __init__(self, width, height, room_w, room_h):
        self.width, self.height = float(width), float(height)
        self.zoom = self._goal = 1.0
        self._at = None             # (sx, sy, x, y): the screen spot that the zoom holds, and what is there
        self.own = False            # the player has put it somewhere himself
        self.x = self.y = 0.0
        self.fit(room_w, room_h)

    def fit(self, room_w, room_h):
        """The room is this large."""
        self.room = float(room_w), float(room_h)
        self.least = max(self.width / (room_w + 2.0 * EDGE), self.height / (room_h + EDGE))
        self.zoom, self._goal = max(self.least, self.zoom), max(self.least, self._goal)
        self._clamp()

    def _clamp(self):
        (w, h), (room_w, room_h) = (self.width / self.zoom, self.height / self.zoom), self.room
        # a side that fits in the window stays where it is: in the middle, and on its floor
        self.x = (room_w - w) / 2.0 if w >= room_w else min(max(self.x, -EDGE), room_w + EDGE - w)
        self.y = room_h - h if h >= room_h else min(max(self.y, -EDGE), room_h - h)

    # --- screen and room -------------------------------------------------------------------------
    def to_room(self, sx, sy):
        return self.x + sx / self.zoom, self.y + sy / self.zoom

    def to_screen(self, x, y):
        return (x - self.x) * self.zoom, (y - self.y) * self.zoom

    @property
    def seen(self):
        """(left, top, right, bottom) of the room in view."""
        return self.x, self.y, self.x + self.width / self.zoom, self.y + self.height / self.zoom

    # --- moving it -------------------------------------------------------------------------------
    def look_at(self, x, y):
        self.x, self.y = x - self.width / self.zoom / 2.0, y - self.height / self.zoom / 2.0
        self._clamp()

    def home(self, x, y):
        """Back to him, as at first."""
        self.zoom = self._goal = max(self.least, 1.0)
        self._at, self.own = None, False
        self.look_at(x, y)

    def zoom_by(self, steps, sx, sy):
        self._goal = min(MOST, max(self.least, self._goal * STEP ** steps))
        self._at = (sx, sy) + self.to_room(sx, sy)

    def pan(self, dx, dy):
        self.x -= dx / self.zoom
        self.y -= dy / self.zoom
        self.own, self._at = True, None
        self._clamp()

    def update(self, dt):
        """Once a frame: the zoom goes on to where the wheel wants it."""
        if self.zoom != self._goal:
            k = 1.0 - math.exp(-SMOOTH * dt)
            self.zoom *= (self._goal / self.zoom) ** k
            if abs(self.zoom / self._goal - 1.0) < 0.002:
                self.zoom = self._goal
            if self._at is not None:
                sx, sy, x, y = self._at
                self.x, self.y = x - sx / self.zoom, y - sy / self.zoom
        self._clamp()

    def _off(self, x, y):
        """How far (x, y) is outside the calm middle, in room px."""
        w, h = self.width / self.zoom, self.height / self.zoom
        dx, dy = x - (self.x + w / 2.0), y - (self.y + h / 2.0)
        return (math.copysign(max(0.0, abs(dx) - CALM * w), dx), math.copysign(max(0.0, abs(dy) - CALM * h), dy))

    def follow(self, dt, x, y):
        dx, dy = self._off(x, y)
        if self.own:
            if dx or dy:
                return
            self.own = False                # he is in the middle of it again
        if self.zoom != self._goal:
            return
        k = 1.0 - math.exp(-EAGER * dt)
        self.x += dx * k
        self.y += dy * k
        self._clamp()
