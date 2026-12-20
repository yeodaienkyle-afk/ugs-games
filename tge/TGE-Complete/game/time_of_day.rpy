# Time of Day Codes
#Dawn
init python:
     def dawn(d):
          return im.MatrixColor(d,  im.matrix.tint(0.5, 0.4, 0.6))
init python:
     def dawn2(d):
          return im.MatrixColor(d,  im.matrix.tint(0.4, 0.3, 0.5))
#Morning
init python:
     def morning(m):
          return im.MatrixColor(m,  im.matrix.tint(0.8, 0.7, 0.6))
init python:
     def morning2(m):
          return im.MatrixColor(m,  im.matrix.tint(0.8, 0.6, 0.5))
# Sunset
init python:
     def sunset(s):
          return im.MatrixColor(s,  im.matrix.tint(1.0, 0.8, 0.8))
init python:
     def sunset2(s):
          return im.MatrixColor(s,  im.matrix.tint(1.0, 0.8, 0.6))
# Evening
init python:
     def evening(e):
          return im.MatrixColor(e,  im.matrix.tint(0.6, 0.6, 0.7))
init python:
     def evening2(e):
          return im.MatrixColor(e,  im.matrix.tint(0.4, 0.4, 0.5))
# Night
init python:
     def night(n):
          return im.MatrixColor(n,  im.matrix.tint(0.4, 0.4, 0.6))
init python:
     def night2(n):
          return im.MatrixColor(n,  im.matrix.tint(0.2, 0.2, 0.4))

# Backgrounds
image bg residential_dawn = dawn(Image("bg/residential.png"))
image bg residential_morning = morning(Image("bg/residential.png"))
image bg residential_sunset = sunset(Image("bg/residential.png"))
image bg residential_evening = evening(Image("bg/residential.png"))
image bg residential_night = night(Image("bg/residential.png"))

image bg class_dawn = dawn2(Image("bg/class.png"))
image bg class_morning = morning2(Image("bg/class.png"))
image bg class_sunset = sunset2(Image("bg/class.png"))
image bg class_evening = evening2(Image("bg/class.png"))
image bg class_night = night2(Image("bg/class.png"))

image bg corridor_dawn = dawn2(Image("bg/corridor.png"))
image bg corridor_morning = morning2(Image("bg/corridor.png"))
image bg corridor_sunset = sunset2(Image("bg/corridor.png"))
image bg corridor_evening = evening2(Image("bg/corridor.png"))
image bg corridor_night = night2(Image("bg/corridor.png"))

image bg club_dawn = dawn2(Image("bg/club.png"))
image bg club_morning = morning2(Image("bg/club.png"))
image bg club_sunset = sunset2(Image("bg/club.png"))
image bg club_evening = evening2(Image("bg/club.png"))
image bg club_night = night2(Image("bg/club.png"))

image bg club_dawn2:
    choice:
        dawn2(Image("bg club_day"))
    choice:
        dawn2(Image("bg club_day"))
    choice:
        dawn2(Image("bg club_day"))
    choice:
        dawn2(Image("bg club_day"))
    choice:
        dawn2(Image("bg club_day"))
    choice:
        dawn2(Image("bg/club-skill.png"))
image bg club_morning2:
    choice:
        morning2(Image("bg club_day"))
    choice:
        morning2(Image("bg club_day"))
    choice:
        morning2(Image("bg club_day"))
    choice:
        morning2(Image("bg club_day"))
    choice:
        morning2(Image("bg club_day"))
    choice:
        morning2(Image("bg/club-skill.png"))
image bg club_sunset2:
    choice:
        sunset2(Image("bg club_day"))
    choice:
        sunset2(Image("bg club_day"))
    choice:
        sunset2(Image("bg club_day"))
    choice:
        sunset2(Image("bg club_day"))
    choice:
        sunset2(Image("bg club_day"))
    choice:
        sunset2(Image("bg/club-skill.png"))
image bg club_evening2:
    choice:
        evening2(Image("bg club_day"))
    choice:
        evening2(Image("bg club_day"))
    choice:
        evening2(Image("bg club_day"))
    choice:
        evening2(Image("bg club_day"))
    choice:
        evening2(Image("bg club_day"))
    choice:
        evening2(Image("bg/club-skill.png"))
