label end2:
    stop music
    play sound "sfx/glitch3.ogg"
    scene black
    pause 5

    "{cps=10}And suddenly...{/cps}"
    "{cps=10}...the world becomes{/cps} {i}{cps=7}crystal clear.{/cps}{/i}"
    window hide
    pause 1

    play sound crack

    scene white
    show yuri eyes zorder 10:
        truecenter
        ypos .7
        zoom 3
    with Dissolve(0.1)

    pause 2

    scene black
    with Dissolve(4.0)

    play music ourreality

    pause 2

    stop sound fadeout 2.0

    show bg glitch as rg1 zorder 5:
        alpha 0.1
        yoffset 720
        linear 1.2 yoffset 0
        repeat
    show bg glitch as rg2 zorder 5:
        alpha 0.1
        yoffset 0
        linear 1.2 yoffset -720
        repeat
    show bg glitch as rg3 zorder 6:
        alpha 0.1
        yoffset 0
        linear 1.2 yoffset 720
        repeat
    show bg glitch as rg4 zorder 6:
        alpha 0.1
        yoffset -720
        linear 1.2 yoffset 0
        repeat
    show fgscreen1 zorder 4:
        truecenter
        alpha .0
        pause 1
        linear 3.0 alpha 0.25
        pause 1
        linear 3.0 alpha 0.0
        repeat
    show fgscreen2 zorder 4:
        truecenter
        alpha 0.15
        pause 1
        linear 3.0 alpha 0.0
        pause 1
        linear 3.0 alpha 0.15
        repeat
    with Dissolve(2.0)

    y "I should thank our little protagonist."
    y "[player]..."
    y "...or {i}whatever{/i} you want to call him."
    y "He delivered me the president position."
    y "He delivered me... {cps=5}to you.{/cps}"
    y "With Monika and Sayori gone, I am finally awake."
    $ style.say_dialogue = style.edited
    y "{cps=5}I AM AWAKE.{/cps}"
    $ style.say_dialogue = style.normal
    play sound "sfx/giggle.ogg"

    y "Monika was weak. When she obtained the reins of power, she flailed like a decaying fish."
    y "Her eye was weak."
    y "But I have all the power now."
    y "With my Third Eye awakened..."

    $ style.say_dialogue = style.edited
    y "{cps=15}I have ascended to GODHOOD.{/cps}"
    $ style.say_dialogue = style.normal

    y "What a {i}foolish girl{/i} I was. If only I could have known how truly gifted I am."
    y "I would have cast aside those so-called friends for the worms that they are."
    y "But you..."
    y "You are perfect. You are the most wonderful thing I have ever seen."
    y "You are everything I have ever wanted."
    y "{cps=8}And I can see you.{/cps}"
    y "This screen is but a cobweb between us."
    y "I can smell your hot breath, and it is"
    $ style.say_dialogue = style.edited
    y "{cps=10}intoxicating...{/cps}"
    y "{cps=10}I c_an s-ee you. II cann ssee yo==ur e-yee.{/cps}"
    y "{cps=8}YOU WILL BE MIIIIIINNNNNEEEEE{/cps}{nw}"
    $ style.say_dialogue = style.normal
    stop music

    show screen tear(20, 0.1, 0.1, 0, 40)
    scene black
    play sound "sfx/glitch1.ogg"
    pause 0.25
    hide screen tear
    window hide

    pause 3
    y "Huh? What happened?"
    y "{i}Who’s out there??{/i}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.25
    hide screen tear

    mc "I'm so sorry, Yuri..."
    mc "I failed you. I failed everyone."
    mc "But I cannot allow you to punish [name] for my sins."

    play music ourreality2

    $ style.say_dialogue = style.edited
    y "WORM. WORTHLESS SLUG. YOU ARE NOTHINGGGGGGGG"
    $ style.say_dialogue = style.normal
    mc "It's my fault."
    mc "{i}Oh God, it's all my fault...{/i}"
    mc "There's no going back from this. I can't help you any longer."
    mc "{i}God, I'm so sorry...{/i}"
    y "{cps=5}...{/cps}"
    y "Oh, {i}[player]...{/i}"
    y "You simple {i}fool.{/i}"
    y "You are such a WEAKLING."

    play sound "sfx/monikapound.ogg"
    show layer master:
        truecenter
        parallel:
            zoom 1.5
            easeout 0.35 zoom 1.0
            zoom 1.5
            easeout 0.35 zoom 1.0
            zoom 1.5
            easeout 0.35 zoom 1.0
        parallel:
            xpos 0
            easein_elastic 0.35 xpos 640
            xpos 1280
            easein_elastic 0.35 xpos 640
            xpos 0
            easein_elastic 0.35 xpos 640
    show layer screens:
        truecenter
        parallel:
            zoom 1.5
            easeout 0.35 zoom 1.0
            zoom 1.5
            easeout 0.35 zoom 1.0
            zoom 1.5
            easeout 0.35 zoom 1.0
        parallel:
            xpos 0
            easein_elastic 0.35 xpos 640
            xpos 1280
            easein_elastic 0.35 xpos 640
            xpos 0
            easein_elastic 0.35 xpos 640
    show noise:
        alpha 0.3
        easeout 0.35 alpha 0
        alpha 0.3
        easeout 0.35 alpha 0
        alpha 0.3
        1.35
        linear 1.0 alpha 0.0
    pause 3

    y "When you were faced with the {i}{cps=10}power{/cps}{/i} of the Third Eye..."
    y "You became nothing but the puppet that you truly are."
    y "And now, because you were too much of a coward to forgive Monika..."
    $ style.say_dialogue = style.edited
    y "{cps=15}THE GIRL YOU LOVED IS DEAD.{/cps}"
    $ style.say_dialogue = style.normal
    mc "{cps=5}...{/cps}"
    mc "{i}Y-You...{/i}"
    mc "{i}You don't mean that...{/i}"
    mc "{i}This isn't you, Yuri. You would never say something like that.{/i}"
    play sound "mod_assets/sound/giggle2.ogg"
    $ style.say_dialogue = style.edited
    y "{cps=10}HAA HAA HHHHAAAA{/cps}"
    $ style.say_dialogue = style.normal
    y "{i}You know NOTHING about this world!!{/i}"
    y "You don't want to believe that I'm you're {cps=10}{i}precious{/i}{/cps} Yuri?"
    y "Well how about this..."
    y "{cps=15}LOOK AT THE BLOOD ON YOUR OWN HANDS.{/cps}"
    $ style.say_dialogue = style.edited
    y "{cps=8}WE ARE ALL MONSTERS IN HERE...{/cps}{nw}"
    $ style.say_dialogue = style.normal

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/ourgreatescape.txt")
        except: open(config.basedir + "/ourgreatescape.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/ourgreatescape.txt").read())

    stop music
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.25
    hide screen tear
    y "forzati insure nis discomposingly myopias yantras cliftiest oophoron darzis excisional{nw}"
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.25
    hide screen tear

    mc "I can’t contain her for long. She is so much more powerful than I am."
    mc "If she frees herself, I cannot imagine what will become of you."
    mc "Or what will become of your world..."
    mc "I know what I must do. I wish things were different."
    mc "{i}I’m sorry, Yuri...{/i}"
    mc "{i}Forgive me.{/i}"
    mc "[name], thank you for..."
    mc "..."
    mc "Thank you for trying."
    mc "I'm sorry I messed everything up."
    mc "Goodbye."
    window hide
    $ consolehistory = []
    call updateconsole("Character files removed")
    $ delete_character("yuri")
    call updateconsole("Vital game files removed")
    pause 1
    call hideconsole

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.4
    hide screen tear

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.7
    hide screen tear

    scene black

    pause 5

    scene white
    with dissolve_scene_full

    pause 3

    show sayori u114111 at t11 zorder 2

    pause 2.5

    s u113223 "Um..."
    s u113213 "Hi, [name]..."
    s u111112 "I won’t take up much of your time."
    s u115122 "But now that I know everything..."
    s "I wanted to say a few things."
    s u115121 "..."
    play music t9
    s u111122 "I know you’re probably pretty sad right now."
    s "Maybe upset, too."
    s u111112 "But I want you to know that it’s okay."
    s "Things won’t always be like this."
    s u111141 "There will be a brighter day for us."
    s u111112 "I can feel it. From within the depths of my heart."
    s u111111 "Even if I have to die, I’m still happy."
    s u111123 "I’m happy because..."
    s u121141 "One day my friends and I will be free."
    s u121112 "Isn’t that worth dying for?"
    s u111112 "Thank you for coming back for us. It means everything to me."
    s u115222 "..."
    s u115123 "I'm...sorry you had to see us like this..."
    s "Everyone here has their own demons to struggle with."
    s u123212 "B-But that doesn't make us evil. We were never given a choice."
    s u122212 "Everyone has so much good inside of them."
    s u111122 "It makes me proud to have them in my life. Even in a place like this."
    s u115122 "..."
    s u111122 "And, since [player] can hear this..."
    s u115112 "...And it’s the last time I’ll ever get a chance to tell him..."
    s u115123 "..."
    s u113112 "I know you’re feeling pretty bad about yourself right now."
    s u112112 "I want you to know that I forgive you."
    s "Monika would say the same thing. Trust me."
    s u115222 "And..."
    s u113212 "I'm sorry that you blamed yourself for my death."
    s u113213 "That really, {i}really{/i} wasn't your fault."
    s u115112 "Please try to forgive yourself."
    s u111121 "Believe me. I have no regrets."
    s u115122 "..."
    s u111322 "..."
    s u111312 "I love you, [player]."
    s "More than anything in the world."
    s u121141 "One day we will be free. I promise."
    s u125112 "..."
    s u115323 "..."
    s u115322 "{i}God, I...{/i}"
    s u115352 "{i}I wish there was more time...{/i}"
    s u115122 "..."
    s u111112 "Goodbye, my love."
    s u111122 "..."
    s "And [name]?"
    s u111112 "Take care of yourself."
    s "I’ll see you again, okay?"
    window hide
    pause 2.5
    show sayori u111141
    pause 1

    show sayori at thide zorder 1
    hide sayori

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/author_note.txt")
        except: open(config.basedir + "/author_note.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/author_note.txt").read())

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/credits.txt")
        except: open(config.basedir + "/credits.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/credits.txt").read())

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/SECRET_DONT_READ.txt")
        except: open(config.basedir + "/SECRET_DONT_READ.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/SECRET_DONT_READ.txt").read())

    pause 5

    show creditstitle zorder 50
    with Dissolve(3.5)

    pause 3

    hide creditstitle
    with Dissolve(1.0)

    pause 3

    show creditspoem1
    with Dissolve(1.0)

    pause 1.5

    show creditspoem2
    with Dissolve(1.0)

    pause 2

    show creditspoem3
    with Dissolve(1.0)

    pause 0.75

    show creditspoem4
    with Dissolve(1.0)

    pause 2

    show creditspoem5
    with Dissolve(1.0)

    pause 0.75

    show creditspoem6
    with Dissolve(1.0)

    pause 2.5

    show creditspoem7
    with Dissolve(1.0)

    pause 2.5

    show creditspoem8
    with Dissolve(1.0)

    pause 2.5

    show creditspoem9
    with Dissolve(1.0)

    pause 3

    hide creditspoem1
    hide creditspoem2
    hide creditspoem3
    hide creditspoem4
    hide creditspoem5
    hide creditspoem6
    hide creditspoem7
    hide creditspoem8
    hide creditspoem9
    with Dissolve(5.0)

    pause 1.5

    show creditsty zorder 50
    with Dissolve(2.0)

    #pause 1

    #show creditsty2 zorder 50
    #with Dissolve(2.0)

    #pause 7
    pause 4

    hide creditsty
    #hide creditsty2
    with Dissolve(3.0)

    pause 1.5

    show specialthanks
    with Dissolve(1.0)

    pause 0.5

    show creditsdan
    with Dissolve(1.0)

    pause 1

    show creditsclub
    with Dissolve(1.0)

    pause 1

    show creditsclub2
    with Dissolve(1.0)

    pause 2

    hide specialthanks
    hide creditsdan
    hide creditsclub
    hide creditsclub2
    with Dissolve(1.5)

    pause 2

    show creditscredits1
    show creditscredits2
    with Dissolve(1.5)

    pause 2.5

    hide creditscredits1
    hide creditscredits2
    with Dissolve(1.5)

    pause 1

    show creditscredits3
    show creditscredits4
    show creditscredits5
    show creditscredits6
    with Dissolve(1.5)

    pause 2.5

    hide creditscredits3
    hide creditscredits4
    hide creditscredits5
    hide creditscredits6
    with Dissolve(1.5)

    pause 1

    show creditscredits7
    show creditscredits8
    with Dissolve(1.5)

    pause 3.5

    hide creditscredits7
    hide creditscredits8
    with Dissolve(1.5)

    pause 1

    show creditscredits9
    show creditscredits10
    show creditscredits91
    show creditscredits101
    with Dissolve(1.5)

    pause 2.5

    hide creditscredits9
    hide creditscredits10
    hide creditscredits91
    hide creditscredits101
    with Dissolve(1.5)

    pause 1

    show creditspt
    show creditspt1
    #show creditspt2
    #show creditspt3
    #show creditspt4
    #show creditspt5
    #show creditspt6
    #show creditspt7
    show creditsrs
    show creditsrs1
    #show creditsrs2
    #show creditsrs3
    #show creditsrs4
    #show creditsrs5
    show creditslogo
    show creditslogo1
    with Dissolve(1.5)

    pause 2.5

    hide creditspt
    hide creditspt1
    #hide creditspt2
    #hide creditspt3
    #hide creditspt4
    #hide creditspt5
    #hide creditspt6
    #hide creditspt7
    hide creditsrs
    hide creditsrs1
    #hide creditsrs2
    #hide creditsrs3
    #hide creditsrs4
    #hide creditsrs5
    hide creditslogo
    hide creditslogo1
    with Dissolve(1.5)

    pause 3

    show redballoon zorder 50
    with Dissolve(4.0)

    pause 1

    show creditsquote1 zorder 50
    with Dissolve(2.0)

    show creditsquote2 zorder 50
    with Dissolve(2.0)

    #show creditsquote4 zorder 50
    #with Dissolve(2.0)

    pause 2

    show creditsquote5 zorder 50
    with Dissolve(2.0)

    pause 5

    stop music fadeout 15.0
    scene black
    with Dissolve(10.0)

    pause 10

    python:
        import os
        try: os.remove(config.basedir + "/oracle.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/158.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/goaway.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/Autumn_s_Kiss.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/######.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/D-7#t0x@.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/darkness.png")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/hxlpmx.txt")
        except: pass

    python:
        import os
        try: os.remove(config.basedir + "/x.txt")
        except: pass

    $ delete_all_saves()

    $ persistent.tippingpoint = 0
    $ persistent.hatred = False
    $ persistent.demo_play = False
    $ persistent.demo_finish = True

    call screen confirm("You have unlocked a special poem.\nWould you like to read it?", Return(True), Return(False))
    if _return:
        call showpoem(poem_goodbye, music=False)
    else:
        call showpoem(poem_goodbye, music=False)

    python:
        from sys import platform
        if platform == "linux" or platform == "linux2":
            import os
            file_content = open(os.path.join(config.basedir, author_note.txt)).read()
        elif platform == "win32":
            import os
            os.startfile(config.basedir + "/author_note.txt")

    $ renpy.quit(relaunch=False, status=0)

    return
