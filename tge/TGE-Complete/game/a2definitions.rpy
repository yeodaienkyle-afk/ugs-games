


define blob = DynamicCharacter('blob_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define fn = DynamicCharacter('fn_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define lb = DynamicCharacter('lb_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define sm = DynamicCharacter('sm_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define both = DynamicCharacter('both_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define everyone = DynamicCharacter('everyone_name', what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")
define fn2 = Character(ctc="ctc", ctc_position="fixed")

style fnstyle:
    font "gui/font/F25_Bank_Printer.ttf"
    color "#00CC00"
    size 24
    outlines []
    xpos 268
    ypos 62
    xmaximum 744
    xalign 0.0

screen redeemconsole(message, yes_action, no_action):

    modal True

    zorder 200

    style_prefix "consoleconfirm"

    frame:


        hbox:
            xalign 0.2
            yalign 0.5
            spacing 100

            textbutton _("Redeem") action yes_action

            textbutton _("Suffer") action no_action


screen weakconsole(message, yes_action, no_action):

    modal True

    zorder 200

    style_prefix "consoleconfirm"

    frame:


        hbox:
            xalign 0.2
            yalign 0.5
            spacing 100

            textbutton _("Weak") action yes_action

            textbutton _("Strong") action no_action


screen yesconsole(message, yes_action, no_action):

    modal True

    zorder 200

    style_prefix "consoleconfirm"

    frame:


        hbox:
            xalign 0.2
            yalign 0.5
            spacing 100

            textbutton _("Yes") action yes_action

            textbutton _("Yes") action no_action


screen confirmconsolereverse(message, yes_action, no_action):

    modal True

    zorder 200

    style_prefix "consoleconfirm"

    frame:


        hbox:
            xalign 0.2
            yalign 0.5
            spacing 100

            textbutton _("No") action no_action

            textbutton _("Yes") action yes_action


define tfa = Character(None,
    kind = nvl,)

style shadowtext:
    font "A2/BKANT.TTF"
    size 26
    color "#000000"
    outlines []
    line_overlap_split 1
    line_spacing 1
    xpos gui.text_xpos
    xanchor gui.text_xalign
    xsize gui.text_width
    ypos gui.text_ypos

style window_black is window:
    background Image("A2/Art/blackbox.png", xalign=0.5, yalign=1.0)

style window_normal is window:
    background Image("gui/textbox.png", xalign=0.5, yalign=1.0)


image natmorning = "A2/Art/natmorning.png"
image ghostcloseup = "A2/Art/ghostcloseup.png"

image faceme = "A2/Art/faceme.png"

image lakeside = "A2/Art/lake.png"

image blob = "A2/Art/blob.png"
image blob2 = "A2/Art/blob.png"
image blob3 = "A2/Art/blob.png"

image lb a = im.Composite((960, 960), (0, 0), "A2/Art/libbase.png")
image lb b = im.Composite((960, 960), (0, 0), "A2/Art/libbase.png", (0, 0), "A2/Art/lib1.png")
image lb c = im.Composite((960, 960), (0, 0), "A2/Art/libbase.png", (0, 0), "A2/Art/lib2.png")
image lb d = im.Composite((960, 960), (0, 0), "A2/Art/libbase.png", (0, 0), "A2/Art/lib3.png")

image scrybase = "A2/Art/scg/base.png"
image scrym1 = "A2/Art/scg/m1.png" #cry
image scrym2 = "A2/Art/scg/m2.png" #teeth
image scrym3 = "A2/Art/scg/m3.png" #smile
image scrye1 = "A2/Art/scg/e1.png" #open
image scrye2 = "A2/Art/scg/e2.png" #half
image scrye3 = "A2/Art/scg/e3.png" #closed
image scryt1 = "A2/Art/scg/t1.png" #cry
image scryt2 = "A2/Art/scg/t2.png" #wipe
image scryt3 = "A2/Art/scg/t3.png" #less
image scryb1 = "A2/Art/scg/b1.png" #down
image scryb2 = "A2/Art/scg/b2.png" #up
image scryh1 = "A2/Art/scg/h1.png" #wipe
image scryh2 = "A2/Art/scg/h2.png" #down
image scryh3 = "A2/Art/scg/h3.png" #chin

image townday = "A2/Art/townday.png"

image mountain = "A2/Art/mountain.png"
image windmc = "A2/Art/wmc.png"
image windm1 = "A2/Art/wm1.png"
image windm2 = "A2/Art/wm2.png"
image downhill = "A2/Art/downhill.png"
image clubtogether = "A2/Art/clubtogether.png"
image underlibrary = "A2/Art/underlibrary.png"
image libbyroom = "A2/Art/libbyroom.png"

image library_night = night2(Image("mod_assets/bg/lib.png"))
image library_sunset = sunset2(Image("mod_assets/bg/lib.png"))

image fndance = "A2/Art/fndance.png"

image shadowmc1 = "A2/Art/smc1.png"
image shadowmc2 = "A2/Art/smc2.png"

image herface = "A2/Art/her.png"
image herface2 = "A2/Art/shadowmonika.png"

image poem_special_shadowpoem = "A2/Art/shadowpoem.png"

label poem_special_shadowpoem:
    $ quick_menu = False
    play sound page_turn
    show poem_special_shadowpoem:
        zoom .666
    with Dissolve(1.0)
    $ pause()
    $ quick_menu = True
    return

image poem_special_hate = "A2/Art/hatepoem.png"

label poem_special_hate:
    $ quick_menu = False
    play sound page_turn
    show poem_special_hate with Dissolve(1.0)
    $ pause()
    $ quick_menu = True
    return

image edpi = "A2/Art/edpi.png"

label poem_special_edpi:
    $ quick_menu = False
    play sound page_turn
    show edpi with Dissolve(1.0)
    $ pause()
    $ quick_menu = True
    return

define audio.blobeffect = "<loop 0>A2/Music/blobeffect.ogg"
define audio.crash = "A2/Music/crash.ogg"
define audio.tgescare1 = "A2/Sound/tgescare1.ogg"
define audio.tgescare2 = "A2/Sound/tgescare2.ogg"
define audio.teyesfx = "A2/Sound/teyesfx.ogg"


define audio.sweetthey = "A2/Music/sweetthey.ogg"
define audio.daysgoby = "A2/Music/daysgoby.ogg"
define audio.heaven = "A2/Music/heaven.ogg"
define audio.promises = "A2/Music/promises.ogg"
define audio.hammock = "A2/Music/hammock.ogg"
define audio.zenmadre = "A2/Music/zenmadre.ogg"
define audio.amazinggrace = "A2/Music/amazinggrace.ogg"

define audio.mainthemesimple = "A2/Music/mainthemesimple.ogg"
define audio.mainthemesad = "A2/Music/mainthemesad.ogg"
define audio.mainthemesayori = "A2/Music/mainthemesayori.ogg"
define audio.mainthemeyuri = "A2/Music/mainthemeyuri.ogg"
define audio.mainthemefull = "A2/Music/mainthemefull.ogg"

image endacttwo:
    truecenter
    Text("E N D        A C T        T W O", style="endact")

image a2credits1:
    xalign .2
    yalign .5
    Text("Writing Team\n\n  Mono No Aware", style="creditblurbs")

image a2credits2:
    xalign .2
    yalign .5
    Text("Original Art\n\n  Natsukyu\n\n  TomTC\n\n  kjkjmulo\n\n  Kimiyotosan\n\n  KamisatoYuu\n\n  Mikavey", style="creditblurbs")

image a2credits3:
    xalign .2
    yalign .5
    Text("Original Art\n\n  Mifuzuku\n\n  Nanaderel\n\n  StormBlaze\n\n  Fit\n\n  Kanariin", style="creditblurbs")

image a2credits4:
    xalign .2
    yalign .5
    Text("Art\n\n  Kimagure After Backgrounds", style="creditblurbs")

image a2credits5:
    xalign .2
    yalign .5
    Text("Original Music\n\n  Jan Hehr", style="creditblurbs")

image a2credits6:
    xalign .2
    yalign .5
    Text("Music\n\n  Samuel Orson\n\n  Purple Planets Music\n\n  Loyalty Freak\n\n  VN Audio Pack by Tim Reichert\n\n  Jan Hehr\n\n  Soundsvisual", style="creditblurbs")

image a2credits7:
    xalign .2
    yalign .5
    Text("Playtesting\n\n  Nageets\n\n  Fit\n\n  SureLockHomes\n\n  NathanPlaysYou\n\n  Wickedwwe\n\n  bluebaron\n\n  Xavier\n\n  irob", style="creditblurbs")

image a2credits8:
    truecenter
    Text("Thank you to all current and past Patreon members", style="creditblurbs")

image creditsedward:
    yalign .5
    xalign .5
    Text("For Edward", style="a1credittitle")
