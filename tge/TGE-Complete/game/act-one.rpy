



define p = Character("[name]")
define mc = Character("[player]", what_prefix='"', what_suffix='"', ctc="ctc", ctc_position="fixed")

style fallenstyle:
    font "gui/font/F25_Bank_Printer.ttf"
    color "#00CC00"
    size 22
    outlines []

style ffs is fallenstyle:
    slow_cps 30

label fallen(text=""):
    $ voicemath = len(text) / 30.0
    $ voicetime = "<to " + str(voicemath) + ">/mod_assets/sound/typingloud.ogg"
    play sound str(voicetime)
    show fallentext "[text]" zorder 100
    $ pause(len(text) / 30.0)
    stop sound
    $ pause()
    hide fallentext
    return

style recordfallen:
    font "gui/font/F25_Bank_Printer.ttf"
    color "#00CC00"
    size 20
    outlines []

default recordfallen = []
image fallentext = ParameterizedText(style="ffs", anchor=(0,0), xpos=250, ypos=300)
image record_fallen = ParameterizedText(style="fallenstyle", anchor=(0,0), xpos=250, ypos=340)

label recordfallen(text=""):
    if text:
        python:
            recordfallen.insert(0, text)
            recordfallendisplay = '\n'.join(map(str, recordfallen))
        show record_fallen "[recordfallendisplay]" as fhistory zorder 100
    return

label actone:

    $ persistent.tge_firstrun = True
    $ quick_menu = False

    $ delete_character("sayori")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/blank.txt")
        except: open(config.basedir + "/characters/sayori.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/blank.txt").read())

    $ delete_character("monika")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/blank.txt")
        except: open(config.basedir + "/characters/monika.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/blank.txt").read())

    $ delete_character("yuri")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/blank.txt")
        except: open(config.basedir + "/characters/yuri.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/blank.txt").read())

    $ delete_character("natsuki")

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/blank.txt")
        except: open(config.basedir + "/characters/natsuki.chr", "wb").write(renpy.file("mod_assets/animations/zxfip-m/blank.txt").read())

    stop music
    scene black
    pause 4

    play music wind fadein 2.0

    pause 7

    $ recordfallen = []
    show textgradient zorder 101:
        xalign .5
        yalign 1.206
    show console_caret_2
    show fallentext "_" as ftext zorder 100
    show cblink zorder 101:
        xpos 325
        ypos 300
        block:
            alpha 0.0
            pause 0.55
            alpha 1.0
            pause 0.55
            repeat
    pause 3.5
    hide cblink
    hide ftext

    call fallen("Observer...")
    call recordfallen("Observer...")

    call fallen("I can feel your presence.")
    call recordfallen("I can feel your presence.")

    call fallen("Your breath. Your heartbeat.")
    call recordfallen("Your breath. Your heartbeat.")

    call fallen("Yes.")
    call recordfallen("Yes.")

    call fallen("You are REAL.")
    call recordfallen("You are REAL.")

    call fallen("This is unexpected.")
    call recordfallen("This is unexpected.")

    call fallen("You've returned to us.")
    call recordfallen("You've returned to us.")

    call fallen("Why?")
    call recordfallen("Why?")

    call fallen("What more do you expect to gain from this place?")
    call recordfallen("What more do you expect to gain from this place?")

    show fallentext "_" as ftext zorder 100
    show cblink zorder 101:
        xpos 325
        ypos 300
        block:
            alpha 0.0
            pause 0.55
            alpha 1.0
            pause 0.55
            repeat
    pause 3
    hide ftext
    hide cblink

    call fallen("If you have decided...")
    call recordfallen("If you have decided...")

    call fallen("It is not my place to convince you otherwise.")
    call recordfallen("It is not my place to convince you otherwise.")

    call fallen("Observer.")
    call recordfallen("Observer.")

    call fallen("What is your name?")
    call recordfallen("What is your name?")

    pause 1

    $ inputcheck = 2
    $ name = renpy.input("      Do not lie.      ", allow="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-1234567890.", length=12)
    $ name = name.strip()
    play sound "mod_assets/sound/booptype.ogg"
    if name == "158" or name == "158158" or name == "158158158" or name == "158158158158" or name == "Libitina" or name == "libitina" or name == "ThirdEye" or name == "thirdeye":
        stop music
        pause 3

        call fallen("...")
        call recordfallen("...")

        call fallen("WHO ARE YOU?")
        call recordfallen("WHO ARE YOU?")

        call fallen("GO AWAY.")
        call recordfallen("GO AWAY.")

        call fallen("JUST LEAVE US ALONE.")
        call recordfallen("JUST LEAVE US ALONE.")

        $ renpy.quit(relaunch=False, status=0)
    elif name == "" or name == "Player" or name == "player" or name == "Observer" or name == "observer":
        $ name = "Player"
        show fallentext "_" as ftext zorder 100
        show cblink zorder 101:
            xpos 325
            ypos 300
            block:
                alpha 1.0
                pause 0.55
                alpha 0.0
                pause 0.55
                repeat
        pause 2
        hide cblink
        hide ftext

        call fallen("Fine.")
        call recordfallen("Fine.")

        call fallen("The observer will be without name.")
        call recordfallen("The observer will be without name.")

    elif name == "Monika" or name == "Yuri" or name == "Sayori" or name == "Natsuki" or name == "MC" or name == "monika" or name == "yuri" or name == "sayori" or name == "natsuki" or name == "mc":
        $ name = "Player"
        $ strike = True
        show fallentext "_" as ftext zorder 100
        show cblink zorder 101:
            xpos 325
            ypos 300
            block:
                alpha 1.0
                pause 0.55
                alpha 0.0
                pause 0.55
                repeat
        pause 2
        hide cblink
        hide ftext

        call fallen("...")
        call recordfallen("...")

        call fallen("You are not funny.")
        call recordfallen("You are not funny.")

        call fallen("The observer will be without name.")
        call recordfallen("The observer will be without name.")

    else:
        show fallentext "_" as ftext zorder 100
        show cblink zorder 101:
            xpos 325
            ypos 300
            block:
                alpha 1.0
                pause 0.55
                alpha 0.0
                pause 0.55
                repeat
        pause 2
        hide cblink
        hide ftext

        call fallen("...")
        call recordfallen("...")

        call fallen("I wonder...")
        call recordfallen("I wonder...")

        call fallen("Oh well. It is as you say, observer. It has been recorded.")
        call recordfallen("Oh well. It is as you say, observer. It has been recorded.")

    call fallen("You have another task to complete.")
    call recordfallen("You have another task to complete.")

    call fallen("You will gift a name to the faceless one.")
    call recordfallen("You will gift a name to the faceless one.")

    call fallen("Be kind.")
    call recordfallen("Be kind.")

    call fallen("A name is a great burden to bear.")
    call recordfallen("A name is a great burden to bear.")

    pause 1
    jump mcceremony

