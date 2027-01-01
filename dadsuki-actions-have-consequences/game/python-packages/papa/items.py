"""Everything the player can take in hand, as data: size, weight, shape, edge, trigger.

An item is a rigid object (papa.props.Prop). Nothing here knows about the hand or him: papa.hand
grips and triggers items, papa.collide and arena.blow turn their contacts into blows, so a
thrown chair and a swung axe go through the same rules.

Sizes are px in the room: he is about 330 px, 1.75 m, so 1 m is about 190 px.
"""
import collections

from papa.damage import KG

Item = collections.namedtuple(
    "Item", "label category w h mass friction bounce hp break_speed shards parts weights hard edge "
            "muzzle use sound point face density kg",
    defaults=(0.6, 0.15, None, 0.0, None, None, None, 1.0, None, None, None, None, False, None, 3.0, None))
Item.__doc__ = """w, h: px of the sprite. mass: how much its blow counts for as a wound, which is tuned.
kg: what it weighs, if that is less: how it moves, and how hard it pushes him. A blade moves with its `mass`, which is the
arm behind it, and only what it throws him by is its kg (weight(), light()).
hp: None is unbreakable; break_speed: px/s of a knock it takes unharmed; shards: the debris it
leaves ("wood", "glass" or None).
parts: the convex polygons that collide, corners clockwise as fractions of the sprite (None: all
of it). weights: how dense each part is against the others (None: all the same).
hard: 1 steel or stone, less for what gives. edge: (index of the first part of the blade, 0..1
how keen); the blade is that part and all after it, its cutting side is the sprite's lower one.
point: the end to the sprite's right is sharp too, so it also stabs (papa.blades).
muzzle: where it shoots from, a fraction of the sprite; it points to the sprite's right.
face: (px of him it meets, px it gives way round him), if its outline does not say (Prop.face): the picture
shows a pan by its round face, he is hit with the flat of it, and thin metal bends.
density: against water: below 1 it floats.
use: what its trigger does, a Gun, Saw, Flame, Taser or Blast. sound: papa.sounds id of its use, or None."""

def weight(spec):
    """The mass of an item in the World's units."""
    return spec.mass if spec.kg is None or spec.edge is not None else spec.kg * KG


def light(spec):
    """How many times lighter than it moves an item is to him as it strikes him."""
    return 1.0 if spec.kg is None else weight(spec) / (spec.kg * KG)


Gun = collections.namedtuple("Gun", "speed damage pellets spread every reach kick flash shake shell push",
                             defaults=(1, 0.0, None, 130.0, 300.0, 46.0, 5.0, "shell", 0.0))
Gun.__doc__ = """speed: px/s of a bullet as blood follows it; damage per bullet; pellets in a shot, up
to `spread` deg either side; every: s between shots while the trigger is held (None: one a pull);
reach: px of flesh a bullet goes through (his chest is about 45; see papa.ballistics); kick: px/s the gun
jumps back; flash px; shake px; shell: the debris it throws out; push: a bullet's momentum, mass x px/s (he weighs
damage.BODY_MASS): what stays in him moves him, and that is little."""
Saw = collections.namedtuple("Saw", "every damage shake")
Flame = collections.namedtuple("Flame", "every damage fuel reach width prop_damage")
Flame.__doc__ = """every: s between two licks of it; damage of one, and s of burning fuel it leaves (papa.fire); reach, width: px;
prop_damage: to an item."""
Taser = collections.namedtuple("Taser", "damage stun reach every")
BLAST_AT = 100.0            # px from a blast at which it does its `damage` ...
BLAST_FALL = 1.6            # ... falling with the distance to this power, as a pressure wave does ...
BLAST_NEAREST = 35.0        # ... from here on ...
BLAST_LEAST = 4.0           # ... until it does less than this: nothing


class Blast(collections.namedtuple("Blast", "fuse radius strength damage splinters", defaults=(0,))):
    """fuse s; radius px and strength px/s: of its push, at the centre, falling off linearly to 0 at
    radius; damage of its "blast" hit half a metre off (see at); splinters: how many SPLINTERs of its
    shell fly out all round."""
    __slots__ = ()

    def at(self, distance):
        """The damage it does this many px away."""
        amount = self.damage * (BLAST_AT / max(BLAST_NEAREST, distance)) ** BLAST_FALL
        return amount if amount >= BLAST_LEAST else 0.0


SPLINTER = Gun(speed=500.0, damage=24.0, reach=70.0, push=9.0)     # each stands for a good many of a real one's


def box(x0, y0, x1, y1):
    return ((x0, y0), (x1, y0), (x1, y1), (x0, y1))


def oval(x0, y0, x1, y1):
    cx, cy, rx, ry = (x0 + x1) / 2.0, (y0 + y1) / 2.0, (x1 - x0) / 2.0, (y1 - y0) / 2.0
    k = 0.414
    return tuple((cx + a * rx, cy + b * ry) for a, b in (
        (-k, -1), (k, -1), (1, -k), (1, k), (k, 1), (-k, 1), (-1, k), (-1, -k)))


