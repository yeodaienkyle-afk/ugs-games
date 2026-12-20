


label start:

    $ anticheat = persistent.anticheat

    $ chapter = 0

    $ _dismiss_pause = config.developer

    $ s_name = "Sayori"
    $ m_name = "Monika"
    $ n_name = "Natsuki"
    $ y_name = "Yuri"
    $ d_name = "MC"

    $ quick_menu = True
    $ style.say_dialogue = style.normal
    $ allow_skipping = True
    $ config.allow_skipping = True

    if persistent.demo_play:
        $ chapter = 0
        call ch00
        call ch01
        call poem

        $ chapter = 1
        call ch1_main
        call poemresponse_start
        call ch1_end

        $ chapter = 2
        call ch2_main
        call poemresponse_start
        call ch2_end

        $ chapter = 3
        call ch3_main
        call finalpoems

        $ chapter = 4
        call end1
        call end2

    elif persistent.act == 1:
        call actone
        call poem2
        call afterpoem

    elif persistent.act == 2:

        call acttwo

    elif persistent.act == 3:

        call actthree

    elif persistent.act == 4:

        call actfour

    elif persistent.act == 5:

        call actfive

    return

label actonelock:
    stop music
    $ quick_menu = False
    play music wind fadein 2.0
    show vignette zorder 3:
        alpha 1
    show fallencode zorder 2:
        truecenter
        zoom 0.33
    call screen actonelocked