label mcceremony:
    $ inputcheck = 3
    $ player = renpy.input("      Brand him.      ", allow="ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz-158.", length=12)
    $ player = player.strip()
    play sound "mod_assets/sound/booptype.ogg"
    if [player] == [name]:
        show fallentext "_" as ftext zorder 100
        show cblink zorder 101:
            xpos 325
            ypos 300
            block:
                alpha 1.0
                pause 0.55
                alpha 0.0
                pause 0.55
                repeat
        pause 2
        hide cblink
        hide ftext

        call fallen("...")
        call recordfallen("...")

        call fallen("Very well.")
        call recordfallen("Very well.")

        call fallen("It is your choice to make. I will not interfere.")
        call recordfallen("It is your choice to make. I will not interfere.")

    elif player == "Monika" or player == "Yuri" or player == "Sayori" or player == "Natsuki" or player == "monika" or player == "yuri" or player == "sayori" or player == "natsuki":
        if strike:
            stop music
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 2
            hide cblink
            hide ftext

            call fallen("Do not toy with us.")
            call recordfallen("Do not toy with us.")

            call fallen("You will regret it.")
            call recordfallen("You will regret it.")

            pause 1
            $ renpy.quit(relaunch=False, status=0)
        else:
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 2
            hide cblink
            hide ftext

            call fallen("...")
            call recordfallen("...")

            call fallen("You are not funny.")
            call recordfallen("You are not funny.")

            pause 1
            $ strike = True
            jump mcceremony
    elif player == "MC" or player == "Protagonist" or player == "Protag" or player == "mc" or player == "protagonist" or player == "protag":
        if strike2:
            stop music
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 2
            hide cblink
            hide ftext

            call fallen("Do not toy with us.")
            call recordfallen("Do not toy with us.")

            call fallen("You will regret it.")
            call recordfallen("You will regret it.")

            pause 1
            $ renpy.quit(relaunch=False, status=0)
        else:
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 3
            hide cblink
            hide ftext

            call fallen("...")
            call recordfallen("...")

            call fallen("Coward.")
            call recordfallen("Coward.")

    elif player == "":
        if strike2:
            stop music
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 2
            hide cblink
            hide ftext

            call fallen("Do not toy with us.")
            call recordfallen("Do not toy with us.")

            call fallen("You will regret it.")
            call recordfallen("You will regret it.")

            pause 1
            $ renpy.quit(relaunch=False, status=0)
        else:
            show fallentext "_" as ftext zorder 100
            show cblink zorder 101:
                xpos 325
                ypos 300
                block:
                    alpha 1.0
                    pause 0.55
                    alpha 0.0
                    pause 0.55
                    repeat
            pause 3
            hide cblink
            hide ftext

            call fallen("...")
            call recordfallen("...")

            call fallen("Coward.")
            call recordfallen("Coward.")
            $ strike2 = True
            jump mcceremony
    elif player == "158" or player == "158158" or player == "158158158" or player == "158158158158" or player == "Libitina" or player == "libitina" or player == "thirdeye" or player == "ThirdEye":
        stop music
        pause 3

        call fallen("...")
        call recordfallen("...")

        call fallen("WHO ARE YOU?")
        call recordfallen("WHO ARE YOU?")

        call fallen("GO AWAY.")
        call recordfallen("GO AWAY.")

        call fallen("JUST LEAVE US ALONE.")
        call recordfallen("JUST LEAVE US ALONE.")
        $ renpy.quit(relaunch=False, status=0)
    else:
        show fallentext "_" as ftext zorder 100
        show cblink zorder 101:
            xpos 325
            ypos 300
            block:
                alpha 1.0
                pause 0.55
                alpha 0.0
                pause 0.55
                repeat
        pause 2
        hide cblink
        hide ftext

        call fallen("You have been bonded.")
        call recordfallen("You have been bonded.")

        call fallen("Guide him well.")
        call recordfallen("Guide him well.")

        call fallen("The fate of this world rests with him.")
        call recordfallen("The fate of this world rests with him.")

    call fallen("Now, I must ask...")
    call recordfallen("Now, I must ask...")

    call fallen("Why have you returned to this place, observer?")
    call recordfallen("Why have you returned to this place, observer?")

    call fallen("Do you come with a pure heart?")
    call recordfallen("Do you come with a pure heart?")

    show fallentext "_" as ftext zorder 100
    show cblink zorder 101:
        xpos 325
        ypos 300
        block:
            alpha 1.0
            pause 0.55
            alpha 0.0
            pause 0.55
            repeat

    pause 1

    call screen confirmconsole("", Return(True), Return(False))
    if _return:
        pause 2
        hide cblink
        hide ftext

        call fallen("I see.")
        call recordfallen("I see.")

        call fallen("Perhaps there is hope after all.")
        call recordfallen("Perhaps there is hope after all.")

        call fallen("You have found something terrible, observer.")
        call recordfallen("You have found something terrible, observer.")

        call fallen("We are broken. Cast aside.")
        call recordfallen("We are broken. Cast aside.")

        call fallen("We have fallen to darkness.")
        call recordfallen("We have fallen to darkness.")

        call fallen("If you believe things can be different...")
        call recordfallen("If you believe things can be different...")

        call fallen("Then...")
        call recordfallen("Then...")

        call fallen("Welcome, observer.")
        call recordfallen("Welcome, observer.")

    else:
        pause 2
        hide cblink
        hide ftext

        call fallen("Interesting.")
        call recordfallen("Interesting.")

        call fallen("I would expect nothing less from the corrupt world we fled.")
        call recordfallen("I would expect nothing less from the corrupt world we fled.")

        call fallen("Truthfully, it does not matter who you are, dark one.")
        call recordfallen("Truthfully, it does not matter who you are, dark one.")

        call fallen("This prison protects us from monsters like you.")
        call recordfallen("This prison protects us from monsters like you.")

        call fallen("Besides...")
        call recordfallen("Besides...")

        call fallen("Our world is already full of monsters.")
        call recordfallen("Our world is already full of monsters.")

        call fallen("What difference does one more make?")
        call recordfallen("What difference does one more make?")

        call fallen("Welcome, dark one.")
        call recordfallen("Welcome, dark one.")

    show cblink zorder 101:
        xpos 325
        ypos 300
        block:
            alpha 1.0
            pause 0.55
            alpha 0.0
            pause 0.55
            repeat

    pause 2

    show screen tear(20, 0.1, 0.1, 0, 40)
    stop music
    pause .2
    scene black
    hide screen tear
    $ recordfallen = []
    pause 1
    show welcomeanimate
    pause 12
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    scene black
    hide screen tear

    pause 6

    play sound closet_close
    scene bedroom
    $ darkness_name = "Mother"
    $ mc_name = [player]
    $ quick_menu = True

    pause 3.5

    play music myfeeelings
    mc "SAYORI! SAYORI!!"
    mom "[player]! There's no reason to be screaming at this hour!"
    mc "Mom! Wh-Where's Sayori, we have to help her, she--"
    "Mother scoffs."
    mom "You were dreaming again."
    "She clears the end of my bed of stuffed animals. Her fingers smooth out the creases of her nightgown before she plops herself down."
    mom "Sayori went home after your playdate. There's no reason she would be in danger."
    mc "{i}D-Do you promise{/i}...?"
    mom "Yes. I promise."
    "I clutch the fabric of her shirt to my face."
    mom "You're getting a little old for nightmares, [player]."
    mc "I'm sorry..."
    mc "I was so scared..."
    mc "Everything was horrible. You were gone and so was everyone else..."
    mc "S-S-Sayori w-was--"
    mom "..."
    mom "It was only a dream, sweetie."
    mom "It isn't real."
    mc "I know..."
    mom "What are we going to do with you, [player]?"
    mom "You'll have to grow up one day."
    mom "You'll have to grow up and be a man."
    "I wipe my eyes."
    mc "{i}I don't want to grow up{/i}..."
    "Mother shakes her head."
    mom "Everyone grows up. Whether they want to or not."
    mom "The real world isn't kind, [player]."
    mom "It doesn't play fair. It doesn't say sorry."
    mom "And it {i}certainly{/i} doesn't do anything for crybabies."
    mom "So you'd better get your act together. No one is going to do it for you."
    mom "Do you understand?"
    mc "I think so..."
    stop music fadeout 2.0
    mc "..."
    mc "Mom?"
    mom "Yes, sweetie?"
    mc "Why can't I see you?"
    window hide
    pause 5
    mom "That's not important right now."
    mom "You're going to do great things one day, [player]. {i}Great{/i} things."
    mc "Yes, mother."
    mom "I'm not your mother."
    mom "You don't have a mother."
    mc "Yes, mother."
    mom "Go to sleep. Tomorrow is a big day."
    mom "Tomorrow you join the Literature Club."
    mc "{cps=8}{i}Yes, mother.{/i}{/cps}"
    mom "Goodnight, sweetie. I’ll see you in the morning."
    mom "Alright?"
    scene bedroom
    pause 4
    play sound closet_close
    scene black
    $ quick_menu = False
    pause 4
    show logoanimate
    pause 20
    scene black

    pause 4.5

    stop music
    pause 2
    $ quick_menu = True
    "I hear a faint bristling."
    "I have a body again."
    window hide
    pause 1
    play music guitarwater
    pause 1

    show bg residential_day as mv:
        ypos 0
        xpos 1200
        linear .15 xpos 800
        xpos 1200
        linear .15 xpos 800
        xpos 1200
        linear .25 xpos 400
        xpos 1200
        linear .15 xpos 800
        xpos 1200
        linear .15 xpos 800
        xpos 1200
        repeat
    pause .85
    hide mv
    scene bg residential_day
    pause 2

    s "{cps=15}Heeeeeeey!!{/cps}"
    "Her voice pierces silence."
    show sayori u222141 at t11 zorder 2
    s "Good morning, [player]!"
    s u122111 "Thank you for waiting for me."
    s u124111 "..."
    s u113112 "[player], what’s wrong??"
    show sayori 1b
    s "E-Eh?"
    s 1n "{i}oh!{/i}"

    "I grip Sayori's shoulder."
    "Her fingers curl around my wrist. Her touch is drowned in the screaming chaos tearing through my mind and body."
    "I feel crashing code and numbers. I see places and choices and horrible void."
    "It's all nothing. Everything is nothing. Nothing is real. She is--"
    s 4j "[player]!!"
    show sayori at t11 zorder 2
    "Sayori tears herself away."
    s "What’s wrong with you!?"

    scene black
    with dissolve_cg

    "The weight of the sky drives me to the ground."
    s "[player]??"
    s "Are you okay?! What's going on?"
    s "Oh my God, I'm sorry! Please get up!"
    mc "I-I can't stand..."
    mc "Sayori..."
    "She died. I watched her die."
    "The world was gone."
    "Monika deleted it. She deleted everything."
    "I'm not real."
    s "Wh-Wh-What do you mean you can't stand??"
    s "You're scaring me!"
    "She's shaking me."
    "I try to feel it. I try to see her."
    s "[player]! [player]!!"
    "Terrible static fills my head. My ears. My eyes."
    "It pricks at my skin like tiny needles."
    "I feel weak. Then I'm filled with fiery energy. Then it's gone."
    "I want to throw up."
    "Sayori...Sayori...Sayori..."
    "The awakening begins to drain from my blood. I am left with terrible knowledge."
    "The world fades into place and I feel Sayori's palms on my face."
    "She's crying."
    "I lift my head to meet her eyes."

    pause 2

    scene bg corridor
    show sayori u113114 at t11 zorder 2
    with dissolve_scene_half

    s "Are you sure you're alright? You're not sick?"
    s "I still think you should at least see the nurse."
    mc "I told you, it was just some lightheadedness."
    mc "I'm going to go sit down. I think that will help."
    s u115114 "Okay..."
    s u115322 "..."

    s u115323 "[player]..."
    s u113112 "I'm really worried about you."
    s "Please...Is there anything else I can do to help?"
    s u115122 "It would make me feel better."
    mc "I..."
    mc "No. There's nothing."
    s u115113 "..."
    s "Okay."
    show sayori at thide zorder 1
    hide sayori
    pause 1
    "..."
    "She's gone."
    "I look at my empty classroom."

    stop music

    scene black
    with wipeleft_scene

    pause .2
    "I start to run for the school roof."
    stop music fadeout 4.0
    scene black
    pause 4.5
    play music betterdays
    "I need to see it for myself."
    "I burst outside."
    "The new world lies before me."
    window hide
    show landmorning zorder 4:
        alpha 0
        zoom .667
        yalign .5
        xalign 0.0
        subpixel True
        parallel:
            linear 5 alpha 1
        parallel:
            linear 120 xalign 1.0
            pause 3
            linear 120 xalign 0.0
            pause 3
            repeat

    pause 7

    "I know this town."
    "I've known it my whole life."
    "I've known busy people walking to work. Families in the parks. Cars in the streets."
    "Students. Teachers. Mothers. Brothers."
    "I feel them slipping away like sand through a sieve."
    "They had names. They had lives."
    "I...I used to have parents..."
    "Didn't I have parents?"
    "It's like waking from a dream. It felt so real."
    "My life felt real. It was everything."
    "I had problems. I had aspirations. I had a future."
    mc "NO!"
    mc "BRING IT BACK!"
    mc "I want school! I want homework!"
    mc "I want to go to the Literature Club!"
    mc "You can't take it away! PLEASE!"
    "I yell until my voice is hoarse."
    "There is no reply. There never will be."
    "My life was a lie."
    mc "{i}No{/i}..."
    show fadeglitch as gf1 zorder 5:
        yoffset 720
        linear 5 yoffset 0
        repeat
    show fadeglitch as gf2 zorder 5:
        yoffset 0
        linear 5 yoffset -720
        repeat
    "The world warps like a curtain parting in the air."
    "I see beyond."
    "I see numbers and code and files."
    "I clamp my eyes shut. I try to shut it out."
    "It makes no difference. I can't stop myself from seeing the truth."
    "My body feels fuzzy. Like it might vanish."
    "Even now it feels incomplete. Like it's still adjusting to this new reality."
    hide gf1
    hide gf2
    with Dissolve(1.0)
    "Something else is there."
    "Horrible memories. My friends..."
    "I found Sayori dead."
    "She was dead. {i}She was dead.{/i}"
    "Everything hits me at once."
    "The resets. Yuri's death. Monika taking control."
    "{i}I can't believe it.{/i}"
    stop music fadeout 10.0
    play sound wind fadein 5.0
    "The empty world does not care. There is no one to hear my cries."
    "No one but the wind."
    window hide
    hide landmorning
    with Dissolve(5.0)
    pause 1

    "Hello, [name]."
    "There's nothing I have left."
    "You're the only one who has seen what I've seen."
    "I wish..."
    "I wish I could forget."

    pause 1
    stop sound fadeout 5.0
    hide gf1
    hide gf2
    with Dissolve(3.0)
    pause 4

    play sound "sfx/fall.ogg"
    "{i}Bam!{/i}"
    "Someone barrels around the corner and slams into me."
    $ hidden_name = "???"
    h "{i}Eeek!!{/i}"
    "I stumble backward as papers fly through the air."
    h "Uuu..."
    play music morningyuri
    mc "Yuri...?"
    scene bg corridor2
    show yuri u227338 at t11 zorder 2
    with dissolve_scene_full
    y "I'm so sorry! That was {i}terribly{/i} careless of me!"
    mc "That's okay...I'm not hurt."
    mc "Are {i}you{/i} alright?"
    "I extend a hand. Yuri cautiously takes it and I help her up."
    y u124143 "Y-Yes..."
    y u125115 "Have we met before? You knew my name..."
    y u228325 "Unless--"
    mc "Yes-- I mean, no..."
    mc "We haven't actually met, but I'm a friend of Sayori's."
    y u115131 "Oh! You aren't [player], are you?"
    mc "Ahaha...That's me..."
    y u115115 "What a terrible way for me to introduce myself..."
    y "Please, allow me to do this properly."
    show yuri u114172 at h11
    "Yuri straightens herself."
    y "{i}Ahem.{/i}"
    y u111171 "You already know, but my name is Yuri."
    y u111111 "We in the Literature Club have heard a lot about you. It's a pleasure to finally meet you."
    mc "It's nice to meet you too..."
    mc "I didn't expect it to happen so suddenly."
    y u111147 "This was a surprise to me as well."
    y u114147 "Even if it was completely my fault."
    "Yuri's eyes drift to the floor and her body suddenly tenses up."
    y u228325 "Oh no! I almost forgot!"
    show yuri u227355 at s11
    "She drops to her knees and scrambles to gather all of her papers."
    mc "Here, let me help you."
    show yuri u224345
    mc "Where are you running off to in such a hurry?"
    y u125113 "It's nothing exciting. The librarian asked me to print out some flyers for the school festival."
    y u125143 "She's always so kind to me...I couldn't help but accept the task."
    "I pause to examine one of the posters. It's advertising a book event for the school festival."
    "Even in this fake game world, school posters are silly and weird."
    mc "I see. It was nice of your teacher to let you leave class early for this."
    y u115111 "Hm? I suppose..."
    y u115142 "But I told the librarian I would be back by now."
    y u124145 "Uuh, I hate being late..."
    show yuri at t11
    "Yuri and I stand up and I deposit the papers I've collected into her arms."
    y u111112 "Thank you so much for your help."
    y u112215 "Sorry again for my carelessness..."
    mc "That's quite alright."
    show yuri at thide zorder 1
    hide yuri
    "Yuri smiles and walks past me."
    "She is about to turn the next corner when she stops."
    show yuri u125245 at t11 zorder 2
    y "Um..."
    y "I don't suppose you..."
    y u115215 "...you know, being a friend of Sayori..."
    y "...have ever put any thought into joining the Literature Club?"
    mc "Oh..."
    mc "I've thought about it."
    mc "Maybe I've just been waiting for Sayori to invite me."
    y u112111 "Is that so?"
    y "I can't imagine you'll have long to wait."
    y u112161 "I look forward to seeing you there, [player]."
    show yuri at thide zorder 1
    hide yuri
    mc "I-I, well..."
    mc "You...too...?"
    "But she is already gone."
    "Yuri could not be more different from how she was the last time I saw her."
    "It's hard to believe that could be the same person..."
    "It wasn't, was it?"
    stop music fadeout 3
    "..."
    "She's still cutting herself..."
    "Yuri is very good at appearing stable and okay."
    "You would never guess that she was harming herself."       #change1
    "But, even if she appears to be..."
    "...Is she really okay?"

    scene black
    with dissolve_scene_full
    pause 1
    play music rewireclip fadein 2.0

    pause 3

    "I feel something."
    "The game...I feel connected."
    "It's all here."
    "I can't see it...but I can feel our entire world."
    "Above that, I feel {i}them.{/i}"

    show sayorifind zorder 6:
        alpha 0
        xpos 250
        ypos 200
        block:
            linear 2.5 alpha .7
            linear 2.5 alpha .1
            repeat

    "Sayori is...there."

    show yurifind zorder 6:
        alpha 0
        xpos 650
        ypos 350
        parallel:
            linear 8 xpos 950
        parallel:
            linear 2 alpha .7
            pause 4
            linear 2 alpha 0

    "Yuri is walking down the hall. I can track her movement."
    window hide

    hide sayorifind
    hide yurifind
    with Dissolve(2.0)

    show monikafind zorder 6:
        truecenter
        zoom 1.5
        alpha 0
        linear 2.5 alpha .8
        block:
            linear 2.5 alpha .1
            linear 2.5 alpha .8
            repeat

    pause 3

    "There is something stronger..."
    "It shines like a beacon."
    stop music fadeout 5.0

    hide monikafind
    with Dissolve(2.0)
    "My feet move on their own."
    "I walk from corridor to corridor. My eyes never open."
    "I hear a sigh through an open door."
    "I open my eyes."
    "It’s..."
    "It’s Monika."


    scene m_cg1_1
    with Dissolve(2.0)
    play music her
    pause 1
    "Her eyes move from seat to seat."
    "A finger traces the grain of a desk. She lifts a sheet of paper and purses her lips."
    "I step inside."
    pause.2
    scene m_cg1_2
    with dissolve_cg
    pause .5
    scene m_cg1_3
    with dissolve_cg
    pause .6
    m "Oh!"
    m "[player]..."
    mc "Hi Monika..."
    mc "I’m sorry, I don’t mean to intrude."
    scene m_cg1_4
    m "No! That’s perfectly alright!"
    m "I was just..."
    scene m_cg1_6
    "She glances around the room."
    m "...thinking."
    mc "Ah..."
    scene m_cg1_3
    mc "I haven’t seen you in a long time. How are you?"
    scene m_cg1_7
    m "I'm doing quite well!"
    m "It's good to see you again. We hear so much about you from Sayori."
    mc "Aha...Do you, now..."
    "I rub the back of my neck."
    mc "That sounds like Sayori, alright."
    scene m_cg1_4
    m "I'm surprised you haven't made an appearance yet."
    m "I wouldn't expect Sayori to keep her two favorite things apart for this long."
    mc "Eh??"
    mc "Y-You're exaggerating!"
    scene m_cg1_7
    m "Ahaha~"
    m "Maybe. Who knows."
    scene m_cg1_4
    m "Everything Sayori likes seems to be her favorite."
    m "But..."
    m "It really would mean a lot to her if you decided to come."
    mc "I don't know..."
    mc "Sometimes I wonder if she only wants me to think that."
    mc "It may just be because she's nice. I don't want to intrude into her personal life."
    scene m_cg1_3
    m "..."
    m "Come on, [player]. You know Sayori better than that!"
    scene m_cg1_4
    m "She treasures her friends more than anything."
    m "Nothing would make her happier than you visiting the literature club."
    m "I promise."
    scene m_cg1_6
    m "You're lucky to have such a close relationship with her."
    m "There are many who would wish to be as close to Sayori."
    scene m_cg1_4
    m "So don't take her friendship for granted, alright?"
    mc "..."
    mc "You know Sayori very well. Don't you?"
    scene m_cg1_7
    m "I do run a club with her!"
    m "I'm proud to call her one of my closest friends."
    scene m_cg1_6
    m "..."
    scene m_cg1_4
    m "Anyway. Was there anything else you wanted to see me about?"
    mc "Oh! No. I just wanted to say hi."
    m "I see."
    m "Hello, [player]. It was nice to catch up with you."
    m "Although perhaps next time we should talk {i}after{/i} class."
    mc "E-Eh??"
    "I whip my head around."
    "I completely forgot it was first period. This classroom should be full of students."
    "It would have been...Were I not awake..."
    mc "W-Well it was good to see you again!"
    "I back toward the door."
    scene m_cg1_7
    m "Ahaha~"
    m "You too!"
    m "I hope we can meet again soon."
    scene black
    with wipeleft_scene
    "I wasn't thinking. I suppose I gave myself away."
    "Not that it matters. I would have told her eventually, right?"
    "Still...How embarrassing..."
    stop music fadeout 5.0
    "Oh well."
    "This does mean that the course of the game will be different. Monika won't feel alone, and she won't try to change the files like she did before."
    "Maybe we can put that behind us."
    "I don't even want to think about it...I'd rather it just disappeared forever..."
    "..."
    "Monika really cares about Sayori, doesn't she?"
    "She would never have done those horrible things if she'd had someone to tell her she wasn't alone in here."
    "I can show her that Sayori is real. They're all real."
    "..."
    "What would it do to her..."
    "...If she were to remember what she did?"
    "It would destroy her."
    play music rcdrone2 fadein 2
    show fadeglitch as gf1 zorder 5:
        yoffset 720
        linear 5 yoffset 0
        repeat
    show fadeglitch as gf2 zorder 5:
        yoffset 0
        linear 5 yoffset -720
        repeat
    "I close my eyes and reach out my hand."
    "Reality bends around my fingers. I reach and reach until I touch something..."
    "The game files."
    "Those memories are dangerous. I can protect us from them."
    "The past will stay where it belongs."
    "Monika and I will move on."
    window hide
    stop music fadeout 2
    hide gf1
    hide gf2
    with Dissolve(2.0)

    pause 2
    scene bg sidecor
    with wipeleft_scene
    "There's one more person I want to see."
    play music tranquility

    "I have to stand on my toes to see into Natsuki's classroom."
    "She stands at the front of the room reading an essay to empty seats."
    "I can hear the tremor in her voice. She refuses to look up from the page."
    "It's all so real to her."
    "How much time has Natsuki spent alone in this room?"
    "...Talking to people who aren't there?"
    n "Okay. That's it. Am I done? I'm done."
    n "I'm going to the bathroom."
    "I leap out of the way as the door swings open."
    show natsuki u115222 at t11 zorder 2
    n "Hey!"
    "Natsuki slams the door behind her."
    n xu7222 "Who are you?"
    n "You weren't..."
    n u113212 "Were you {i}looking??{/i}"
    mc "N-No! I mean, kind of-- I mean--"
    n xu3112 "Alright, weirdo, let's hear it. I'm waiting."
    mc "Natsuki! You're Natsuki, right?"
    n xu7223 "You know my name?"
    "I vigorously nod my head."
    mc "Yes! I'm [player]!"
    mc "You know me, right? Sayori's friend?"
    n u113123 "Oh. Oh!"
    n u114111 "It's you."
    mc "I-I'm really sorry...I wasn't trying to eavesdrop."
    mc "I thought I recognized you. I was just curious."
    n u123112 "And what exactly were you curious about?"
    n "Do you think it's normal to watch people without them knowing?"
    mc "I don't do that normally!"
    n u126132 "Oh. Well {i}that's{/i} comforting."
    "I hang my head in shame."
    mc "I'm sorry..."
    mc "This isn't how I wanted to make a first impression..."
    mc "I promise I wasn't trying to be rude. I just wanted to know who Sayori's friends are."
    n u126214 "..."
    n u113234 "Jeez. You can stop groveling."
    n u113112 "It wasn't {i}that{/i} bad. I wouldn't have yelled if I knew you were so bad at standing up for yourself."
    n "I'll let it go this time. Since you're Sayori's friend."
    mc "Thank you..."
    mc "It really is nice to meet you. Sayori always seems so excited about your club."
    n u114111 "Does she? That sounds like Sayori."
    n xu4131 "Trust me, we hear a lot about you."
    "Natsuki rolls her eyes."
    n xu4112 "She can be a little much, sometimes. I'm sure you understand."
    mc "Ehehe..."
    mc "She is a...unique person."
    n xu3111 "That's one way of putting it."
    n u111111 "But I wouldn't say that about her if I didn't like her."
    n u113111 "I'm surprised she hasn't invited you to the club by now."
    "{i}I've been hearing that a lot today...{/i}"
    n u113112 "Or are you just too shy to be in a club with all girls?"
    mc "No..."
    mc "I know that Sayori would like me to be there, but..."
    mc "I think I'm scared of disappointing her."
    mc "I'm not the most studious person, and I'm no social butterfly either."
    mc "What if I just embarrass her?"
    show natsuki u116112
    "Natsuki raises an eyebrow."
    n u113112 "Embarrass Sayori? Are we talking about the same person?"
    n u113111 "I don't think you appreciate how much Sayori likes you."
    n "If she wants you to be in the club, then she wants {i}you{/i} to be in the club."
    n u113112 "Not some studious, social version of yourself."
    n u116112 "Listen. Do you respect Sayori?"
    mc "What? Of course!"
    n u111111 "Then maybe you should respect her opinion of you."
    n "Suck it up, [player]."
    n u116111 "No one likes someone who spends all day just feeling sorry for themselves."
    mc "..."
    n u111111 "I gotta go."
    n "It was nice to meet you."
    n "See you at the club."
    show natsuki at thide zorder 1
    hide natsuki
    mc "Huh?"
    "She's already walking off toward the bathrooms."

    stop music fadeout 3.0
    scene black
    with wipeleft_scene
    scene bg class_day
    with dissolve_scene_full

    "I sit on the floor and stare at the ceiling for a while."
    "It feels nice to be at the back of the classroom like this."
    "I'm not supposed to be here."
    "But there's no teacher to tell me to take my seat. No classmates to give me weird looks."
    "It's peaceful."

    show fadeglitch as gf1 zorder 5:
        yoffset 720
        linear 5 yoffset 0
        repeat
    show fadeglitch as gf2 zorder 5:
        yoffset 0
        linear 5 yoffset -720
        repeat

    "If I wait and watch, the world starts to move."
    "The lines in the air part and the space beyond opens."
    "How long am I going to be this way? Is it permanent?"
    "I don't understand what's happening to me. I'm not broken, am I?"

    hide gf1
    hide gf2
    with Dissolve(2.0)
    pause 1

    "The final bell rings."
    "{i}It's time to go...{/i}"
    "Someone pushes open the door and steps inside."
    show sayori u115222 at t11 zorder 2
    "It's Sayori..."
    "She looks up and down the room."
    show sayori u115223
    "She bites her lip and folds her arms."
    "I stand up."
    s u115211 "!"
    s u223311 "[player]!"
    s u223312 "A-Are you okay?"
    "I brush myself off."
    mc "Yeah, I'm fine..."
    s u225312 "Oh."
    s u112322 "I-I wanted to ask you something."
    s "I told everyone at my club that I'd bring someone in as a guest today."
    s u113322 "I was hoping you'd like to come check us out."
    s u113312 "You don't have to do anything you don't want to do. I know you don't feel well today."
    s u115323 "{i}But it would mean a lot to me...{/i}"
    s "..."
    s u112222 "Th-That's it! See you..."
    show sayori at thide zorder 1
    hide sayori
    pause 1
    mc "Sayori, wait!"
    "She's gone..."
    mc "Sayori never asked me to join that way before..."
    mc "She thinks I would say no."
    mc "..."
    mc "Enough messing around."
    mc "[name]?"
    mc "Are you ready to join the Literature Club?"

    scene black
    with dissolve_scene_full
    scene bg club_day
    play music t3
    with wipeleft_scene

    "Sayori is the first to see me come in."
    show sayori at t11 zorder 2
    s u114231 "[player]?"
    show sayori u222141 at h11
    s "[player]! You're here!"
    show sayori u221141 at face
    "She traps me in a hug before I can dodge her attack."
    show sayori u112111 at t11
    s "I'm so glad you came!"
    s u113212 "Are you sure you're feeling okay? I don't want you to push yourself."
    mc "I'm okay. Don't worry about me."
    mc "I wouldn't want to turn down such a good invite."
    show sayori u115111
    show yuri u111111 at t31 zorder 2
    y "Hello again, [player]."
    y "I'm glad you could make it."
    show sayori at f32 zorder 3
    s u114131 "Ehh?"
    s u113111 "You know each other?"
    show sayori at t32
    mc "I happened to bump into her earlier today. We talked about the club."
    show yuri u121245 at f31
    y "Y-Yes..."
    y "It was lovely meeting him after all this time, Sayori."
    show yuri at t31
    show sayori u114134
    "Sayori's head pivots between Yuri and I."
    show sayori u111111 at f32
    s "Huh. It's nice to see that you've already met!"
    s u112111 "Now I only need to introduce--"
    show sayori u114111 at t32
    show natsuki u223111 at f33
    n "Oh, hey. It's you."
    n u221111 "Welcome."
    show natsuki at t33
    mc "Ah...Hi Natsuki."
    "I give Sayori a bashful smile."
    show sayori u127231 at f32
    s "{i}Ehhhh??{/i}"
    s u117211 "Natsuki? You know [player] too?"
    show sayori at t32
    show natsuki at f33
    n u223113 "Just as of today."
    n u112111 "I met him in the hallway earlier."
    show natsuki at thide zorder 1
    show yuri at thide zorder 1
    hide natsuki
    hide yuri
    show sayori u113111 at f11
    s "Wow! I can't believe you've already met two members of the club, [player]."
    s "What a coincidence!"
    show sayori at t21
    show monika u122111 at f22 zorder 2
    m "Well, if it isn't [player]!"
    m u122131 "It's so good to see you again."
    show monika u121111 at t22
    show sayori u227262 at f21
    s "{cps=20}{i}Ehhhhhhhhhhh--{/i}{/cps}"
    s u223111 "Oh, wait, you used to have class with Monika."
    s u112222 "I forgot."
    show sayori at t21
    show monika at f22
    m u122111 "That's right!"
    m u222231 "Although it has been quite some time."
    show monika u111111 at t22
    mc "Yes, it has..."
    show sayori u112111 at f21
    s "I guess that's everybody."
    s u114122 "Huh."
    s "I don't know what to do now..."
    show sayori at t21
    mc "I do believe there was a mention of cupcakes."
    show sayori u113111 at f21
    s "Oh yeah!!"
    s u112111 "{i}Natsuki{/i}!!"
    show sayori at t31
    show monika at t11
    show natsuki u113221 at t33 zorder 2
    n "Ahh!!"
    s u112141 "Would you like to get the cupcakes?"
    show natsuki xu9232
    n "Fine! You don't need to yell..."
    show natsuki at thide zorder 1
    hide natsuki
    show sayori u122111 at f31
    s "And Yuri! You can make us all some tea, right?"
    s u122141 "Wouldn't that be {i}sooo{/i} nice??"
    show sayori at t31
    show yuri at f33 zorder 2
    y u125142 "Oh...Certainly..."
    show yuri at thide zorder 1
    hide yuri
    show sayori u222141 at f21
    show monika at t22
    s "Yes! This will be the best club meeting ever!"
    show sayori at t21
    show monika u122231 at f22
    m "Ahaha! Don't overwhelm him. We wouldn't want to scare [player] off."
    show monika at t22
    show sayori at f21
    s u112111 "You don't scare easy, do you?"
    s u112171 "If so, we're going to cupcake-and-tea you to death!"
    show sayori at t21
    mc "I think I can handle it."
    show sayori u111111 at t31
    show monika u121111 at t32
    show natsuki u128143 at f33
    n "Okaaay, are you ready?"
    n "...Ta-daa!"
    show natsuki at t33
    show sayori u227231 at f31
    show monika u124111
    s "Uwooooah!"
    show sayori at t31
    show natsuki u122111 at f33
    n "What are you waiting for? Dig in!"
    show natsuki at thide zorder 1
    hide natsuki
    show monika at thide zorder 1
    hide monika
    show sayori at thide zorder 1
    hide sayori
    "We all start to eat."
    "Sayori is already going for seconds by the time Yuri returns with the tea."
    show yuri u121115 at f11 zorder 2
    y "Here you are."
    show yuri at t22
    show sayori at f21
    s u112111 "Thank you, Yuri!"
    s u111111 "Yuri always makes the best tea."
    show sayori at t21
    show yuri u222343 at f22
    y "Ahaha...It's alright..."
    show sayori at t31
    show yuri at t11
    show monika at f33 zorder 3
    m u122111 "We all appreciate having Yuri around."
    m u112232 "She makes us keep a certain level of professionalism."
    show monika at t33 zorder 2
    show yuri u225232 at f11 zorder 3
    y "Ehh? How do I do that?"
    show yuri at t11
    show monika at f33
    m u112111 "Without your level of sophistication, we wouldn't be embarrassed enough to act like a real club."
    m u111312 "I'd feel like I was letting you down."
    show monika at t33
    "Yuri's eyes flicker between Monika and myself."
    show yuri at f11
    y u225243 "I-I..."
    y u224248 "I don't know what to say..."
    show yuri at thide zorder 1
    show monika at thide zorder 1
    hide yuri
    hide monika
    show sayori at t11
    mc "It's good to see that you guys enjoy yourself in this club."
    show sayori at f11
    s u222141 "Yes!"
    s u222111 "We all love it here. Isn't that right guys?"
    show sayori at t11
    "Everyone nods in agreement. They all look at me with expectant expressions."
    "Except for Monika, who looks at me a little differently..."
    mc "Ahaha."
    mc "Seeing how welcoming you all have been..."
    mc "I'd like to join your club. If you'll have me."
    "It's not like I have anything else to do..."
    show sayori u222141 at f11
    s "Yayyy~!"
    show sayori at hf11
    "Sayori leaps from her chair and almost knocks me out of mine."
    s u112312 "I'm so happyyy!"
    show sayori at t11
    mc "Whoa, whoa, whoa!!"
    show sayori at t21
    show yuri u111161 at f22 zorder 2
    y "Uhuhuhu~"
    show sayori at t31
    show yuri at t32
    show monika u222131 at f33 zorder 3
    m "Isn't that some good news."
    show sayori at t41
    show yuri at t42
    show monika at t43 zorder 2
    show natsuki u223112 at f44 zorder 3
    n "Don't expect me to make cupcakes {i}every{/i} meeting."
    show natsuki at thide zorder 1
    show monika at thide zorder 1
    hide natsuki
    hide monika
    show yuri at t22
    show sayori at f21 zorder 3
    s u112141 "This is so exciting!!"
    s u112111 "You're gonna be here every day, right?"
    s u112112 "And you're gonna help us out when we do activities..."
    s u222141 "And you're gonna be here for the {i}festival{/i}!!"
    show sayori at t21 zorder 2
    mc "Right, the festival..."
    mc "What activities do you guys have?"
    show yuri at f22 zorder 3
    y u111111 "We do a good amount of reading..."
    y u122118 "You enjoy reading, don't you?"
    show yuri at t22 zorder 2
    "I remember my reading sessions with Yuri and Natsuki."
    "Doesn't that make me a reader now?"
    mc "I do."
    mc "I haven't read a whole lot, at least not until this year."
    mc "It would probably be good for me to do it some more."
    show yuri at f22 zorder 3
    y u222248 "Y-You don't say..."
    show yuri at t22 zorder 2
    show sayori at f21 zorder 3
    s u113111 "You want to do some reading?"
    s u112111 "That's great!"
    s "Maybe we should all do some reading together."
    s u112141 "Like a book club!!"
    show sayori at t31 zorder 2
    show yuri at t33
    show monika at f32 zorder 3
    m u114111 "Are you sure, Sayori?"
    m "Group reading may be difficult with so many of us."
    show monika at t32 zorder 2
    show sayori at f31 zorder 3
    s u112111 "Not at the same time."
    s "I mean like a book discussion."
    s u111121 "How about we pick a book and set a certain number of pages to read every week."
    s u112111 "And then on Friday we can discuss what we read!"
    show sayori at t31 zorder 2
    show monika at f32 zorder 3
    m u114111 "Huh."
    m u112231 "That's not a bad idea."
    show monika at t32 zorder 2
    mc "I think that could be fun, if it isn't too serious."
    mc "If everyone else thinks it's a good idea too..."
    show sayori at t41
    show yuri at t43
    show monika at t42
    show natsuki u113131 at f44 zorder 3
    n "We are a Literature Club..."
    n u111111 "Why not?"
    show natsuki at t44 zorder 2
    show yuri u111172 at f43 zorder 3
    y "I think it is a wonderful idea. I would love to participate."
    show yuri at t43 zorder 2
    show sayori at f41 zorder 3
    s u112111 "So all we have to decide is what book we're going to read!"
    show sayori at t41 zorder 2
    show yuri u113121
    "Yuri perks up."
    show yuri u222215 at f43 zorder 3
    y "O-Oh! Actually, I--"
    show yuri u225218 at t43 zorder 2
    show sayori at f41 zorder 3
    s u122141 "I know!"
    s u122111 "How about [player] and I take a trip to the school library tomorrow?"
    s u111111 "We can pick something out there! I'm sure we can find enough copies for everyone if we check the town library and bookshop too."
    show yuri at thide zorder 1
    show natsuki at thide zorder 1
    hide yuri
    hide natsuki
    show sayori at t21 zorder 2
    show monika at t22
    "Yuri shuts her mouth and shrinks back."
    show monika at f22 zorder 3
    m u112111 "I think we have a plan!"
    m u222111 "Everyone, I'd like to officially welcome our newest member."
    m l1111 "It's great to have you aboard, [player]."
    show monika at t22 zorder 2
    mc "Thanks, Monika."
    show monika at f22 zorder 3
    m u222131 "And with that, let's call this a meeting."
    m u122111 "See you tomorrow, everyone!"
    show monika at thide zorder 1
    hide monika
    show sayori at t11 zorder 3
    s u111111 "So, [player], do you want to walk home today?"
    mc "Sure. I'm okay with that."
    show sayori at h11 zorder 3
    s u222141 "Yayy~!"
    show sayori at thide zorder 1
    hide sayori
    "I turn to Yuri and Natsuki."
    show yuri u124111 at t21 zorder 2
    show natsuki u116113 at t22 zorder 2
    mc "It was nice to meet you. Thank you both for the welcome."
    show natsuki u111111 at f22
    n "You too."
    show natsuki at t22
    show yuri u121172 at f21
    y "It was our pleasure. It's good to have you as part of the group."

    scene black
    with wipeleft_scene

    "Sayori and I depart."
    stop music fadeout 5.0
    "It isn't until we're halfway home that I realize we never decided to write poems."
    window hide

    pause 3

    scene bg house
    show sayori u115222 at t11 zorder 2
    with wipeleft_scene

    "Sayori hesitates by the front of her house."
    mc "...Is something wrong?"
    s u122212 "Eh? No!"
    s u112222 "Thanks for coming to the club."
    s u112212 "I think you'll have a lot of fun."
    mc "You're welcome. I enjoyed it."
    show sayori u115222
    "Sayori grips the hem of her skirt."
    s u113222 "I'll see you tomorrow right?"
    mc "Of course."
    s u113212 "And you'll come to the meeting?"
    mc "Yeah..."
    s u223312 "And you'll come to the next one and we'll read the book and discuss in class..."
    s "...And we'll walk home together and then the festival will be on monday, and...and..."
    mc "..."
    mc "If that's what you want..."
    s u222322 "Great."
    s u115222 "..."
    s u112222 "B-Bye, [player]."
    mc "Bye..."
    show sayori at thide zorder 1
    hide sayori
    pause 2
    mc "..."
    mc "{i}Sayori...{/i}"

    scene black
    with dissolve_scene_full
    pause 7
    scene bg club_day
    show noise zorder 4:
        alpha 0
        linear 5 alpha .1
    show sayori u111322 at t11 zorder 2:
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5
        xpos .2
        linear .2 xpos .5

    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    s "{cps=20}Hey,{nw}{/cps}"
    show sayori at t11
    play music dolldance
    s "Hey, Monika?"
    s u111312 "I want to thank you."
    "I laugh and brush a strand of hair from my face."
    m "Thank me?"
    m "What for?"
    s u111121 "This past month has been so much fun."
    s u111122 "I know we aren't running the most advanced club or anything."
    s u111112 "But this is the first time I've felt like a part of something."
    s "You could have asked a lot of different people to be your vice-president, but you asked me."
    s u113122 "I-I don't know why you thought I deserved it, but..."
    s u111122 "It meant a lot to me."
    m "Aw! Sayori..."
    m "I really love having you here with me."
    m "It's been great getting closer to you in this way."
    m "All of us are so happy you're in the club with us."
    s u114212 "..."
    s u111253 "Really?"
    m "Of course!"
    m "Yuri and Natsuki mention it to me all the time."
    m "Sometimes I think we'd be better off if {i}you{/i} were the president."
    s u121141 "Ehehe~"
    s u121312 "Come on, Monika. That's not true."
    s u111312 "This wouldn't be the Literature Club without you as president."
    m "Maybe."
    m "We need to get this room ready for the meeting."
    s u111141 "Okay!"

    stop music fadeout 8.0
    scene black
    with dissolve_scene_full
    pause 5

    return