BOULDER_R = 53.0            # the one round item
WORN = "worn"               # category of what he has on him
WORN_ART = {"glasses": "mod_assets/dad/side/glasses_loose.png"}

ITEMS = collections.OrderedDict((
    # --- melee
    ("bat", Item("Bat", "melee", 160, 21, 3.0, 0.5, 0.3, weights=(1.0, 1.6),
                 parts=(((0, .25), (.5, .15), (.5, .85), (0, .75)),
                        ((.5, .1), (.85, 0), (1, .2), (1, .8), (.85, 1), (.5, .9))), density=.7, kg=1.0)),
    ("frying_pan", Item("Frying pan", "melee", 88, 58, 3.5, face=(46.0, 12.0),
                        parts=(box(0, .42, .36, .58), oval(.38, 0, 1, 1)), kg=1.5)),
    ("hammer", Item("Hammer", "melee", 72, 31, 2.5, weights=(1.0, 6.0, 6.0),
                    parts=(((0, .35), (.82, .42), (.82, .60), (0, .66)),
                           ((.82, 0), (.93, .1), (1, .45), (1, .62), (.82, .62)),
                           box(.88, .62, 1, 1)), kg=0.8)),
    ("sledgehammer", Item("Sledgehammer", "melee", 170, 56, 9.0, weights=(1.0, 6.0),
                          parts=(box(0, .38, .85, .62), box(.85, 0, .985, 1)), kg=5.0)),
    # --- blades
    ("knife", Item("Knife", "blades", 66, 11, 0.8, edge=(1, 0.9), point=True,
                   parts=(box(0, .05, .40, .6), ((.40, .08), (1, .45), (.85, .78), (.42, .97))), kg=0.2)),
    ("katana", Item("Katana", "blades", 190, 23, 2.5, edge=(1, 1.0), point=True,
                    parts=(((0, .1), (.28, .35), (.28, .75), (0, .55)),
                           ((.30, .45), (.62, .5), (.62, .85), (.30, .75)),
                           ((.62, .5), (1, 0), (.93, .5), (.62, .85))), kg=1.1)),
    ("axe", Item("Axe", "blades", 165, 66, 5.0, edge=(2, 0.7), weights=(1.0, 4.0, 4.0),
                 parts=(((0, .42), (.85, .37), (.85, .58), (0, .62)),
                        ((.905, 0), (.985, .3), (.985, .6), (.85, .6), (.85, .35)),
                        ((.86, .6), (.975, .6), (1, .95), (.9, 1), (.8, .92))), kg=2.2)),
    ("chainsaw", Item("Chainsaw", "blades", 150, 59, 9.0, edge=(1, 0.3), muzzle=(1, .72),
                      weights=(3.0, 1.0), use=Saw(0.1, 10.0, 140.0),
                      parts=(((0, .6), (.30, .15), (.55, .15), (.55, 1), (0, 1)), box(.55, .57, 1, .88)), kg=6.0)),
    # --- guns
    ("pistol", Item("Pistol", "guns", 46, 31, 2.5, sound="gunshot", muzzle=(1, .17),
                    use=Gun(650.0, 30.0, push=154.0),
                    parts=(box(.05, .02, 1, .32), ((.10, .32), (.42, .32), (.28, 1), (0, .92))), kg=1.1)),
    ("shotgun", Item("Shotgun", "guns", 180, 39, 6.0, sound="shotgun", muzzle=(1, .1),
                     use=Gun(260.0, 8.0, 9, 1.5, reach=85.0, kick=600.0, flash=80.0, shake=12.0, shell="shell_red",
                             push=73.0),
                     parts=(((0, .35), (.30, .12), (.30, .62), (0, 1)), box(.30, .03, .86, .42), box(.86, .05, 1, .2)), kg=3.4)),
    ("smg", Item("SMG", "guns", 90, 53, 5.0, sound="gunshot", muzzle=(1, .25),
                 use=Gun(320.0, 12.0, 1, 3.0, 0.09, reach=110.0, kick=110.0, flash=40.0, shake=3.0, push=130.0),
                 parts=(box(.04, .1, .6, .5), box(.6, .12, .9, .4), box(.9, .2, 1, .32), box(.33, .5, .48, 1),
                        ((.04, .5), (.09, .5), (.04, .73), (0, .73))), kg=3.2)),
    ("sniper", Item("Sniper", "guns", 215, 51, 8.0, sound="gunshot", muzzle=(1, .37),
                    use=Gun(1100.0, 70.0, reach=800.0, kick=520.0, flash=72.0, shake=11.0, push=440.0),
                    parts=(((0, .45), (.36, .3), (.36, .7), (0, 1)), box(.36, .28, .7, .62),
                           box(.7, .3, 1, .44), box(.24, .06, .57, .28)), kg=6.5)),
    # --- blasts: their trigger lights them, and enough of a knock or a shot sets them off
    ("grenade", Item("Grenade", "blasts", 28, 18, 1.2, 0.6, 0.35, 12.0, 9000.0, sound="grenade_pin",
                     use=Blast(1.6, 280.0, 1070.0, 90.0, 48), muzzle=(.08, .4), parts=(oval(0, 0, 1, 1),), kg=0.4)),
    ("dynamite", Item("Dynamite", "blasts", 54, 17, 2.0, 0.7, 0.1, 12.0, 9000.0, sound="fuse",
                      use=Blast(3.0, 380.0, 1070.0, 200.0), muzzle=(.98, .3), parts=(box(0, .03, .78, .97),), kg=1.2)),
    # --- elements
    ("flamethrower", Item("Flamethrower", "elements", 170, 47, 10.0, muzzle=(.97, .18),
                          use=Flame(0.12, 3.0, 5.0, 250.0, 34.0, 4.0),
                          parts=(((.04, .1), (.25, .1), (.2, .95), (0, .9)), box(.2, .1, .97, .4),
                                 box(.25, .45, .58, .97)), kg=10.0)),
    ("taser", Item("Taser", "elements", 44, 26, 1.2, hard=0.8, muzzle=(1, .28),
                   use=Taser(6.0, 1.5, 230.0, 0.8),
                   parts=(box(.07, .03, 1, .5), ((.07, .5), (.32, .5), (.24, 1), (0, .9))), kg=0.25)),
    # --- props
    ("crate", Item("Crate", "props", 80, 80, 8.0, 0.6, 0.15, 60.0, 1500.0, "wood", density=.45)),
    ("brick", Item("Brick", "props", 46, 18, 3.0, 0.7, 0.1, kg=2.5)),
    ("chair", Item("Chair", "props", 72, 130, 5.0, 0.6, 0.2, 35.0, 1200.0, "wood",
                   (((0, .008), (.153, 0), (.264, .508), (.097, .508)),             # backrest
                    ((.2, .458), (.9, .455), (.99, .53), (.94, .55), (.2, .55)),    # seat
                    ((.12, .5), (.225, .5), (.165, .91), (.1, 1), (.028, 1)),       # legs
                    ((.83, .54), (.945, .54), (1, 1), (.92, 1), (.87, .91))), density=.6, kg=5.0)),
    ("anvil", Item("Anvil", "props", 96, 54, 30.0, 0.7, 0.05,
                   parts=(((.01, .02), (.7, .02), (.71, .42), (.6, .5), (.31, .5), (.01, .21)),
                          ((.7, .1), (1, .08), (.95, .22), (.83, .4), (.7, .44)),   # horn
                          box(.32, .48, .6, .7),
                          ((.32, .66), (.6, .66), (.73, .84), (.73, 1), (.167, 1), (.167, .84))))),
    ("barrel", Item("Barrel", "props", 78, 128, 12.0, 0.6, 0.2, 40.0, 1700.0,
                    use=Blast(0.0, 300.0, 1000.0, 400.0),
                    parts=(((.2, 0), (.8, 0), (1, .07), (1, .93), (.8, 1), (.2, 1), (0, .93), (0, .07)),), density=.7)),
    ("tv", Item("TV", "props", 86, 122, 7.0, 0.6, 0.15, 30.0, 1100.0, "glass",
                (((.46, .265), (.8, .265), (.97, .3), (.995, .5), (.965, .92), (.88, 1), (.18, 1), (.125, .92), (.125, .38)),
                 ((0, .46), (.125, .4), (.125, .77), (0, .71))), density=.6)),                  # its back; not the antennas
    ("piano", Item("Piano", "props", 120, 218, 45.0, 0.7, 0.05,
                   parts=(box(.008, 0, .6, 1),                                      # cabinet
                          ((.6, .39), (.93, .4), (.985, .44), (.99, .54), (.6, .54)),    # keyboard
                          box(.78, .54, .89, .92), box(.6, .9, .91, 1)), density=1.15)),
    ("boulder", Item("Boulder", "props", 111, 104, 30.0, 0.8, 0.15)),
    ("bottle", Item("Bottle", "props", 18, 60, 2.5, 0.5, 0.25, 10.0, 900.0, "glass", hard=0.9,
                    parts=(box(.34, 0, .66, .36), ((.02, .43), (.32, .33), (.68, .33), (.98, .43), (.98, 1), (.02, 1))), density=.7, kg=0.7)),
    # --- his own: not in the tray, they come off him
    ("glasses", Item("Glasses", WORN, 26, 10, 0.3, 0.5, 0.3, kg=0.03)),
))
CATEGORIES = ("melee", "blades", "guns", "blasts", "elements", "props")


def art(kind):
    """Path of an item's picture (under mod/game), which faces right."""
    return WORN_ART.get(kind) or "mod_assets/objects/%s_%s.png" % ("prop" if ITEMS[kind].category == "props" else "tool", kind)