image bg club_night2:
    choice:
        night2(Image("bg club_day"))
    choice:
        night2(Image("bg club_day"))
    choice:
        night2(Image("bg club_day"))
    choice:
        night2(Image("bg club_day"))
    choice:
        night2(Image("bg club_day"))
    choice:
        night2(Image("bg/club-skill.png"))

image bg closet_dawn = dawn(Image("bg/closet.png"))
image bg closet_morning = morning(Image("bg/closet.png"))
image bg closet_sunset = sunset(Image("bg/closet.png"))
image bg closet_evening = evening(Image("bg/closet.png"))
image bg closet_night = night(Image("bg/closet.png"))

image bg bedroom_dawn = dawn(Image("bg/bedroom.png"))
image bg bedroom_morning = morning(Image("bg/bedroom.png"))
image bg bedroom_sunset = sunset(Image("bg/bedroom.png"))
image bg bedroom_evening = evening(Image("bg/bedroom.png"))
image bg bedroom_night = night(Image("bg/bedroom.png"))

image bg sayori_bedroom_dawn = dawn2(Image("bg/sayori_bedroom.png"))
image bg sayori_bedroom_morning = morning2(Image("bg/sayori_bedroom.png"))
image bg sayori_bedroom_sunset = sunset2(Image("bg/sayori_bedroom.png"))
image bg sayori_bedroom_evening = evening2(Image("bg/sayori_bedroom.png"))
image bg sayori_bedroom_night = night2(Image("bg/sayori_bedroom.png"))

image bg house_dawn = dawn2(Image("bg/house.png"))
image bg house_morning = morning2(Image("bg/house.png"))
image bg house_sunset = sunset2(Image("bg/house.png"))
image bg house_evening = evening2(Image("bg/house.png"))
image bg house_night = night2(Image("bg/house.png"))

image bg kitchen_dawn = dawn(Image("bg/kitchen.png"))
image bg kitchen_morning = morning(Image("bg/kitchen.png"))
image bg kitchen_sunset = sunset(Image("bg/kitchen.png"))
image bg kitchen_evening = evening(Image("bg/kitchen.png"))
image bg kitchen_night = night(Image("bg/kitchen.png"))

image bg notebook = "bg/notebook.png"
image bg notebook-glitch = "bg/notebook-glitch.png"

image bg glitch = LiveTile("bg/glitch.jpg")

image glitch_color:
    ytile 3
    zoom 2.5
    parallel:
        "bg/glitch-red.png"
        0.1
        "bg/glitch-green.png"
        0.1
        "bg/glitch-blue.png"
        0.1
        repeat
    parallel:
        yoffset 720
        linear 0.5 yoffset 0
        repeat
    parallel:
        choice:
            xoffset 0
        choice:
            xoffset 10
        choice:
            xoffset 20
        choice:
            xoffset 35
        choice:
            xoffset -10
        choice:
            xoffset -20
        choice:
            xoffset -30
        0.01
        repeat
    parallel:
        alpha 0.6
        linear 0.15 alpha 0.1
        0.2
        alpha 0.6
        linear 0.15 alpha 0.1
        0.2
        alpha 0.7
        linear 0.45 alpha 0
        #1.0
        #linear 1.0 alpha 0.0

image glitch_color2:
    ytile 3
    zoom 2.5
    parallel:
        "bg/glitch-red.png"
        0.1
        "bg/glitch-green.png"
        0.1
        "bg/glitch-blue.png"
        0.1
        repeat
    parallel:
        yoffset 720
        linear 0.5 yoffset 0
        repeat
    parallel:
        choice:
            xoffset 0
        choice:
            xoffset 10
        choice:
            xoffset 20
        choice:
            xoffset 35
        choice:
            xoffset -10
        choice:
            xoffset -20
        choice:
            xoffset -30
        0.01
        repeat
    parallel:
        alpha 0.7
        linear 0.45 alpha 0
        #1.0
        #linear 1.0 alpha 0.0

#Force the appearance of Club_Day2 with no randomizer
image bg club_day2_dawn = dawn2(Image("bg/club-skill.png"))
image bg club_day2_morning = morning2(Image("bg/club-skill.png"))
image bg club_day2_day = "bg/club-skill.png"
image bg club_day2_sunset = sunset2(Image("bg/club-skill.png"))
image bg club_day2_evening = evening2(Image("bg/club-skill.png"))
image bg club_day2_night = night2(Image("bg/club-skill.png"))