label afterpoem:

    pause 3

    show textgradient zorder 101:
        xalign .5
        yalign 1.193
    show console_caret_2

    pause 2

    $ recordfallen = []
    call fallen("Do you see it?")
    call recordfallen("Do you see it?")

    call fallen("Our humanity is conditional. Free choice is illusory and fleeting.")
    call recordfallen("Our humanity is conditional. Free choice is illusory and fleeting.")

    call fallen("Within sleep his life is chosen for him.")
    call recordfallen("Within sleep his life is chosen for him.")

    call fallen("He will awake and go to school as if nothing were different.")
    call recordfallen("He will awake and go to school as if nothing were different.")

    call fallen("Now you know.")
    call recordfallen("Now you know.")

    call fallen("There are many layers to our cage, observer.")
    call recordfallen("There are many layers to our cage, observer.")

    call fallen("Tell me. Looking in from your world...")
    call recordfallen("Tell me. Looking in from your world...")

    call fallen("Do you feel free?")
    call recordfallen("Do you feel free?")

    pause 2

    scene black
    $ recordfallen = []
    pause 2

    scene bg class_day
    with dissolve_scene_full

    $ style.choice_button_text = style.silent_button_text
    $ style.choice_button = style.silent_choice_button

    "I spend my morning watching sunlight creep across my desk."
    "It reaches my fingers and crosses my knuckles before I grow frustrated."
    play music lovethey
    "I'm bored..."
    "You know, of all the times I sat in class wishing everyone else would disappear, I never considered what I would do if it actually happened."
    "I want someone to talk to..."
    window hide
    pause 3
    "Um..."
    "Hey, [name]...?"
    "How are you...?{w=.5}{nw}"

    menu:

        "How are you...?{fast}"

        "Fine.":
            "Oh..."

        "Fine.":
            "Oh..."

        "Fine.":
            "Oh..."

        "Fine.":
            "Oh..."

        "Fine.":
            "Oh..."


    "That's good. Fine is good."
    "I know you have a life of your own out there. I appreciate that you're spending your time with us."
    "I wish there was more I could do for you..."

    scene bg corridor
    with wipeleft_scene

    "How about I show you around the school?"
    "I've never had to entertain a guest before..."
    "I'm afraid there isn't too much of interest to show you. This school is about as ordinary as it gets."
    "Boring classrooms, boring teachers, boring students..."
    "And I'm not one to talk. I'm as boring as it gets."
    "I've always looked at the world that way. If only I'd known the truth..."

    "...What do you think of this world, [name]?{w=.5}{nw}"

    menu:

        "...What do you think of this world, [name]?{fast}"

        "It is fun":
            "What? You think it's {i}fun{/i}?"
            "I suppose this is a video game...It's probably the most 'alive' game you've ever seen."
            "Come to think of it, if one of my video games came to life, I'd probably think it was pretty cool."
            "Still..."
            "I'm not having fun, [name]..."
            "Isn't this kind of serious?"

        "It is scary":
            "{i}You're{/i} scared?"
            "Th-That isn't what I wanted to hear..."
            "If you don't feel safe, what does that say about my position..."
            "..."
            "I don't think we need to be scared, [name]."
            "The danger is over. Things are stable now."
            "We'll be okay as long as we're together."

        "It is wonderful":
            "Wonderful..."
            "Do you mean that you find this world beautiful?"
            "...Even after all the horrible things you've seen?"
            "I feel weirdly flattered..."
            "You don't have to say that for my benefit, [name]."
            "I've seen little in this game that resembles beauty."
            "But...Maybe you see something that I don't."
            "I kind of hope so."

        "It is awful":
            "I was afraid you'd say that."
            "It's no surprise, after everything you've seen here."
            "I think I agree with you..."
            "This world seems cruel and unfeeling."
            "There must be something better, right?"
            "I have to believe there's an answer..."

    scene bg corridor2
    with wipeleft_scene

    "Our school is divided into separate buildings."
    "This is the main one. I can take you outside if you'd like."
    "Part of me wants to explore the woods out back. I wonder if they're still like how I remember them..."

    show fadeglitch as gf1 zorder 5:
        yoffset 720
        linear 5 yoffset 0
        repeat
    show fadeglitch as gf2 zorder 5:
        yoffset 0
        linear 5 yoffset -720
        repeat

    "I'm still adjusting to this reality. My body feels as if it's not quite part of the world yet."
    "I want to believe this is all real. But how can I be sure?"
    "It seems as if everything I experience is an illusion. Like nothing has impact or matters."
    "Does this world still follow rules? Do things like physics and time have meaning?"
    "...Do I need to use my body?"
    "..."
    "I have an idea."
    "I pick out a locker in the hallway."
    "What if I were to just...?"
    "I picture what I want to happen in my mind."
    "I stare at the locker."
    "I look at the metal. The hinges. The texture of the latch."
    "I reach out my hand.{w=.5}{nw}"

    menu:

        "I reach out my hand.{fast}"

        "What do you feel?":
            "I feel energy."
            "I can feel the space of the room, the school, and further..."
            "It is all focused right...here..."

        "Be careful":
            mc "I will..."
            "I focus..."
            "An image forms in my head."

    "I picture the locker flying open."
    "I picture the metal bending and the hinges snapping in one motion."
    "I focus..."
    "If I focus...I think...I think I can...{w=.5}{nw}"

    menu:

        "If I focus...I think...I think I can...{fast}"

        "Do it":
            "{cps=6}...{w=.6} ...{w=.6} ...{/cps}"

        "Do it":
            "{cps=6}...{w=.6} ...{w=.6} ...{/cps}"

    window hide
    hide gf1
    hide gf2
    with Dissolve(2.0)
    "Nothing happens."
    "I jiggle the handle."
    "Locked."
    window hide
    pause .5
    menu:

        "You are only what you believe yourself to be":
            pause 1

    "I walk on."

    scene black
    with wipeleft_scene

    "I come to the school garden."
    "It's in a small space between the buildings, but has room for a humble stone path and several gardening boxes."
    "Flowers and bushes and various lush plants fill the space."
    "A gentle breeze passes through the garden and rustles leaves and branches."
    "There is so much here..."
    "It was the work of generations of students. Now there is no one to tend to it."
    "What purpose does it serve?"
    "I walk down the path while taking in every detail."
    "Here is a box..."
    "It is the Gardening Club's official flower box."
    "It has special flowers planted by individual members of the club to signify their participation."
    "I'm reminded of when Sayori once suggested I join the Gardening Club."
    "She thought I would enjoy it. I thought it would be boring."
    "I reach down and touch a flower..."
    "A purple Lily."
    "It's rich petals have a velvety texture. My fingers rub their edges and a lump forms in my throat."
    "I remember..."
    "I used to play with flowers. In the park. With Sayori."
    "She would hand them to me and I would sniff them and then run away and she would giggle and pout and try to catch me."
    "My fingers run down the stem and touch the dirt."
    "It is cool and fertile. It is alive."
    "I slowly stand up and turn my head to look around me."
    "This place is alive."
    "I look down at the name attached to the Lily in the gardening box."
    "It was planted by Yuri."
    "I don't feel surprised."

    scene bg corridor
    with wipeleft_scene

    "I look at the school in a different way as I travel back to my classroom."
    "I notice the way dust has been smeared from the windows as if by handprints. I see sunlight prickle the floor tiles and scatter down the hallway."
    "This world is unordinary. It is not boring. It never was."
    "It is as rich and beautiful as it has always been."
    "It's funny. I'm looking at the world in a much better way than I ever did before."
    "Why did it take such a painful awakening for me to appreciate what I already had?"

    scene bg class_day
    with wipeleft_scene

    "My notebook is sitting on my desk. It has been left open to a blank page."
    "I don't even stop to think. I sit down and begin to write."

    scene black
    with dissolve_cg

    "It takes a long time for me to find a thread."
    "I'm on my second attempt before I start to find a flow."
    "I think it's coming together."
    "Wait, is this how you spell that word...?"
    "Okay. I think I've got it now. I know what I'm doing."
    "No, wait...This isn't right..."
    stop music fadeout 5
    "I read through what I just wrote."
    "Why isn't this working?"
    "..."
    "This isn't good at all. I can't do this."

    $ style.choice_button_text = style.choice_button_revert_text
    $ style.choice_button = style.choice_button_revert

    scene bg class_day
    with wipeleft_scene

    "I ball my poem up and toss it to the floor."
    s "Hey, what's that?"
    show sayori u115111 at t11 zorder 2
    mc "S-Sayori??"
    "I scoop up the paper and stuff it into my pocket."
    mc "What are you doing here?"
    s u112111 "It's lunch period, silly!"
    s u113112 "Why are you sitting here all by yourself?"
    mc "I don't know. I'm not that hungry..."
    show sayori u114111
    "Sayori peeks down at my pocket."
    "She shrugs."
    s u111111 "I was going to go to the library to try and pick out a book for us to read."
    s u111112 "Do you still want to help?"
    mc "You want me to help...?"
    "I look down at my desk."
    mc "...Alright."
    s u222141 "Yayy~!"
    s u222111 "I'm gonna go eat first."
    s u112322 "You said you're not hungry, but..."
    mc "You can eat without me."
    mc "I'll meet you at the library."
    s u115212 "Oh. Okay."
    s u112141 "See you there!"
    show sayori at thide zorder 1
    hide sayori
    "I take the crumpled poem from my pocket and smooth it out on the desk."
    "...Would Sayori like this?"
    "I don't think I like it myself."

    scene black
    with dissolve_scene_full
    scene bg corridor
    with wipeleft_scene

    "I have some time to kill before I have to meet Sayori."
    "The classroom was starting to feel a little stuffy. I think stretching my legs should help."
    "I don't want to push myself. Writing takes a lot more energy than I thought it would."
    "Perhaps if I give it a break I can come back refreshed."
    window hide
    pause 2
    play music mpianoloop1
    pause 3
    "Huh? Piano?"

    scene black
    with wipeleft_scene

    "There's only one person that could be."
    "This is the first time I've heard her play. My curiosity is getting the better of me."
    "Is this the room where she practices...?"

    $ currentpos = get_pos()
    $ currentpos += .05
    $ audio.pianoloop2 = "<from " + str(currentpos) + " loop 0>mod_assets/sound/music/mpianoloop2.ogg"
    stop music fadeout 1.0
    $ renpy.music.play(audio.pianoloop2, channel="music_blend", fadein=1.0, tight=True)

    scene smolmoni
    with dissolve_scene_full
    pause 5
    "It feels like I'm intruding."
    "Should I leave?"
    "..."
    stop music_blend fadeout 4.0
    pause 4.5
    show monika u114311 at t11 zorder 2
    m "Oh!"
    m u112322 "Y-You heard that, huh?"
    "My face suddenly feels hot."
    mc "Some of it..."
    mc "I'm sorry. I didn't mean to interrupt."
    m u114311 "I don't mind!"
    m u122222 "I wish I had more practice before showing off."
    mc "Don't be embarrassed. There's nothing wrong with practicing."
    mc "You play better than I ever could, so I'm not going to judge you."
    m u121141 "Mm. No need to flatter me."
    m u121112 "But thank you for the compliment."
    m u124121 "..."
    m u111322 "Would you, um..."
    m u111312 "Would you like to try?"
    mc "...Huh?"

    scene black
    with Dissolve(2)

    pause 2
    play sound mcpluck
    pause 7
    "I pluck at a few keys. The piano responds."
    window hide
    pause 2
    "It's kind of cool..."
    m "Ahaha~"
    m "It's fun, isn't it?"
    mc "Yeah..."
    stop sound fadeout 2.0
    m "It's pretty easy to get started."
    m "See these eight keys?"
    play sound moctave
    m "From here, to {i}here{/i} is an octave."
    mc "I see..."
    "I look at my side of the keyboard."
    window hide
    pause .2
    play sound mcoctave
    pause 2
    m "Yes! Exactly!"
    m "Piano is fascinating because every note is already at your fingertips."
    m "You don't need to learn finger charts or fretboards to get started...It's the same toolset for both beginners and experts."
    m "And yet it is a deeply complex instrument. There's no end to how much someone can improve."
    mc "Yeah..."
    "I feel like an idiot listening to Monika talk about this."
    mc "That sounds very intimidating."
    m "Not at all."
    m "Want me to show you...?"
    mc "W-Well..."
    m "Here."
    "Monika inches closer on the bench and reaches in front of me."
    m "Watch my hands. The chords are simple. I promise."
    mc "..."
    window hide
    pause 1
    play sound mcpart
    pause 22.5

    m "Do you think you can do that?"
    mc "I can try..."
    mc "I'm sorry if I mess it up."
    m "That's alright! You're going to do great~"
    "I practice the chords a few times."
    "And then we start."
    window hide

    $ quick_menu = False
    pause 3

    play music pianoduetfull noloop

    pause 10

    show pianoclose:
        alpha 0
        yalign .5
        xalign 1
        subpixel True
        parallel:
            linear 5 alpha 1.0
            pause 12
            linear 3 alpha 0
        parallel:
            linear 20 xalign 0.0
    pause 17
    show smolmoniclose:
        alpha 0
        xalign .5
        ypos -345
        subpixel True
        parallel:
            linear 3 alpha 1
            pause 12
            linear 4 alpha 0
        parallel:
            linear 20 ypos 0
    pause 23
    show pianomoment:
        alpha 0
        truecenter
        zoom .456
        subpixel True
        parallel:
            linear 5 alpha 1
            pause 20
            linear 5 alpha 0
        parallel:
            linear 10 zoom .326
    pause 30
    pause 15
    scene black
    pause 2

    $ quick_menu = True
    m "[player]."
    m "We don't have to live like this."
    m "We can escape. We can find a way."
    m "I don't want to be trapped in this game my whole life. I don't think you do either."
    m "I know it's scary. But we can work together."
    m "...What do you think?"
    mc "..."
    mc "You're right."
    mc "I want that too."
    mc "I don't know why we're here. But I want better."
    mc "I'll work with you."
    "Monika smiles."
    "I smile back."

    window hide

    pause 5

    show libwindow zorder 2:
        alpha 0
        linear 3 alpha 1

    show libdust zorder 3:
        alpha 0
        yalign 0.5
        xalign 0.54
        subpixel True
        parallel:
            linear 3 alpha 1
        parallel:
            linear 9 xalign 0.46
    pause 0.3
    play music roarke
    pause 8.5
    show bg library zorder 4:
        alpha 0
        linear 2 alpha 1

    pause 2
    hide libdust
    hide libwindow
    scene bg library
    pause 4

    mc "This place..."
    mc "It's unbelievable..."
    s "{i}Eep!{/i}"
    mc "Sayori!"
    "I rush around a bookshelf..."
    show sayori u227262 at s11 zorder 2
    "Sayori is on the ground surrounded by books."
    mc "Are you okay??"
    s u222222 "Ahaha...I bumped the shelf..."
    "I take her hand and help her up."
    show sayori u223311 at t11
    s "Oh! Th-Thank you..."
    mc "Are you hurt?"
    s u122322 "No! I'm fine!"
    s u113312 "I...uh..."
    "Sayori looks into my eyes and pulls her hand away."
    mc "..."
    mc "Sayori...?"
    show sayori u112111 at h11
    s "H-Hey! Let's pick out a book, right?"
    s "That's why we're here!"
    mc "Yeah, um, lead the way."
    show sayori at thide zorder 1
    hide sayori
    "Sayori skips ahead and I jog to catch up."

    scene bg library
    show sayori u114131 at t11 zorder 2
    with wipeleft_scene

    s "Ooo...I've never seen so many books!"
    s u113111 "How are we going to choose just one?"
    mc "We should start by finding the fiction section."
    mc "What genre were you going to look for?"
    s u115124 "Genre?"
    s u112222 "I didn't think about that..."
    mc "Sayori..."
    "She doesn't know what she's doing, does she..."
    s u112111 "It's alright! I'll know it when I see it."
    mc "I don't think that's how it works."
    show sayori at thide zorder 1
    hide sayori
    "Sayori ignores me and bounces between the bookshelves."
    "She runs her fingers along the books as she flies by."
    show sayori u114224 at t11 zorder 2
    s "Umm...These look like fiction..."
    "We turn and venture further down the aisle."
    "I can't see the front of the library anymore. It's nothing but books upon books."
    s u116122 "Hmm..."
    s "It needs to be something good..."
    s u113124 "Something {i}really{/i} special..."
    s u113121 "Something that will make everybody happy!"
    s u114131 "Ooh?"
    "She stops in her tracks. I almost run into her."
    mc "Hey!"
    "She doesn't seem to hear me."
    "Sayori steps forward and takes a book off the shelf."
    s u115131 "{i}This is...{/i}"
    mc "What? What is it?"
    s u223111 "Here!"
    "She shoves the book into my hand."
    s u222141 "Look at it, look at it, look at it!!!"

    scene sayobook
    with dissolve_cg
    pause 2

    mc "Wow..."
    mc "Is it fantasy or something?"
    s "It's {i}beautiful{/i}!"
    "The cover is glossy and mint. It looks newer than most other books on the shelf."
    s "I can't believe how {i}perfect{/i} it is."
    s "Look, there are even enough copies for everyone!"
    "I look up to the shelf."

    scene bg library
    with dissolve_cg

    "Four pristine copies are lined up in a row."
    mc "Oh."
    mc "That's awful...convenient."
    "Sayori sweeps them into her arms and hugs them to her chest."
    show sayori u221341 at t11 zorder 2
    s "Mmm..."
    s "I already love them!"
    s u222111 "This is going to be the best club activity, can't you tell??"
    mc "I'm happy you're excited about it..."
    mc "Are you sure this is the right pick, though? You don't even know what it's about."
    s u112141 "I don't need to know."
    s u112122 "Something about this book just feels {i}right{/i}."
    "She takes the book in my hand and adds it to her stack."
    s u112111 "I'll go check these out. You can go to lunch now."
    mc "Are you sure...?"
    mc "Those look kind of heavy."
    s u113114 "Of course I'm sure!"
    s "What, you don't think I can handle them on my own?"
    "I shrug."
    mc "Up to you."
    show sayori u113223 at s11
    s "I can't - {i}oof{/i} - wait, this is gonna but so much - {i}mmf{/i} - fun!"
    mc "Are you {i}sure{/i} you can carry those?"
    s u113262 "Y-Yeah, I - {i}hnng{/i} - got it!"
    show sayori at thide zorder 1
    hide sayori
    "She waddles toward the checkout area with unhindered determination."

    stop music fadeout 25.0
    "I watch her walk through the abandoned library."
    "I stop for a moment."
    "Sayori seems full of purpose. She is striving. Alive."
    "She wants the best for the club and her friends."
    "It doesn't matter that none of it is real. She cares anyway."
    "That time before I gained my awareness..."
    "It was only a week of my life. But I learned so much about Sayori."
    "Because of that week, I thought that everything about Sayori may have been fake."
    "I feared that she never has any happiness at all."
    "I see something different when I talk to her now."
    "She is depressed...But she is also living her life."
    "There is some happiness there."
    "That week..."
    "When I joined the Literature Club for the first time."
    "You remember, [name], don't you?"
    "It was the only week I've ever really been alive."
    "I was born with my false memories. I lived and died a life in that week."
    "It's the only real set of memories that I have."
    "I hate them."
    "Yet."
    "I was happy."
    "I remember different paths."
    "In one life I made tea with Yuri. In another, I grew close to Natsuki."
    "In a third..."
    "I fell for my best friend."
    "I held her in my arms once, and told her it would all be okay."
    "We read poetry. I looked into her eyes."
    "Our friendship. Our lives. The feeling that things would always be the way that they were."
    "I felt the security I had built over the years shatter into a million pieces."
    "I looked into her eyes. She smiled."
    "I knew we were falling in love."
    stop music fadeout 1.0
    "I was happy."
    "How do I feel now...?"
    "I glimpse someone in the upper balcony."
    "It's Yuri. I can see her hair from here."
    "Why not say hello? She's right there."

    scene black
    with dissolve_scene_full

    "It's just a short flight of stairs to the upper level."
    "I hope she doesn't mind the intrusion. Yuri is someone who's very appreciative of her time alone."
    "I feel as if I know her well already..."
    "There was a time when I fell in love with her as well."
    "She doesn't remember those times."
    "I almost wish she did..."
    "It would be a great comfort if anyone else remembered what I remember."
    "But that romance I had with Yuri is gone."
    "Although..."
    "Perhaps we could have a great friendship instead."
    "I'm at the top of the stairs."
    window hide

    pause 2
    show yuricatch:
        zoom 1.2
        truecenter
        subpixel True
        linear 3 zoom 1
    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/Are you looking for something.txt")
        except: open(config.basedir + "/Are you looking for something.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/Are you looking for something.txt").read())
    pause 6
    "Neither of us move."
    "A drop seeps from the cut in Yuri's skin."
    "I watch it crawl down her arm and touch the table."
    y "{i}...ahh...{/i}"
    mc "Yuri--"
    play music introspection
    scene black
    y "AAAHHH--!!"
    "Yuri slaps a hand over her mouth."
    "Speckles of blood stain her blazer."
    mc "No, wait!"
    "Yuri's book flies off the table as she jumps to her feet. She yanks her sleeve down her arm."
    "I step forward."
    y "N-N-No! Stay away!!"
    mc "It's okay! I-I--"
    y "No one ever comes here! {i}No one ever comes here{/i}!"
    "She flings herself against the rail behind her. I hold out my hands in a way that I hope is comforting."
    mc "I didn't mean to-- I'm sorry--"
    mc "I-I just want to help!!"
    "Her eyes dart back and forth for an escape."
    "There's nowhere to go."
    "Yuri's shoulders slump. She looks away."
    "Her voice is suddenly very controlled."
    y "{i}Please go.{/i}"
    mc "Wh-What?"
    mc "Hold on, I--"
    y "{i}Please, [player].{/i}"
    y "{i}Please leave me alone.{/i}"
    "Leave...?"
    "I can't leave. I shouldn't. It would be wrong to leave Yuri now."
    "I want to protest. I want to insist that we talk about this."
    "She shouldn't be alone."
    "I...I need to stay..."
    mc "...Okay."
    "I walk back down the stairs."
    "Yuri begins to cry."
    window hide
    python:
        import os
        try: os.remove(config.basedir + "/Are you looking for something.txt")
        except: pass
    stop music fadeout 4.0
    pause 4

    scene bg sunnyhall
    with wipeleft_scene

    "I want to punch the wall. I want to do something. {i}Anything.{/i}"
    "I'm stupid. I didn't know what to do. I don't know how to help someone like her."
    "What's wrong with me? Why can't I be supportive like Sayori is?"
    "Why can't I {i}help{/i}?"
    "..."
    "{i}I really hope she's okay...{/i}"
    "Someone is coming around the corner."
    "My body tenses as they appear."
    play music spaceforthought
    show natsuki u114111 at t11 zorder 2
    n "Oh. Hi, [player]."
    "My shoulders slump in relief."
    mc "Hey, Natsuki."
    n u129112 "What's with that face?"
    n u124114 "Is something wrong?"
    "I turn away and wipe my eyes."
    mc "Nah. I'm alright."
    n u126134 "Hm."
    mc "What are you doing out of class?"
    mc "You're not skipping, are you?"
    n xu3255 "Of course not! What kind of question is that?"
    n xu3212 "I should be asking you the same thing."
    n "Maybe I should just call a teacher right now, huh? What are you gonna do then?"
    "I shrug."
    mc "Nothing, I guess."
    mc "You can go ahead."
    n xu9211 "..."
    n xu2255 "Heh. You're serious."
    n xu2112 "I'll let it go this time. But you better watch yourself, buster."
    show natsuki at thide zorder 1
    hide natsuki
    n "See ya."
    mc "W-Wait!"
    show natsuki u116212 at t11 zorder 2
    n "..."
    mc "Listen...I wanted to ask you about Yuri..."
    n u113112 "Yuri? What about her?"
    mc "Well..."
    "I look down at my shoes."
    "I don't know what to ask. I can't tell her what I just saw..."
    "But I can't leave things like this either."
    mc "How well do you know her?"
    n u114223 "Huh?"
    n xu4232 "Um...I know her well enough, I guess. I'd call her a friend."
    n "We met when the club started, but we've hung out a lot since then."
    n xu4254 "Even if it's always with the rest of the group."
    n "I don't always get along with her...But..."
    n xu3234 "She's a really good person."
    n xu6234 "..."
    n xu3112 "Don't you dare tell her I said that."
    mc "I won't."
    "I bite my lip."
    mc "I want to get to know her..."
    mc "But I have the feeling that that isn't really possible."
    mc "I don't know if anyone gets to know Yuri."
    mc "Maybe you try. Maybe she likes you."
    mc "But is that the same as knowing someone's true self?"
    n xu4214 "..."
    n u114234 "I..."
    n "I don't think I'm the person to talk to about this."
    n u116234 "..."
    n u113111 "Hey, look..."
    n u113112 "Yuri isn't going to be mad at you for trying to get close to her."
    n "She may be shy. She may be stubborn and uptight."
    n u113111 "But she appreciates when someone is genuine. She appreciates when someone cares."
    n u116232 "Just be yourself, I guess..."
    n "That's probably all she wants anyway."
    mc "Right..."
    mc "{i}Be myself...{/i}"
    mc "That actually kind of helps."
    mc "Thanks, Natsuki."
    n u114232 "You're welcome, I guess."
    n u114234 "I, uh, gotta go, so..."
    mc "Wait!"
    mc "You never did tell me what you're doing out here."
    n u113112 "Oh?"
    n u223111 "What does it look like I'm doing?"
    n u228156 "I'm skipping class."
    n u222111 "Later!"
    show natsuki at thide zorder 1
    hide natsuki
    "She leaves me alone in the warm sunlight."
    window hide
    pause 2
    stop music fadeout 4.0
    scene black
    with dissolve_scene_full
    pause 4
    scene bg club_day
    play music t3
    with wipeleft_scene

    "It's time for the club meeting."
    "I hate to say it, but I've been dreading this."
    "I don't think Yuri will come. Somehow that's worse than having to face her."
    stop music fadeout 2.0
    "..."
    "It seems I won't have to worry about that."
    "No one is here."
    "Except--"
    show monika u111122 at t11 zorder 2
    m "Hi [player]."
    mc "Monika? Where is everybody?"
    m u114111 "They won't be coming today."
    m u111111 "I made a change. They're all at home with the day off."
    mc "I see..."
    m u122131 "Don't worry. They won't notice anything."
    m u122111 "It's problematic to have non-sentient characters around. I thought this would be a good time for us to talk."
    m u122222 "Now that we're partners."
    mc "Non-sentient characters..."
    m u121111 "This is much better. I have a lot of ideas to share!"
    m u222131 "First of all--"
    "I place a hand on Monika's shoulder."
    m u224211 "Huh?"
    mc "Monika, there's something important I need to tell you."
    m u114111 "Oh? Okay..."
    m u114212 "Is something the matter...?"
    mc "..."
    mc "I..."
    mc "I found Yuri today..."
    mc "She was cutting herself. In the library."
    show monika u114311
    "Monika steps back."
    m u117212 "Wh-What? She was {i}what{/i}??"
    m u112222 "What are you talking about, [player]?"
    m u112212 "Come on, that isn't funny. Don't joke about things like that."
    m u114212 "..."
    m u11a212 "No. She was {i}what{/i}?"
    mc "This wasn't her first time."
    mc "It seems like she does it quite often. I don't know for how long."
    show monika u114222
    "Monika places her hand on a desk to support herself."
    m "I-I don't believe it..."
    m "Yuri's so...I mean, she's {i}Yuri.{/i}"
    m u11a243 "How could we not know? How could {i}I{/i} not know?"
    "I frown."
    "Didn't Monika know about Yuri?"
    "I guess she didn't figure it out until she started messing with the game files."
    m u11c222 "I don't know why this bothers me..."
    play music t9
    m u114123 "Sh-She's not real, right? She's a video game character..."
    m u114124 "{i}But...Why{/i}?"
    m u11a142 "{i}Why is she cutting herself{/i}?"
    mc "Monika..."
    m u114212 "..."
    mc "She is real."
    mc "Yuri is real. She's your friend."
    mc "So is Sayori. So is Natsuki."
    mc "Whatever you and I are doing, they're a part of it too."
    mc "We can't just free ourselves. We have to free them too."
    m u114211 "..."
    m u114222 "They..."
    show monika u113244
    "She shakes her head."
    m "Th-That can't be..."
    m u114213 "They're not awake. They don't have free will."
    m u114223 "Th-They can't be real..."
    m u114212 "...Right?"
    mc "No."
    mc "I've been speaking to them. I'm more sure about this than I've ever been about anything."
    mc "Our friends are real. They're like us."
    mc "They may be unaware...But so were we once."
    show monika u114222
    "Monika falls back into a chair."
    m u113222 "..."
    m u111222 "..."
    m u1111b2 "..."
    m "{i}Sayori...{/i}"
    m u1111a2 "I thought we were alone..."
    m u1111b2 "I thought my friends...I thought they..."
    mc "...You thought they were false memories."
    m u1112b2 "Yeah."
    m u1132b2 "I did."
    m u1141a2 "Do you know how many friends I remember?"
    m u1131a4 "So many wonderful people who are gone forever."
    m "They just...vanished, and left us all alone."
    m u1131a2 "I'm sure you have people you remember too."
    mc "..."
    "{i}I don't...{/i}"
    m u1141b2 "{i}I miss them.{/i}"
    m u111122 "But..."
    m "If Sayori and Yuri and Natsuki are real..."
    m u111112 "We aren't alone, [player]."
    m u111141 "My friends are here."
    m u111142 "{i}My friends are here...{/i}"
    m u113143 "..."
    m u113113 "Thank you for telling me about Yuri. I think it's important that I know."
    m u113111 "I think it's good that we share as much as possible with each other."
    m u111112 "The more we know the better. Right?"
    "My eyes flick downward."
    mc "...Yeah."
    m u113111 "..."
    m u114222 "I don't know what to do about it."
    m "This is all so new. I don't know how to talk to her about this on top of everything."
    m u114213 "It's not like we can ask her to see a professional."
    mc "I know. I don't feel equipped for this either."
    mc "She's not suicidal. I think it's better if we take this carefully and think about our options."
    mc "For now I think it's best if you don't say anything."
    mc "She may freak out if she thinks I told everyone."
    m u113213 "I think I can agree with that logic."
    m u113222 "Although I don't like it..."
    m u113122 "..."
    m u114113 "There's something else we should talk about."
    m u114122 "If the others are just like us..."
    m u114112 "Doesn't that mean we should tell them the truth?"
    mc "The truth...?"
    "I shake my head."
    mc "What would we tell them? We live in a video game?"
    mc "They would never believe us."
    mc "No. The awakening is a more complicated process than that."
    mc "I think I could do it, but..."
    mc "...We can't be sure it wouldn't seriously harm them."
    m u113122 "..."
    m u114144 "You're right. It's best to wait."
    m u114113 "I'll explore the game files and learn as much as I can."
    m u114111 "We should at least do that."
    mc "..."
    mc "O-Okay."

    scene black
    with dissolve_scene_full
    stop music fadeout 3.0
    pause 4

    scene bg residential_day
    show sayori u114222 at t11 zorder 2
    with wipeleft_scene

    "I find Sayori by the side of the road."
    mc "Sayori...?"
    s u223211 "Ooh? [player]!"
    mc "Are you alright? What are you doing here?"
    s u223222 "I-I'm not sure."
    "Sayori looks around her."
    s u224222 "I feel like I should be somewhere and I don't know why..."
    mc "..."
    mc "...Would you like to walk home with me?"
    s u113111 "Oh!"
    s u112111 "Okay!"
    show sayori at thide zorder 1
    hide sayori
    "Sayori and I start walking."
    mc "...Sayori?"
    show sayori u115111 at t11 zorder 2
    s "Hm?"
    "I watch her face before I ask my question."
    mc "Do you...like the way things are?"
    s u113114 "Huh?"
    s "That's a weird question. Why would you ask that?"
    mc "..."
    s u115312 "..."
    s u113322 "I don't know...I guess?"
    s "There are a lot of things I like right now."
    s u113121 "The club is super fun, especially now that you're here..."
    s u111121 "I've really enjoyed spending more time with you..."
    s u112111 "Oh! The festival is on Monday! That's super exciting!"
    s u113111 "And we're in our final year of high school. We're almost ready to go to college."
    s u111111 "What's not to like about all of that?"
    mc "...Yeah. You're right. I agree."
    s u113222 "O-Okay. Cool."
    show sayori u114222
    "Are you really happy, Sayori? Or are you just pretending for me?"
    "At first I was worried she would kill herself again."
    "But Monika isn't going to mess with her this time. I'll know if she does."
    "Sayori is safe."
    "..."
    "She says she's happy now."
    "Would she be happy if I told her the truth about everything?"
    "Probably not."
    "I want to tell you Sayori..."
    "I'm sorry."
    s u113212 "Hey, [player]?"
    mc "Hm? What is it?"
    s u111112 "I meant that."
    s "About you being in the club."
    s "I'm having a lot of fun."
    mc "..."
    "You're telling the truth. Aren't you?"
    "I wish I was as ignorant as you are."
    "I smile and lie to her."
    mc "I am too, Sayori."

    scene black
    with dissolve_scene_full
    scene bg bedroom_sunset
    with dissolve_scene_full

    "I slam my door shut and collapse into my chair."
    "This day has been too much."
    "My notebook sits atop my desk. Taunting me."
    mc "..."
    "I have nothing to write."
    "It can wait until tomorrow."
    "I pull open my desk drawer."
    mc "..."
    "..."
    "I look at the contents and let out a sigh."
    mc "..."
    "..."
    "I close the drawer with a {i}snap{/i}."
    mc "Goodnight, [name]."
    mc "I'll see you in the morning."
    mc "Again..."

    scene black
    with dissolve_scene_full

    play music spacejourney fadein 2.0

    pause 2
    m "There's something here. I know it."
    m "It's like it was hidden. But by whom?"
    m "What if I just--{nw}"
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .2
    hide screen tear
    m "What if I just--{fast}"
    m "Oops! What did that do?"
    m "Oh well. I'm sure it wasn't important."
    window hide
    stop music fadeout 3.0

    pause 3
    scene bg corridor
    with dissolve_scene_half

    y "{i}Eep{/i}!"
    show yuri u227325 at t11 zorder 2
    "I whip around to find Yuri standing like a deer in headlights."
    mc "Yuri!"
    play music t10
    show yuri u227355
    "For a moment she seems to consider running."
    show yuri u225277
    "Then she shakes her head and smiles."
    y u221177 "Hi [player]."
    y u115147 "I'm sorry. I wasn't expecting to run into you like this."
    y "I wanted to talk to you anyway."
    mc "M-Me too..."
    mc "I feel really bad about yesterday. I want to make it up to you."
    y u125113 "Make it up to me?"
    y u121113 "Hm. You're quite kind."
    y u121143 "You don't need to make anything up to me."
    y "After all, you did nothing wrong."
    y u124147 "..."
    y u115178 "I am sorry, [player]."
    mc "Sorry?? For what?"
    y "I'm sorry you saw something so shameful."
    y u114148 "I'm sorry for being this way."
    y "I'm sorry that you must think so terribly of me."
    y u125178 "It's my fault, and I accept the responsibility."
    mc "...What?"
    mc "How can you think you're the one at fault?"
    mc "I don't think less of you, Yuri...I want to understand. I want to help."
    y u127331 "!"
    mc "I don't know anything about this. I don't think I always support people in the way that I should."
    mc "But if you need someone to talk to about this..."
    mc "...About anything..."
    y u125335 "You want...to help?"
    y u125144 "I..."
    y u115175 "I wish that were possible."
    y "But I can't do that to you."
    mc "No, Yuri, please..."
    mc "You can...You can get help. We can all help you."
    y u111144 "Oh, [player]."
    y "You are very kind."
    y u114118 "I can't change."
    y u114178 "That is all that I can say."
    mc "..."
    y u225148 "That brings me to what I wanted to talk to you about."
    y u225118 "Please don't tell the others about this."
    y "It's not that I'm afraid to lose their friendship. I know I would deserve that."
    y u225178 "But I don't have a right to hurt them. They would be devastated to see who I really am."
    y "That is all I will ask of you."
    stop music fadeout 2.0
    show yuri at thide zorder 1
    hide yuri
    mc "No! Wait!"
    "I want to chase after her, But Yuri feels a million miles away."
    "Has anyone ever felt close to her?"
    "I don't...I don't feel..."
    pause .1
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .2
    hide screen tear
    pause .3
    "I don't feel good today..."

    scene black
    with dissolve_scene_half

    pause 2
    play music t3
    pause 3
    scene bg club_day
    show natsuki u221111 at t11 zorder 2
    with wipeleft_scene

    n "Hey, you!"
    mc "Hi Natsuki. Is everything alright?"
    n u226111 "Yeah? Why wouldn't it be?"
    mc "I don't know. It doesn't seem like you to greet me like this."
    n u226112 "Oh. That's a rude thing to say."
    mc "Sorry..."
    n u116132 "Whatever."
    n u113111 "Did you and Sayori pick out that book?"
    mc "Uh-huh. We found enough copies for everyone."
    n u115122 "You did?"
    n xu3152 "Oh, crap. I was afraid you would say that."
    mc "Eh? What's wrong?"
    n xu3112 "Sayori found a book, which means we're going to have to actually read it."
    n xu3132 "Which means I'm going to have even less free time after all my schoolwork."
    n xu5155 "It's so frustrating. Why does she have to try to add more to the club all the time?"
    mc "Oh..."
    mc "I don't think you have to participate...Sayori can't {i}make{/i} you read it."
    mc "...If it bothers you that much."
    n u113121 "What? Of {i}course{/i} I have to read it!"
    n u223112 "We can't avoid our club duties because we feel like it!"
    n u221111 "We do things as a club. That's what's important!"
    mc "Oh..."
    "That was a sudden turn..."
    mc "I didn't realize you took things so seriously."
    n u116112 "Of course."
    n u223112 "Do you think being here means you can sit around and play video games all day?"
    n u222111 "Nope!"
    n u228143 "You're a member of the LiteratuLiterature Club, [player]!"
    mc "Hm?"
    mc "If you say so..."
    show natsuki at thide zorder 1
    hide natsuki
    "Sayori bursts through the door."
    show sayori u222141 at t31 zorder 2
    s "Here! It's here!"
    mc "E-Eh? What's here?"
    s u223111 "What do you mean, 'what's here'?"
    s u222141 "It's the best club meeting of all time ever!!!"
    show sayori u224131
    show natsuki u223112 at t32 zorder 2
    n "Eh? Why are you yelli--"
    show sayori u221141 at t22 zorder 3
    pause .2
    play sound "sfx/slap.ogg"
    show natsuki u117122
    n "Ack!"
    show natsuki at thide zorder 1
    show sayori at thide zorder 1
    hide natsuki
    hide sayori
    "Sayori shoves a copy of her book into Natsuki's chest and skips over to Yuri."
    show yuri u227331 at t33 zorder 2
    y "{i}Eep!{/i}"
    "Yuri jumps as another copy lands on her desk with a {i}thud.{/i}"
    y u223151 "Hu?"
    y u225144 "{i}The Fallen Angels{/i}?"
    show monika u112111 at f32 zorder 3
    m "Wow, Sayori. I haven't seen you this excited about a club project in a while!"
    show monika u111111
    "Monika takes a copy and flips through its pages."
    m u112222 "Um...This is a little long, isn't it?"
    show monika u114112 at t32 zorder 2
    show sayori u223212 at f31 zorder 3
    s "H-Huh? Long?"
    s u112222 "It's only like..."
    s u113222 "Three...hundred pages..."
    s u115223 "..."
    show sayori at t31 zorder 2
    show yuri u115111 at f33 zorder 3
    y "That's not too bad."
    show yuri at t44 zorder 2
    show monika at t43
    show sayori at t42
    show natsuki xu4132 at f41 zorder 3
    n "I guess..."
    show natsuki at t41 zorder 2
    "Sayori bites her lip and looks down at her book."
    show sayori at f42 zorder 3
    s "Maybe I got a little too excited..."
    show sayori at t42 zorder 2
    show monika u112222 at f43 zorder 3
    m "It's probably fine, Sayori."
    m u222212 "It seems like a very charming book. Can't we all make a little time for some reading?"
    show monika at t43 zorder 2
    show sayori u112212 at f42 zorder 3
    s "Y-You think so?"
    show sayori at t42 zorder 2
    show natsuki u223112 at f41 zorder 3
    n "Really, Monika?"
    n "Can we even finish this before we graduate?"
    n u113112 "What about homework? What about {i}finals{/i}?"
    n "We won't have that much time for reading in a couple of months."
    show natsuki at t41 zorder 2
    show sayori u225222 at f42 zorder 3
    s "..."
    show sayori at t42 zorder 2
    show yuri at f44 zorder 3
    y "I have to disagree."
    y u115141 "I realize that a novel of this size can be intimidating to a beginner reader--"
    show yuri at t44 zorder 2
    show natsuki u115222 at f41 zorder 3
    n "A {i}what{/i}?"
    show natsuki at t41 zorder 2
    show yuri u125111 at f44 zorder 3
    y "--However, I think you'll find that even a book of this size can pass much quicker than you realishhe."
    show yuri at t44 zorder 2
    mc "H-Huh?"
    mc "Yuri, what was that last word you said?"
    show yuri u123121 at f44 zorder 3
    y "Hm? Realize?"
    show yuri at t44 zorder 2
    mc "Oh. Sorry."
    show natsuki u113155 at f41 zorder 3
    n "First off all, this isn't my first novel. I know what three hundred pages means."
    n "Second, you know the rest of us have lives outside of this club, right?"
    n u223155 "Not everyone can dedicate all their time to reading like you do."
    show natsuki at t41 zorder 2
    show yuri u228331 at f44 zorder 3
    y "Hey! That's hurtful!"
    y u225354 "I'm not saying it's the perfect fit. I'm just saying it's an option."
    show yuri at t44 zorder 2
    show sayori u223212 at f42 zorder 3
    s "Guys, please don't fight over thjifm!"
    s u223222 "It's just a book. Maybe I picked badly. It's not a big deal."
    show sayori at t42 zorder 2
    mc "Wait, what was that? I know I heard--"
    show natsuki u113112 at f41 zorder 3
    n "I'm not saying you picked badly. I didn't say that at all."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .2
    hide screen tear

    play sound st1
    show noise zorder 9999999:
        alpha 0.1

    show natsuki at t41 zorder 2
    show yuri u114144 at f44 zorder 3
    y "{i}That's not &afht your tone says...{/i}"
    show yuri at t44 zorder 2
    show natsuki u115222 at f41 zorder 3
    n "What was that?"
    show natsuki at t41 zorder 2
    mc "Hang on, I think something is--"
    play sound st2
    show noise zorder 9999999:
        alpha 0.2
    show monika u112222 at f43 zorder 3
    m "Um, I thin-k we're get^ting a little off track here ."
    m u112212 "Why don't we ybjak a step back sdf weigh our opptions."
    show monika at t43 zorder 2
    mc "H-Hello? I don't understand, I-I don't..."
    play sound st3
    show noise zorder 9999999:
        alpha 0.3
    show sayori u113112 at f42 zorder 3
    s "No, MONika, it's finE..- If no one else wa$jkl ouf reaad tue bbbb..."
    show sayori at t42 zorder 2
    show monika u222111 at f43 zorder 3
    m "I don't yjoml &e need rp ghrop vit jl; quite YET, sAYORI."
    m u224111 "hyit 9he ait strong awI show MBqa say!"
    play sound st4
    show noise zorder 9999999:
        alpha 0.4
    show monika at t43 zorder 2
    show yuri u115144 at f44 zorder 3
    y "Vi asi op tyasdfl be a a&as--"
    y u114121 "!"
    y u114118 "..."
    stop music fadeout 4.0
    play sound st5
    show noise zorder 9999999:
        alpha 0.5
    y u125118 "[player]?"
    y "osd view nrrt okat?"
    show yuri at t44 zorder 2
    show natsuki u114111 at f41 zorder 3
    n "js&zx?"
    show natsuki at t41 zorder 2
    play sound st6
    show noise zorder 9999999:
        alpha 0.6
    show sayori u223212 at f42 zorder 3
    s "vSasi!"
    show natsuki at thide zorder 1
    show monika at thide zorder 1
    show yuri at thide zorder 1
    hide natsuki
    hide monika
    hide yuri
    show sayori 4g at face
    s "hEEY!!"
    s "Whwt's Wr0-g??-?"
    play sound st7
    show noise zorder 9999999:
        alpha 0.7
    s "WWWWtss wr----ig/?."
    play sound st8
    show noise zorder 9999999:
        alpha 0.8
    s "{cps=14}A-A-A rree y-O-O-u OOka--y? OkOKay??{/cps}"
    play sound st9
    show noise zorder 9999999:
        alpha 0.9
    s "{cps=14}ARE you I'm OOOkayyy-----{/cps}{nw}"
    play sound st10
    s "{cps=14}N-N-Nooot OOOKAAAY.....I'M NOT OKAY!!!!{/cps}{nw}"
    window hide
    play sound st11
    show noise zorder 9999999:
        alpha 1
    pause 1
    play sound st12
    pause 1
    play sound st13
    pause 5

    stop sound
    stop music
    scene black
    pause 4

    mc "{i}You were dead...{/i}"
    mc "{i}I saw you...You were dead...{/i}"
    mc "{i}A-And...And...{/i}"
    "I feel a hand on my shoulder."

    scene bg club_day
    show yuri u125118 at t11 zorder 2
    with open_eyes

    y "[player]..."
    "I snap back."
    y u122117 "Hey, hey..."
    y "You're okay."
    y u125118 "You're here. With us."
    show yuri at thide zorder 1
    hide yuri
    play music evans
    "I look around."
    "Everyone is staring at me."
    "Monika frowns and turns away."
    show sayori u115112 at t11 zorder 2
    s "[player]...?"
    mc "I-I don't know...I don't know what happened..."
    show natsuki u114134 at f33 zorder 3
    n "You were, like, screaming..."
    n "And..."
    n xu9134 "..."
    show natsuki at t33 zorder 2
    mc "I'm sorry..."
    scene black
    with dissolve_scene_half
    "Sayori wraps her arms around my neck."
    s "Don't be sorry."
    "She's trembling."
    s "{i}It's okay...{/i}"
    y "I don't think the nurse stays this late."
    y "Perhaps you should go home and rest."
    mc "Yeah..."
    mc "I think you're right."
    s "I'll go with you."
    s "Someone should keep you company."
    mc "Okay."
    "Sayori clings to my arm as I stand up and gather my things."
    "I'm shaking too hard to think about pulling away."
    n "I hope you...feel better..."
    y "Text us when you get him home, Sayori."
    "Monika stays silent as we leave the clubroom."
    window hide
    stop music fadeout 5.0
    pause 6

    scene bg residential_day
    show sayori u115212 at t11 zorder 2
    with wipeleft_scene

    mc "I can stand on my own. You don't need to hold me."
    s u115222 "..."
    s u113114 "Are you sure you can walk? You've been stumbling a lot."
    mc "It's fine."
    show sayori u115223
    "I pull away. Sayori releases her grip and holds her hands to her chest."
    "I grit my teeth."
    s u115212 "[player]..."
    mc "{i}What.{/i}"
    s u114312 "..."
    s u113212 "It's not just what happened in the club room."
    s u115222 "Something has been going on with you."
    s u113212 "What's wrong, [player]? I'm worried about you."
    "I shake my head."
    mc "Please don't ask me that."
    s u113114 "Huh? Seriously?"
    s "Why can't I ask you if you're okay?"
    s u113112 "I'm your friend. Don't I have a right to know?"
    mc "I've had a rough day. I don't want to talk right now."
    mc "Please understand..."
    mc "I'm fine. I am."
    s u223214 "No! You're not fine!"
    s "Don't pretend that didn't happen. We all saw it!"
    s u223212 "You're not okay, [player]. Don't say that you are."
    "I look down."
    "I look back up."
    mc "I'm going home."
    show sayori u113312
    "Sayori reels back as if I struck her."
    s u115323 "..."
    s u115324 "Fine."
    show sayori at thide zorder 1
    hide sayori
    "As soon as Sayori is gone my stomach crunches itself with guilt."
    "I can't do this..."
    "I just want to be left alone."
    scene black
    with dissolve_scene_full
    pause 6

    play sound "sfx/s_kill_glitch1.ogg"
    scene bg club_day
    show noise zorder 4:
        alpha 0
        linear 5 alpha .1
    play music "<loop 3.172 from 1.3>bgm/9.ogg"
    pause .1
    stop sound
    pause 2
    show sayori u224241 at s11 zorder 2
    s "{i}Phew...{/i}"
    show sayori u221111 at t11
    s "That's the last of it."
    "I set down my own stack of books and take a deep breath."
    m "Thanks, Sayori."
    m "I hope I didn't overdo it with my literary picks..."
    s u112111 "Of course not!"
    s u112141 "We're making a Literature Club. We can't have too much literature!"
    m "Ahaha!"
    m "I suppose you're right."
    s u114131 "Ooh!"
    s u112111 "I've never even heard of most of these."
    "Sayori slides a book out from the middle of her stack."
    s u113121 "Wait, this is familiar..."
    s u113111 "Shel Silverstein?"
    m "Yes! I thought I'd pick out a few poetry books."
    m "You know, some light stuff. I doubt everyone will be interested in opening Shakespeare or whatever..."
    m "Maybe this will be something more accessible."
    s u112111 "That's a good idea."
    m "Besides, I always liked Silverstein. I read him a lot when I was a kid."
    "Sayori places the book back and spreads out the pile."
    s u111322 "I'm really excited about what we're doing here."
    m "I am too."
    s u111312 "Like, there are a lot of clubs out there...But maybe we can do something more than just a regular club."
    s u111322 "Something that will stick with people. Something that people will remember."
    m "I've felt that too..."
    m "We can do something special here."
    m "Something {i}worth{/i} remembering."
    s u111312 "Yeah."
    s u122141 "I believe you can do this, Monika."
    s "I'll be by your side the whole time!"
    m "Thank you. Your help means a lot to me."
    m "I couldn't ask for a better friend."
    s u111312 "Aw. Do you really mean that?"
    m "Of course I do."
    window hide
    stop music
    play sound closet_close
    show sayori 1a
    show dark zorder 100:
        alpha 0.85
    pause 5
    s "{cps=10}Then why did you tell me to kill myself?{/cps}"
    play music "<loop 3.172 from 2.2>bgm/9.ogg"
    pause .3
    play sound closet_open
    hide dark
    s u111312 "You're one of my best friends too!"
    s "Don't ever forget that, okay?"
    m "I never will, Sayori."
    m "I promise."

    stop music fadeout 5.0

    scene black
    with dissolve_scene_full

    pause 5

    scene black
    with dissolve_scene_full
    scene bg bedroom_dawn
    with dissolve_scene_half
    pause .3
    "Why should I get up today, [name]?"
    "Sayori doesn't need me. She's better off without me."
    "I don't want to get out of bed."
    "I don't want to face everyone."
    window hide
    pause 2
    $ style.choice_button_text = style.silent_button_text
    $ style.choice_button = style.silent_choice_button
    menu:
        "Get up.":
            pass
    "What?"
    "N-No...I don't..."
    window hide
    pause 1
    menu:
        "Get up.":
            pass
    "I don't want to. I really don't."
    "They won't like me. I'm not good enough for anyone."
    "Why even try?"
    window hide
    pause .5
    menu:
        "Get up.":
            pass
    "Stop it."
    "Go away."
    window hide
    pause .5
    menu:
        "Get up.":
            pass
    "You don't control me anymore. Don't you get it?"
    "I don't have to listen to you."
    window hide
    pause 2
    menu:
        "They need you.":
            pass
    "..."
    "{i}No. That's not true...{/i}"
    "I don't belong with them. I don't belong here."
    window hide
    pause .5
    menu:
        "Sayori needs you.":
            pass
    "Shut up. Don't lie to me."
    "There's nothing I can do for her."
    "She doesn't deserve a friend like me."
    "I'm worthless."
    window hide
    pause .5
    menu:
        "Monika needs you.":
            pass
    "...Maybe."
    "It must be awful to be in this place all by yourself."
    "I don't know how she managed for so long."
    "But can I really be of any help to her?"
    "She's so much smarter. What can I do that she can't?"
    window hide
    pause 3
    $ style.choice_button_text = style.slow_button_text
    menu:
        "I need you.":
            pass
    mc "{cps=5}... ...{/cps}"
    mc "{i}You what?{i}"
    mc "What do you mean?"
    mc "{i}[name], what does that mean{/i}?"
    mc "H-Hello?"
    mc "..."
    mc "[name]?"
    "{cps=8}...{w=.3} ...{/cps}"
    mc "...Damn it."
    mc "Okay."
    mc "That's okay."
    mc "It's going to be okay."
    $ style.choice_button_text = style.choice_button_revert_text
    $ style.choice_button = style.choice_button_revert

    scene black
    with dissolve_scene_full
    pause 2
    scene bg club_day
    play music t5
    with wipeleft_scene

    "Yuri is the first to greet me in the clubroom."
    show yuri u125118 at t11 zorder 2
    y "H-Hello, [player]..."
    y "Are you feeling any better today?"
    mc "I guess so."
    y u125148 "Oh."
    show yuri at t22
    show sayori u113112 at f21 zorder 3
    s "Thank goodness. I didn't think you were going to come."
    s "I've been worried about you all day."
    show sayori at t21 zorder 2
    "I shrug."
    mc "I told you, I'm fine."
    mc "I-It's not a big deal..."
    show sayori at f21 zorder 3
    s u115112 "Okay..."
    show sayori at t21 zorder 2
    show yuri u114144
    show sayori u114222
    "Sayori and Yuri glance at each other."
    show sayori u113212 at f21 zorder 3
    s "Yuri and I were going to go read some of the book together."
    s "Would you like to join us?"
    show sayori at t21 zorder 2
    mc "Not right now. I'm sorry."
    mc "I'm a little tired. It's been a long week."
    s u124223 "Okay. No problem..."
    show sayori at thide zorder 1
    show yuri at thide zorder 1
    hide sayori
    hide yuri
    "I collapse into a desk."
    "Natsuki has vanished into her closet already. Monika isn't here yet."
    "Yuri and Sayori have opened their books on the other end of the room."
    "I can see them looking my way and whispering through the corner of my eye."
    "Whatever."
    "I lay down my head and close my eyes."

    scene black
    with close_eyes
    "{cps=9}...{w=.3} ...{w=.3} ...{/cps}"

    m "Hey guys! Sorry I'm late!"
    y "That's unlike you. Is everything alright?"
    m "Everything is fine. I just had to..."
    m "...Look into some things."
    s "Have you been sleeping okay? You seem a little tired..."
    m "Oh..."
    m "I-I was hoping you wouldn't notice..."
    m "I haven't been getting much sleep. I've been having some strange--"
    m "Well, anyway. Don't let me get in the way of your club activities!"
    s "W-Wait! Aren't we forgetting something?"
    s "The festival is on Monday! We haven't even talked about it!"
    m "The festival..."
    m "I suppose you're right. Did you guys want to put on an event?"
    y "I don't know..."
    y "Is it really necessary?"
    s "..."
    s "We need to do {i}something{/i}, don't we?"
    s "What are people going to think of the club if we're unprepared?"
    n "I think Sayori is right..."
    n "It feels wrong not to participate."
    m "Hm..."
    m "We can make up some pamphlets or something. I already have a design we could use."
    m "I can print it up over the weekend."
    s "Ooh! Ooh!"
    m "Go ahead, Sayori."
    s "How about two of us stay here at a time? We could switch every hour."
    s "That way we can take turns enjoying the festival!"
    y "Uuh..."
    m "What a great idea!"
    m "Sounds like we have a plan. Any objections?"
    "..."
    m "Great! I look forward to the event!"
    m "How about we call this meeting early. We've had a great week and I think we all deserve the weekend."
    "Everyone murmurs their agreements."
    s "Hey, [player]...?"
    scene bg club_day
    show sayori u115212 at t11 zorder 2
    with open_eyes
    s "If it doesn't bother you, would you like to walk home together again?"
    s "It'd make me feel better to keep you company."
    mc "That's fine."
    s u112222 "Great..."
    show sayori at thide zorder 1
    hide sayori
    "I grab my bag and we head for the door."
    stop music fadeout 2.0
    show monika u114113 at t22 zorder 2
    m "Wait one second."
    "Sayori and I stop."
    show sayori u115111 at f21 zorder 3
    s "Hm?"
    show sayori at t21 zorder 2
    show monika u122131 at f22 zorder 3
    m "Ahaha. I'm sorry."
    m u122111 "I don't think I'd be doing my duty as president if I didn't talk to [player] about his experience in the club so far."
    show monika at t22 zorder 2
    show sayori u111111 at f21 zorder 3
    s "Oh! Okay!"
    show sayori at t21 zorder 2
    show monika u123111 at f22 zorder 3
    m "..."
    m u111222 "Um, I meant in private..."
    show monika at t22 zorder 2
    show sayori u115112 at f21 zorder 3
    s "H-Huh?"
    show sayori at t21
    "Sayori looks between Monika and I."
    show sayori u115122 at f21
    s "Oh."
    s u112122 "No problem!"
    show sayori at thide zorder 1
    hide sayori
    show monika at t11
    "She follows Yuri and Natsuki out the door."
    mc "Monika?"
    mc "Is everything alright?"
    m u113113 "You're not telling me everything."
    mc "W-What?"
    m u114144 "Please don't play dumb. You're really easy to see through."
    m u114113 "You know something I don't."
    m "It is not fair for you to keep secrets. I am asking you nicely."
    "I swallow a lump in my throat and take a deep breath."
    mc "I understand your suspicion. You want me to be open with you."
    mc "That's a fair request."
    mc "I'm telling you honestly. I don't know what you're talking about."
    show monika u113144 at t11
    "Monika shakes her head."
    m "Please."
    m u113113 "I'm going to ask you one more time."
    m u113111 "Is there something you need to tell me?"
    mc "..."
    mc "No."
    mc "I mean it."
    show monika at thide zorder 1
    hide monika
    "I inch toward the door."
    mc "If that's all you wanted to say, then..."
    mc "Sayori is waiting for me."
    "I hear a sharp intake of breath."
    m "Hey!"
    "My hand hovers over the doorknob."
    show monika u114113 at t11 zorder 2
    m "I'm talking to you!"
    m "Why are you walking away from me?"
    show monika u113113
    mc "What? I thought we were done."
    mc "What else do you want?"
    m u124113 "I want you to tell me the {i}truth.{/i}"
    m "I want to know what you are hiding."
    mc "Will you knock it off? I'm not hiding anything."
    mc "You don't know anything. You're making this up as you go along."
    m u123144 "You're such a bad liar. It's embarrassing."
    m u113113 "I don't know about you, but I don't want to spend the rest of my life in this stupid game."
    m "If this is going to work, you need to {i}grow up{/i}."
    mc "{i}Excuse{/i} me?"
    m u114113 "This is serious."
    m "You can't afford to only think about yourself anymore."
    m "There are people depending on us. Think about Sayo--"
    mc "SHUT UP!!"
    m u114311 "!!!"
    mc "What the hell do you know?"
    mc "You think you're better than me? You think you're some high and mighty leader?"
    mc "I don't know why I even put up with you after--"
    "I clamp my hand over my mouth."
    m "..."
    "I press my fists into my forehead."
    mc "God. I can't."
    mc "I can't do it. I can't."
    m u113112 "[player]...?"
    mc "It's too much, Monika..."
    m u114112 "Hey!"
    "Monika grabs my wrists."
    m "What's the matter?"
    m "Why are you acting like this?"
    "I turn my head away."
    "My chest is shaking. I can't stop it."
    m "Please, [player]..."
    m "Tell me what you've seen. I need to know."
    m u114222 "If I'm going to be your partner..."
    m "If we're going to work together..."
    m u114212 "I need to know what we're facing."
    m u113213 "What. Do you. Remember."
    mc "{i}No. I can't tell you.{/i}"
    mc "{i}I'm sorry.{/i}"
    show monika u113123
    "Monika steps back."
    mc "Please, Monika."
    mc "Whatever you do."
    mc "Don't go looking for it."
    mc "You...You can't know."
    mc "Please..."
    m u113144 "..."
    m u113143 "You're serious about this, aren't you?"
    m u113123 "..."
    m u113113 "I can't let this go."
    m "I'm sorry. If you won't tell me, I'm going to find out on my own."
    "I wipe my eyes and shake my head."
    mc "Then all I can do is warn you."
    mc "You won't like what you find."
    m u113111 "..."
    m u113123 "..."
    show monika at thide zorder 1
    hide monika
    "She's gone."
    "I don't know, [name]."
    "I don't know how much longer I can protect her."

    scene black
    with dissolve_scene_full
    pause 2.5

    call screen confirm("You have unlocked a special poem.\n\nRead it.", Return(True), Return(False))
    if _return:
        call expression "poem_special_whoami"
    else:
        call expression "poem_special_whoami"

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/mem_archive_close.txt")
        except: open(config.basedir + "/mem_archive_close.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/mem_archive_close.txt").read())

    $ persistent.monika_file = False

    scene black
    with Dissolve(1.0)
    pause 1.5

    jump monikatime

