"""The mod's colours: jam, like the logo (frosting pink and cream, dark red for lines and words).

The one place they are set. The menus (gui.rpy, screens.rpy, definitions/splash.rpy) and the
playground (playground/pg_*.rpy) read them, and tools/make_gui_art.py draws the art with them:
run it again after a change here.

Keep the backgrounds light and the words dark. Once he is broken the playground GUI shows as a
dark red negative of itself (PgCorruption in pg_gui.rpy), so a dark background would turn bright.
"""

CREAM = "#fff4ec"       # behind everything
PANEL = "#ffc9cf"       # side panel, buttons, boxes
EDGE = "#d4213d"        # border of a box or button; outline of the current page's name
SIDE_EDGE = "#a6312d"   # dark jam: the curved edge of the menus' side panel
DOT_PINK = "#ffbfc8"    # the two colours of the polka dots
DOT_LATTE = "#f2d3b0"
HOVER = "#d4213d"       # jam red: under the mouse
LINE = "#7a1f22"        # outline of white words, thin lines, the selected tab
WORDS = "#5c1a1c"       # words on a light background
INK = "#380c0e"         # the words to read first
PAIN = "#d4213d"        # the status card's gauges
AWAKE = "#e9a13c"
