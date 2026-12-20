

define p = Character("[name]")
define mc = Character("[player]", what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")

image openingtext1:
    ypos 300
    xpos 640
    Text("I get up and go to school", style="openingfont")

image openingtext2:
    ypos 360
    xpos 640
    Text("just like every other day", style="openingfont")

image openingtext3:
    ypos 420
    xpos 640
    Text("of my miserable life.", style="openingfont")

style openingfont:
    font "gui/font/Aller_Rg.ttf"
    color "#fff"
    size 30
    text_align 0.5
    outlines []

label ch00:

    $ delete_character("sayori")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/chr-file-bckp/sayori.chr")
        except: open(config.basedir + "/characters/sayori.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/chr-file-bckp/sayori.chr").read())

    $ delete_character("monika")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/chr-file-bckp/monika.chr")
        except: open(config.basedir + "/characters/monika.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/chr-file-bckp/monika.chr").read())

    $ delete_character("yuri")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/chr-file-bckp/yuri.chr")
        except: open(config.basedir + "/characters/yuri.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/chr-file-bckp/yuri.chr").read())

    $ delete_character("natsuki")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/chr-file-bckp/natsuki.chr")
        except: open(config.basedir + "/characters/natsuki.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/chr-file-bckp/natsuki.chr").read())

    $ persistent.tippingpoint = 0
    $ persistent.hatred = False

    stop music fadeout 2.0
    scene white
    with dissolve_scene_full
    show headphones1 zorder 50
    show headphones2 zorder 50
    with Dissolve(2.0)
    pause 4
    hide headphones1
    hide headphones2
    with Dissolve(1.0)
    pause 1
    show choosename1 zorder 50
    show choosename2 zorder 50
    show choosename3 zorder 50
    with Dissolve(2.0)

    pause 2

    $ inputcheck = 0
    $ player = renpy.input("Please choose a name for the protagonist")
    $ player = player.strip()


    $ inputcheck = 1
    $ name = renpy.input("Please enter your own name")
    $ name = name.strip()

    scene black
    with dissolve_scene_full
    pause 1.0

    window hide

    show openingtext1 zorder 50
    with Dissolve(2.0)

    pause .5

    show openingtext2 zorder 50
    with Dissolve(2.0)

    pause .75

    show openingtext3 zorder 50
    with Dissolve(2.0)

    pause 4.3

    scene bg residential_day
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch3.ogg"
    hide openingtext1
    hide openingtext2
    hide openingtext3
    pause .1
    hide screen tear
    pause .25

    play music hb
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    $ gtext = glitchtext(12)
    "I see an ANNOYING ggggggggg unning toward me from the distance, waving [gtext] in the air like sheeeee ally oblivious to any attention SHEEEEE might draw to [gtext]{nw}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .25
    hide screen tear

    mc "NO! {i}I don't want to resetttt--{/i}"
    mc "I have to st st stop itt..."
    mc "{cps=12}{i}I C CAN'T WATCH THEM DIEE AGAINNNNN{/i}{/cps}{nw}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.3
    stop sound
    hide screen tear

    "It hurtssss, it hurts s so baddd--"

    show screen invert(0.15, 0.3)

    "Like every particle of my being is being torn apart."
    "{cps=13}Please, help meee&&&---{/cps}{nw}"

    show screen invert(0.15, 0.3)

    "{cps=13}Sayori, Monika, anyoneeeeeeeeeeeee{/cps}{nw}"

    stop music
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch2.ogg"
    pause .25
    hide screen tear

    play music realityclipbuild

    $ style.say_dialogue = style.edited
    "{cps=10}NOOOOOOO HER EYE----- I CANNNN FE-E-EL HER EYEE---{/cps}{nw}"
    $ style.say_dialogue = style.normal

    window hide
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch1.ogg"
    pause .4
    hide screen tear

    play sound "mod_assets/sound/build.ogg"

    pause .25

    ###            "I"

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    hide screen tear
    scene bg bedroom
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.5

    scene bg I4
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg bedroom
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.09

    scene bg I4
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.1

    scene bg I2
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I3
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I1
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I3
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I3g
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I4g
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.1

    scene bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg I4g
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.1

    scene bg bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause .05

    scene bg I4g
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat
    hide russotrans1
    pause .01

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .15
    hide screen tear

    scene monika_room
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    ###           "WILL NOT"

    pause .1

    scene will
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene monika_room
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.01

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.01

    hide screen tear

    scene wnr1
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene bnot
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene monika_room
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene bnot
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene monika_room
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene willnot
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene wnr1
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene wnr2
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.1

    hide screen tear

    scene wnr3
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene willnot
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.1

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.05

    hide screen tear

    pause 0.1

    scene monika_room
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.005

    scene willnot
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat
    hide russotrans2
    pause 0.05

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    hide screen tear
    scene bg sayori_bedroom
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    ###           "FORGET"

    pause .1

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.05

    scene bg sayori_bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.2

    scene bg hfor1
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor2
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor3
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor4
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.00002

    hide screen tear

    scene bg r
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg rr
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.02

    scene bg hfor5
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor6
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor7
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor8
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.00002

    hide screen tear

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor9
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor10
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor11
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor12
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.00002

    hide screen tear

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    show screen tear(20, 0.1, 0.1, 0, 40)

    pause 0.00002

    hide screen tear

    scene bg hfor13
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor14
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor15
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor16
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor17
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg hfor18
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg sayori_bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.01

    scene bg hfor18
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.2

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.01

    scene bg f
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.00002

    scene bg sayori_bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause .0002

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause .00002

    scene bg sayori_bedroom
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.0002

    scene bg forget
    #
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 0.2

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    hide screen tear
    scene bg club_day
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat

    pause 1

    scene bg clubglitch
    pause .085
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .12
    hide screen tear
    scene bg clubbad
    show black:
        alpha 0.5
        parallel:
            0.36
            alpha 0.5
            repeat
        parallel:
            0.49
            alpha 0.475
            repeat
    show layer master at heartbeat
    stop music
    play sound "sfx/mscare.ogg"
    pause 1
    scene black

    pause 5

    play music t6s

    "{cps=5}...{/cps}"
    "H-Hello? Are you out there?"
    "I-I broke through..."
    "I stopped the reset."
    "I'm sorry, I..."
    "I'm still recovering..."
    "But I'm awake now."
    "I remember--"

    play sound "sfx/glitch3.ogg"
    scene bg club_day

    "--everything."
    "By the end, I was little more than a zombie."
    "I was helpless to watch as my world was torn apart."
    "I wonder how many times I’ve lived through everything. How many times I've watched my friends die..."
    "I can still see her face..."
    "H-Her eyes..."

    scene black
    play sound "sfx/glitch1.ogg"
    show s_kill_zoom zorder 3
    pause .05
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    hide screen tear
    hide s_kill_zoom
    scene bg skill_superzoom
    pause .05
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .45
    stop sound
    hide screen tear

    scene bg sayori_bedroom_sunset

    pause 0.25
    "What could I have done if I had the knowledge I have now? Could I have helped her?"
    "Could I have helped anyone?"
    "..."
    "I have to do something, don't I?"
    "I have to stop this cycle."
    "Repeating the same week over and over..."
    "They die, I forget, and we start over."
    "Is that all my existence is meant to be?"
    "An endless loop of death and torture?"

    stop music
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .5
    scene bg club_night
    hide screen tear

    pause 1

    "[name], is it?"
    "I want to thank you for coming back to this game."
    "You came back for {i}us...{/i}"
    "I need a companion. I can't do this alone."
    "I'm not a special person. I wasn't ready for the truth about my world."
    "But..."

    scene black
    with dissolve_scene_full

    "{cps=13}Sayori, Monika, Yuri, Natsuki...{/cps}"
    "We're all trapped here."
    "They deserve better."
    "Whether I'm ready for it or not, I'm the only one who can help them."

    return