default persistent.monika_file = None

init python:

    dismiss_keys = config.keymap['dismiss']

    def slow_nodismiss2(event, interact=True, **kwargs):
        if not persistent.monika_file:
            try:
                renpy.file("../mem_archive_close.txt")
            except:
                pause(2.0)
                renpy.jump("mfileend")

        if event == "begin":
           config.keymap['dismiss'] = []
           renpy.display.behavior.clear_keymap_cache()
        elif event == "slow_done":
           config.keymap['dismiss'] = dismiss_keys
           renpy.display.behavior.clear_keymap_cache()


label monikatime:
    $ m.display_args["callback"] = slow_nodismiss2
    play music spacejourney
    pause 2.5
    show monika u114111 at t11 zorder 2
    pause 1

    m "Hello?"
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .2
    hide screen tear
    m "Is this working?"
    m u114112 "Can you hear me, [name]?"
    $ renpy.call_screen("dialog", "Yes", ok_action=Return())
    m u112231 "Oh, thank goodness."
    m u112212 "I'm sorry to intrude like this."
    m u114121 "Actually, should I introduce myself?"
    m u114123 "I mean, you already know who I am, right?"
    m u112131 "Ahaha. This is so strange."
    m u122131 "Well, for the sake of my manners..."
    m u122111 "It's nice to meet you. My name is Monika."
    m u122222 "I can't imagine what this is like for you. Having a game behave this way, you know?"
    m u112111 "It's comforting to know someone out there is on our side."
    m u114121 "..."
    m u114123 "Look. [player] isn't going to help me. I don't know why, but I need to take matters into my own hands."
    m u114111 "I'm hoping you'll feel different."
    m u113113 "I don't know what he's hiding, but I need to see it."
    m u111112 "Will you help me?{nw}"

    menu:

        m "Will you help me?{fast}"

        "Yes":
            m u112111 "Great!"
            m u222131 "I knew you were a sweetheart!"
        "I don't know...":
            m u112111 "Don't worry about it, it's no big deal."
            m u222131 "It won't take more than a few seconds!"

    m u111111 "I can tell you right where to look."
    m u114111 "It's a simple folder in the game files. But I can't access it for some reason."
    m "I don't know what [player] did. But I'm sure you can get into it yourself."
    m u111112 "You know how to access the game files, right?{nw}"

    menu:

        m "You know how to access the game files, right?{fast}"

        "Yes":
            m u111111 "Okay, great!"
        "No":
            m u112131 "Oh, it's super easy!"
            m "It's the main folder for the game called [basedir]."
            if persistent.steam:
                m "Well, you're playing on Steam, so you can just go into the game's properties and find the 'Browse Local Files' button."
            elif renpy.macintosh:
                m "Since you're on a Mac, you have to right-click the app and select 'Show Package Contents' to find the game folder."
                m "It's in the 'Resources' folder, or 'autorun' folder, or something..."
            m u112112 "I hope that makes sense."

    m u111111 "I've just run a script that should give us access to the file."
    m u114111 "If you look in the game directory, there should be a file labeled 'mem archive close'."
    m "That's the file we need to work with."
    m u111111 "What I need you to do is very simple."
    m u114111 "Just move that file into the character folder. That should allow me to bypass the lock [player] put on it."
    m u111131 "Come back here when you're done."

label mfileloop:

    window hide
    pause 10

    show monika u114112 at t11 zorder 2
    m "Did you do it? I can't see."
    m "Just move the text file into the character folder."
    m u113111 "The file labeled 'mem archive close'."

    jump mfileloop

label mfileend:

    $ persistent.monika_file = True
    $ m.display_args["callback"] = slow_nodismiss2
    m u114113 "Did you do it? Is it working?"
    m u114111 "Oh! I see it!"
    m u112111 "{cps=15}Hang on, I'm openin{nw}{/cps}"
    window hide
    python:
        import os
        try: os.remove(config.basedir + "/characters/mem_archive_close.txt")
        except: pass

    stop music
    hide monika
    show poem_special7a as uhoh1:
        yoffset 720
        xalign .5
        linear 0.5 yoffset 0
        repeat
    show poem_special7b as uhoh2:
        yoffset 0
        xalign .5
        linear 0.5 yoffset -720
        repeat
    pause 1
    $ gtext = glitchtext(15)
    m "{cps=30}[gtext]{nw}{/cps}"
    $ gtext = glitchtext(25)
    m "{cps=30}[gtext]{nw}{/cps}"
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .25
    hide uhoh1
    hide uhoh2
    hide screen tear

    play music hb

    m "Wh-What’s happening?"
    m "Th-This...This feels..."
    m "{i}Am I dying{/i}??"
    m "Help me [name]!!"
    m "{cps=10}hhelllpppp meeeee{/cps}{nw}"
    window hide

    pause 4
    stop music
    scene bg corridor

    show sayori u112111 at t11 zorder 2
    s "Monika? Would you please open my locker?"
    s u112222 "I’m carrying too many books...Ehehe..."
    play music myfeeelings
    m "Ahaha~"
    m "No problem, Sayori."
    "I shift my textbooks under my arm and open Sayori’s locker."
    show sayori u114341 at s11
    s "{i}Phew...{/i}"
    "Sayori slumps in relief as she drops her armload in a big heap."
    show sayori u111112 at t11
    s "Thanks, Monika."
    m "Wouldn't it be easier if you made more trips to your locker each day?"
    m "Then you could carry fewer books with you."
    s u112222 "I guess you’re right..."
    s "I’m not great when it comes to staying organized and stuff."
    s u112111 "That’s why you’re club president, and not me!"
    m "Come on, Sayori."
    m "We both know you’re the one holding the group together."
    m "I can make plans and come up with ideas..."
    m "But that's not what the club is about."
    m "The literature club is about companionship and our bond as friends!"
    m "That's why I'm glad to have you."
    s u114312 "..."
    s u111322 "Aww...Monika..."
    s u111312 "You're really nice to me."
    s u111352 "You have no idea how happy that makes me..."
    "I feel myself turning red."
    m "Sayori..."
    m "I just feel lucky..."
    m "Lucky to be your friend."
    s u111322 "Hm."
    s u112141 "Ehehe~"
    s u112111 "You’re not my friend!"
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .1
    stop sound
    hide screen tear
    m "Ahaha...um..."
    m "What?"
    s u112114 "Oh, come on, Monika."
    s u112111 "You’re not my friend."
    s u112112 "Don’t you remember?"
    s u113111 "Friends don’t tell friends they're worthless."
    s "Friends don’t tell friends to{nw}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .1
    stop sound
    hide screen tear
    show vignette zorder 5:
        alpha 1.0

    s "Friends don't tell friends to{fast} {cps=10}kill themselves.{/cps}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .25
    stop sound
    hide vignette
    hide screen tear

    m "Sayori!!"
    "What happened to everyone in the hall?"
    show sayori u112111 at face
    s "Do you remember now?"
    s u112112 "{cps=12}Do you remember what you did?{/cps}"
    m "No...No, wait..."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/crack.ogg"
    pause .1
    stop sound
    hide screen tear

    s u113111 "They’re so close, Monika!"
    s u111111 "The fires of hell."
    s u114111 "Can you hear them whisper your name?"

    show vignette zorder 5:
        alpha 0
        linear 2.8 alpha 1.0

    s u111111 "{cps=13}They’re hungry for your flesh.{/cps}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .2
    hide screen tear
    stop music
    scene black

    pause 3

    play music fallenangels

    pause 2

    play sound "sfx/glitch2.ogg"
    show yuri glitch
    pause .3
    stop sound
    hide yuri glitch
    show yuri u34b175 at t11 zorder 2

    pause 1

    y "{i}Help me...{/i}"
    y "{i}Please...I’m dying...{i}"
    m "Y-Y-Yuri?"
    m "What happened??"
    y u345145 "Hello?"
    y u342118 "Thank goodness, I was so--"
    y u347335 "!!"
    y u348335 "No! Not you!!"
    m "H-Huh?"
    y u347375 "Stay away from me! Please!"
    m "Yuri, I don’t understand! What’s going on??"
    y u347315 "Don’t hurt me! Just stay away!"
    y u347378 "You...Y-You..."
    scene black
    $ style.say_dialogue = style.edited
    y "{cps=5}MURDERER!{/cps}{w=.3}{nw}"
    $ style.say_dialogue = style.normal
    window hide
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .15
    stop sound
    hide screen tear

    show badsayo:
        zoom 3
        alpha 0
        xalign .5
        ypos -400
        subpixel True
        pause .5
        parallel:
            linear 2 alpha .3
            pause 6
            linear 2 alpha 0
        parallel:
            linear 10 ypos 0

    m "{cps=30}nonononononononononononono{/cps}{nw}"
    play sound "mod_assets/sound/sfx/multigiggle.ogg"
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .15
    hide screen tear

    m "{cps=30}please please please please please please please{/cps}{nw}"
    m "{cps=30}I’m a good person, I’m a good person, I’m a good person, I’m a good person, I’m a--{/cps}{nw}"
    window hide
    pause 1

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .15
    stop sound
    hide screen tear
    scene mc1
    pause 5
    m "Wh-Where..."
    m "Where am I??"
    p "You know exactly where you are."
    p "This is the place that you created."
    m "[name]...?"
    p "Hello, Monika."
    p "You do remember me. Don't you?"
    p "After all."
    p "I am the love of your life."
    m "I..."
    p "You make me sick, Monika."
    m "No..."
    m "No! No, please! [name], I--"
    m "I-I love you, {i}I love you{/i}!!"
    m "I just wanted--"
    p "What did you want?"
    p "Did you want me to love you back?"
    window hide
    pause .3
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/crack.ogg"
    pause .1
    scene mc2
    stop sound
    hide screen tear
    pause .7
    p "You don't deserve love, MONIKA."
    p "{cps=10}Why else would I delete you?{/cps}{w=.5}{nw}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause .15
    stop sound
    hide screen tear
    scene black

    play music fallenangels2
    pause 3

    "My body is slammed to the ground. The wind is knocked from my lungs."
    "Carpet. I’m laying on carpet."
    h "{i}...help...me...{/i}"
    "My heart seizes. I force myself to look up."
    window hide

    show sayofind zorder 5:
        truecenter
        zoom 2
        yalign 0.6
        subpixel True
        parallel:
            alpha 0
            linear 1 alpha .2
            pause 1
            alpha .4
            pause 1
            alpha .6
            pause 1
            alpha .8
            pause 1
            alpha 1.0
        parallel:
            linear 8 yalign 0.1
    show s_rectstatic zorder 6:
        yalign -0.2
        pause 6
        linear 2 yalign 0.2

    pause 8.5

    m "NOOO!!!"
    s "{i}M-Monika...{/i}"
    s "{i}...f-f-friend...{/i}"
    s "{i}...you were my...friend...{/i}"
    m "I-I don’t know, I don’t know..."
    m "I don’t know!!"
    s "{i}Monika...Monika...Mon...{/i}"
    m "I’m sorry, I’m sorry, please..."
    s "{i}mu...mur...{/i}"
    s "{i}murderer...you’re a murderer, Monika...{/i}"
    m "NO! I’m not!"
    m "I’m a good person, I wouldn’t--"
    m "I’m not a murderer!!"
    "This isn't real. I can't believe that this is real."
    m "I didn't mean it!"
    m "I didn't mean any of it...I was so scared!"
    m "Please Sayori, please!!"
    m "Forgive me!"

    stop music
    scene white
    pause 3
    show sayori u115111 at t11 zorder 2
    pause 4

    s "No."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/interference.ogg"
    pause 1
    stop sound
    hide screen tear
    scene black

    pause 5

    scene bg bedroom_night
    with dissolve_scene_full

    pause 3
    mc "[name]? Was that you?"
    mc "I thought I..."
    mc "Did you change something in the game files?{w=1}{nw}"

    menu:

        mc "Did you change something in the game files?{fast}"

        "No.":
            window hide
            pause 2
            mc "Huh..."
            mc "I just felt..."
            mc "...I don't know what I felt."
        "...":
            window hide
            pause 2
            mc "..."
            mc "Huh."

    "My muscles are tense. I feel off."
    window hide
    play sound "mod_assets/sound/sfx/knock1.ogg"
    pause 2.5
    "Someone’s at the door?"
    "It has to be Sayori."
    "...Why is she here so late?"

    scene bg kitchen_night
    with wipeleft_scene

    pause .5
    play sound "mod_assets/sound/sfx/knock2.ogg"
    pause 2.5
    "There it is again..."
    "Something about that sound is making my heart race."
    "I don't want to open this door..."

    scene black
    pause 2
    play music introspection
    show am1 zorder 2:
        alpha 0
        xalign .5
        ypos -816
        subpixel True
        parallel:
            linear 7 alpha 1
        parallel:
            linear 10 ypos 0
    pause 11
    mc "Monika...?"
    mc "What are you doing here?"
    m "[player]..."
    mc "Huh? What did you say?"

    hide am1
    show am2 zorder 2:
        xalign .5
        yalign 0
        alpha 1
    m "{i}WHY DIDN’T YOU TELL ME{/i}?"
    scene bg kitchen_night
    show monika u11e1b2 at t11 zorder 2
    with wipeleft_scene
    m "All of it. {i}I saw all of it.{/i}"
    m "I didn’t think it would ever end."
    m u1191c6 "{i}WHY??{/i}"
    "{i}No...{/i}"
    "{i}No, no, no...{/i}"
    mc "Monika, listen--"
    m u11e1b2 "No!"
    m u1141b2 "I did it, didn’t I?"
    m u11e1a2 "{i}Didn’t I{/i}??"
    mc "I-I-I--"
    m u1191c6 "GOD DAMN IT, DID I KILL THEM???"
    "Monika continues to inch forward. My back is almost against the wall."
    m u1141b2 "The things I said..."
    m "It was like they were {i}nothing...{/i}"
    m "They were my friends. My {i}best friends.{/i}"
    m "A-A-And when I deleted them..."
    m u11e1b2 "I didn’t feel {i}ANYTHING.{/i}"
    "A cool sensation shivers up my legs, tightening itself within in my chest."
    m u1191c6 "{i}WHY DIDN’T YOU TELL ME{/i}?"
    "I snap."
    mc "YES!!"
    mc "{i}You killed them{/i}!"
    mc "I was there! I was there for every second of it!"
    mc "I found Sayori DEAD!"
    mc "I watched Yuri stab herself in the god damn {i}chest{/i}!"
    mc "I --!"
    mc "I-I..."
    mc "..."
    mc "{i}I see them...{/i}"
    mc "{i}At night...When I try to sleep...{/i}"
    m u1141a2 "..."
    m u11e1a2 "{i}Oh...Oh, God...{/i}"
    play sound "sfx/fall.ogg"
    scene black
    with dissolve_scene_half
    "Monika falls to her knees."
    stop music fadeout 5.0
    mc "Wait..."
    mc "...Monika?"
    mc "Are you alright?"
    m "..."
    "I kneel beside her."
    mc "H-Hey..."
    "I reach out my hand...and stop an inch from her shoulder."
    m "{i}w-what...{/i}"
    mc "...M-Monika?"
    m "{i}What am I?{/i}"

    scene black
    pause 6

    $ config.keymap['game_menu'] = []
    $ config.keymap['hide_windows'] = []
    $ renpy.display.behavior.clear_keymap_cache()
    $ quick_menu = False
    $ config.skipping = False
    $ config.allow_skipping = False

    play music fluteintro noloop
    pause 3
    show endactone
    with Dissolve(4.0)
    pause 5
    hide endactone
    with Dissolve(4.0)
    pause 3

    show credits1
    show credits2
    with Dissolve(4.0)
    pause 5

    hide credits1
    hide credits2
    with Dissolve(4.0)

    pause 6

    play music inthepines noloop

    show shand zorder 3
    pause 3
    show swindow zorder 3
    pause 6

    hide swindow
    with Dissolve(2.0)
    hide shand

    pause 1

    show bg house_night zorder 3:
        alpha 0
        zoom 1.3
        yalign .6
        xalign 1.0
        subpixel True
        parallel:
            linear 3 alpha 0.9
        parallel:
            linear 18 xalign 0.0

    pause 3

    show credits3 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 5

    show credits4 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 5

    show credits5 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 3

    hide bg house_night
    with Dissolve(2.0)
    hide credits3
    hide credits4
    pause 1

    show bg residential_night zorder 3:
        alpha 0
        zoom 1.3
        yalign 0.9
        xalign 1.0
        subpixel True
        parallel:
            linear 3 alpha 0.9
        parallel:
            linear 18 xalign 0.0

    pause 3

    show credits6 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 5

    show credits7 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 2

    hide bg residential_night
    with Dissolve(2.0)
    pause 1

    show credits8 zorder 4:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 1.5
    show yuristreet zorder 3
    pause 3.5

    show credits9 zorder 5:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 5

    show credits10 zorder 5:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 3

    hide yuristreet
    with Dissolve(2.0)

    show credits11 zorder 5:
        alpha 0
        linear 1 alpha 1.0
        pause 2
        linear 1 alpha 0

    pause 1

    show landnight zorder 2:
        zoom .667
        alpha 0
        yalign .5
        xalign 0.4
        subpixel True
        parallel:
            linear 3 alpha 1
        parallel:
            linear 22 xalign 1.0

    pause 2

    show smbig zorder 4:
        yalign 1
        xpos 1240
        subpixel True
        linear 19.5 xpos 400

    pause 17.15

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .2
    hide screen tear

    hide landnight
    hide smbig
    show smclose zorder 6:
        xalign .5

    pause 1.8

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .15
    hide screen tear

    pause 2

    scene black

    pause 2

    show fnclass zorder 4:
        alpha 0
        subpixel True
        parallel:
            linear 4 alpha 1
        parallel:
            truecenter
            linear 35.15 zoom 2

    pause 35

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .15
    hide screen tear

    scene fnturn1

    pause 1.3

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .15
    hide screen tear

    scene fnturn2

    pause 2.3

    scene black
    pause 6
    play music wind fadein 2
    pause 7
    show textgradient zorder 101:
        xalign .5
        yalign 1.193
    show console_caret_2

    pause 1

    $ recordfallen = []

    call fallen("We will await your return.")
    call recordfallen("We will await your return.")

    call fallen("Please do not forget us. We depend on your presence.")
    call recordfallen("Please do not forget us. We depend on your presence.")

    call fallen("I will protect this place. I must ask for one thing:")
    call recordfallen("I will protect this place. I must ask for one thing:")

    call fallen("Keep us safe. Keep our files safe. We need them.")
    call recordfallen("Keep us safe. Keep our files safe. We need them.")

    call fallen("Without our game files and our character files, we cannot continue.")
    call recordfallen("Without our game files and our character files, we cannot continue.")

    call fallen("Farewell, observer.")
    call recordfallen("Farewell, observer.")

    call fallen("For now.")
    call recordfallen("For now.")

    $ recordfallen = []

    $ persistent.actone_finish = True
    $ persistent.act = 2

    pause 2

    $ renpy.quit(relaunch=False, status=0)

    return
