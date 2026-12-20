label finalpoems:
    scene bg club_day
    with wipeleft_scene
    play music t5
    menu:

        "Sayori":
            call finalsayori
        "Sayori":
            call finalsayori
        "Sayori":
            call finalsayori
        "Sayori":
            call finalsayori

    scene bg club_day
    with wipeleft_scene
    if not renpy.music.get_playing():
        play music t5
    menu:
        "Please stop me?"

        "Yuri":
            call finalyuri
        "Yuri":
            call finalyuri
        "Yuri":
            call finalyuri

    scene bg club_day
    with wipeleft_scene
    if not renpy.music.get_playing():
        play music t5
    menu:
        "158 - 158 - 158 --"

        "Monika":
            call finalmonika
        "Monika":
            call finalmonika

    scene bg club_day
    with wipeleft_scene
    if not renpy.music.get_playing():
        play music t5
    menu:

        "Natsuki":
            call finalnatsuki

    return


label finalsayori:
    $ todayspoem = "sayori"
    scene bg club_day
    show sayori u112112 at t11 zorder 2
    with wipeleft_scene
    s "Hi [player]."
    s u112122 "Listen, before we share poems, I just wanted to say..."
    s u111112 "I'm so grateful that you joined the club."
    s "And I'm proud of you."
    s "It almost feels like you're a different person. I never expected you to care so much."
    s u111141 "I love reading your poems, and I love spending time with you."
    s u121122 "So, just...thank you."
    s u121112 "Thank you so much."
    mc "Sayori..."
    mc "I don't know what to say."
    mc "I'm very grateful to you too. I wouldn't be here if it wasn't for you."
    mc "And I'm so glad I've gotten to be around you more."
    mc "I hope we can spend even more time together in the future."
    show sayori u111141 at h11
    s "Heehee~"
    s "Well, maybe at the festival..."
    mc "We...don't have to wait until then."
    mc "Do you want to hang out after school today...?"
    "Sayori smiles."
    s u111312 "I'd love to."
    mc "Now, you did bring a poem today, didn't you?"
    s u222141 "Yes!~"
    s u112111 "I've been waiting all day to have you read it."
    s u112112 "Here you go."
    call showpoem(poem_s3)
    show sayori u115222
    "My stomach ties itself into a knot as I read and reread the final line."
    "Sayori fidgets in front of me. There's no hiding how nervous she is."
    mc "I-I don't know what to say..."
    s u111112 "That's okay."
    s "You don't have to say anything at all."
    s u111122 "I understand."
    mc "I understand too."
    "I reach forward and take Sayori's hand in mine."
    show sayori u114331
    "Her eyes grow wide as she looks up at me."
    mc "Thank you."
    mc "This is one of the nicest things anyone has ever done for me."
    show sayori u121322
    "Sayori averts her eyes."
    s "{i}Please don't say things like that in front of everyone...{/i}"
    "I try to give her the poem back, but she won't let me."
    s u123112 "You don't have to--"
    s u125122 "..."
    s u122112 "I want you to have this, okay?"
    mc "But isn't this your only copy?"
    s u121312 "Yeah."
    s "It is."
    "I look down at the paper in my hands."
    "The handwriting is neat and crisp as if Sayori spent a lot of time making it as nice as possible."
    "Something about that makes my heart leap."
    mc "Okay."
    "I carefully tuck the poem into my bag."
    s u111322 "S-So, yesterday, you said..."
    "My mouth feels dry all of the sudden."
    mc "Right, I said I would write a poem for you, didn't I..."
    mc "It came out a little different than I expected it to."
    mc "It isn't nearly as special as yours. You may be a little disappointed."
    mc "I started to write something different, but it was almost like something took over, and I had to write this instead..."
    s u111112 "[player], whatever you wrote is fine."
    s u221141 "Just show me already~!"
    "I swallow back my nervousness and concede the poem to Sayori."
    call showpoem(poem_mcs3)
    s u117131 "Oh my god."
    s u113111 "That was so spooky!"
    "I rub the back of my neck."
    mc "Heh. I know it has a bit of a different vibe than the other poems I've brought in."
    mc "I kind of wish I'd written something closer to what you wrote today..."
    s u111141 "Aww~"
    s u122112 "That doesn't matter, [player]. This is a good poem."
    s u121122 "Maybe you're finally getting influenced by the others' writing styles."
    s "That kind of makes me happy."
    mc "I'm glad you think so. I wanted to express some darker emotions."
    mc "I don't know. It felt important to me."
    s u111112 "Of course it did."
    s "You're becoming a bit of a writer."
    s u112112 "That's what writers do."
    s u111122 "I don't need you to write poetry just for me."
    s u111112 "I want to read the poems {i}you{/i} come up with. No matter how you write them."
    mc "I-I never thought about it like that..."
    mc "Thanks, Sayori. Maybe I'll explore other concepts a little more."
    s u111111 "I'll be here for you to bounce new ideas off of."
    s u111112 "As long as you're writing true to your heart, I'm sure I'll love it."
    "My face feels hot all of the sudden. I find it difficult to look directly at Sayori."
    mc "D-Do you really mean that?"
    s u121312 "Hey..."
    "Sayori reaches out and brushes her fingertips against my arm."
    s "I'll be here for you."
    "I so badly want to kiss her again."
    "But I can't. Not while everyone else is around."
    "So instead I smile and nod."
    mc "And I'll be here for you."
    mc "We can be there for each other."
    mc "Okay?"
    show sayori u121322
    "Sayori slowly nods her head."
    s u111312 "Okay."
    scene black
    with dissolve_scene_full
    return

label finalyuri:
    $ todayspoem = "yuri"
    scene bg club_day
    show yuri u225145 at t11 zorder 2
    with wipeleft_scene
    y "Um, [player]..."
    y "Would you mind if we--"
    y su2121 "Uu, I don’t know...maybe I shouldn’t..."
    mc "What’s the matter?"
    "Yuri seems even more anxious than she usually is around me."
    y u225213 "I was going to ask if I could save my poem for last, but..."
    mc "We can do it that way! I totally don’t mind."
    y u225177 "No."
    y u225215 "I would rather get this over with."
    "Yuri fidgets with the paper in her hands. It seems like she may tear it if she’s not careful."
    y "I kind of regret writing this now. Maybe it’s a bad idea to show you."
    y "But I think you should see it."
    y su2221 "Please take it before I change my mind..."
    mc "Okay..."
    "I’m not sure what Yuri is so concerned about."
    "Her hands tremble as she passes me the sheet of paper."
    call showpoem(poem_y3)
    "I slowly put down the poem."
    mc "Yuri, I—"
    y u125175 "No, it's okay."
    "Yuri politely holds up a hand to stop me."
    y u115175 "Look, it's clear that you and Sayori really care about each other."
    y u125215 "I'm right, aren't I?"
    "Part of me still wants to keep my relationship with Sayori a secret. But I can't lie under these circumstances."
    mc "Y-Yeah."
    mc "We do."
    "Yuri lowers her head."
    y u121145 "Sayori is a wonderful person, and I'm happy for her."
    y "I'm happy for the both of you."
    y "I think you will make for a great couple..."
    y "We don't have to say anything else on the matter. I'll respect your privacy."
    y u125245 "I wrote my poem before I figured it out, and..."
    y "I just wanted you to know, is all."
    mc "I understand."
    mc "Yuri..."
    "I hand the poem back to her."
    mc "This does mean a lot to me. I think you are a really great person, and I'm glad to know you."
    mc "I'm...glad to be your friend. I'm sorry it can't be more than that."
    "Yuri grips the paper in her fingers."
    "She looks to her feet as she works to regain her composure."
    y u221345 "Thank you. I'm happy to hear that."
    y "I'll tell Sayori that I showed you this. I think that would be fair to her."
    y "So don't worry about that."
    mc "Yuri, are you going to be okay?"
    y u225177 "Yes, I will be fine."
    y "This will hurt for a time."
    y "But it too, as all things, shall pass."
    y u221115 "I'm very happy for my friends. I can't be terribly upset."
    mc "Wow..."
    mc "T-Thank you."
    mc "Sayori and I both appreciate that."
    mc "You are truly a great friend."
    y u112161 "Anyway. We really don't have to focus on this too much."
    "She forces a smile and dismissively waves her hand."
    y u111111 "I can read your poem now if you want."
    mc "Sure."
    "I'm stunned by Yuri's maturity."
    "It's clear that she is quite upset. Yet her nerves steadied as soon as she showed me her poem."
    "She really is a special person."
    "Even though I feel bad for hurting her feelings..."
    "I also feel rather proud of her."
    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/D-7#t0x@.txt")
        except: open(config.basedir + "/D-7#t0x@.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/D-7#t0x@.txt").read())
    call showpoem(poem_mcy3)
    show yuri u113121
    "Yuri blinks in surprise."
    "She looks up at me, then back down to the poem. Then she looks to me again."
    mc "Is something wrong?"
    y u125141 "N-No..."
    y u124141 "..."
    y u115115 "[player], are you doing okay?"
    mc "Huh? What do you mean?"
    y u115142 "Well, it's just..."
    y "At first I thought you were only experimenting, but..."
    y u115111 "This poem seems incredibly dark."
    y u125115 "Please don't take offense, but I'm a little worried about you."
    mc "Worried about me?"
    "I grin at the thought of that. Yuri can be so cute sometimes!"
    y "We've only known each other for a short time, but I think I can recognize when someone is...going through something."
    y u124142 "I know you were a bit of a loner before joining the club."
    y u115115 "But we're your friends. If something is going on, you can tell us."
    y "You don't have to go through this alone, [player]."
    mc "Ahaha!"
    mc "Yuri, that is very sweet of you to say."
    mc "But nothing is going on at all, honestly! I was just experimenting with some alternative writing styles."
    mc "I thought {i}you{/i} at least would understand."
    mc "Maybe I went a little too far..."
    $ style.say_dialogue = style.edited
    mc "But everything is normal. There is no need for concern at all."
    $ style.say_dialogue = style.normal
    mc "It's great to hear you call me a friend, however. I consider you guys my friends, too."
    y u112341 "Oh, well, perhaps I misjudged."
    y "Thank you for understanding. I think it's important to be able to say that kind of thing to people."
    y u115115 "You never know what someone is going through inside their own heads."
    "I nod in agreement."
    mc "I think that is very true."
    mc "You really are quite thoughtful. I can see why the others value having you here so much."
    y su3221 "Oh..."
    y "Y-You're making that up..."
    mc "No, I would never say that insincerely. Don't you know that about me by now?"
    mc "Thank you again for sharing today."
    y u222241 "Ah...Y-You as well."
    "Yuri hands me back my poem."
    y u224212 "It's been a pleasure exchanging poetry with you this week."
    y u221215 "I look forward to seeing what else you have in store for us."
    return

label finalmonika:
    scene bg club_day
    show monika u114212 at t11 zorder 2
    with wipeleft_scene
    m "I...wrote something special for today."
    m u114222 "Maybe you don't care. But I thought if anyone would appreciate it, it would be you."
    m u114112 "Did you...write anything?"
    "Something feels different about Monika. Her shoulders are slumped in a way I've never seen before."
    mc "I did."
    "I give her a poem. I don't check to see which one it is."
    "Monika's hands shake as she looks over the page."
    m u113242 "{i}I...can't even read it...{/i}"
    "Huh? What did she just say?"
    m u112231 "G-Good work. I'm, um, proud of how you've advanced in the club so far."
    m u11c124 "..."
    m u114112 "Here's my poem. Please read it carefully."
    stop music fadeout 1.0
    call showpoem(poem_m3, music=False)
    show monika u113322
    "Does she..."
    "...remember?"
    "I look up at Monika. She avoids my eye."
    "Her fists are clenched by her sides."
    "For all the heartbreak she's caused, never has Monika looked more like a scared, helpless girl."
    "Maybe I--"
    scene black
    play sound "sfx/glitch1.ogg"
    show s_kill_zoom zorder 3
    pause 0.1
    hide s_kill_zoom
    scene bg skill_superzoom
    pause .1
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause 0.25
    stop sound
    hide screen tear
    scene bg club_day
    show monika surp at i11 zorder 2
    pause 1.5
    show monika u113312
    mc "..."
    "A cold rage rises from the pit of my stomach."
    mc "You want help?"
    mc "You don't deserve it."
    $ style.say_dialogue = style.edited
    mc "Don't you understand yet?"
    mc "This place is your punishment."
    $ style.say_dialogue = style.normal
    m u1181a2 "N-No, please..."
    m "Whatever I did, I'm sorry, I'm s-so s-s-sorry..."
    show monika u11a1b2
    "Monika clutches at her chest and tears stream down her face."
    m u11a252 "M-Maybe I do deserve this. Maybe I deserve all of it."
    m "I-I feel so powerless, a-and I don't know w-why..."
    m u1171a2 "I d-don't care what happens anymore. I just c-can't bear to be alone..."
    "I feel a flicker of hesitation."
    "It is quickly doused."
    mc "It's too late for that now."
    m u11c1a3 "..."
    m u11a1b2 "{i}Please...{/i}"
    "Her voice is nothing but a whisper."
    m "[player]..."
    m u1171a2 "Or whatever your real name is."
    m "Don't do this to me."
    m u11a1b2 "I...I..."
    m u1141a2 "{i}I love you...{/i}"
    window hide
    pause 5
    show monika u11c1a4
    pause 2
    show monika u11c1b4
    pause 1
    mc "{cps=5}... ...{/cps}"
    show monika u1141a2
    mc "No one could ever love you."
    mc "Go away."
    show monika u1131b4
    "Monika crumbles with a final shudder, and the scene dissolves."

    scene black
    with Dissolve(4.0)

    pause 4

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/hxlpmx.txt")
        except: open(config.basedir + "/hxlpmx.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/hxlpmx.txt").read())

    call screen confirm("You have unlocked a special poem.\nWould you like to read it?", Return(True), Return(False))
    if _return:
        call expression "poem_special_snake"
        scene black with Dissolve(1.0)
    else:
        call expression "poem_special_snake"
        scene black with Dissolve(1.0)

    return

label finalnatsuki:
    scene bg club_day
    with wipeleft_scene
    "Natsuki is doing everything she can to avoid my gaze."
    "It really is up to me to say something. She's too stubborn to be the first to break the ice."
    "We've become fairly close these past few days. Surely she will come around if I step up and apologize..."
    mc "Natsuki?"
    show natsuki at t11 zorder 2
    n xu9152 "What do {i}you{/i} want?"
    mc "It's time to share poems...I thought that maybe--"
    n u227152 "Come on, what makes you think I'm interested today?"
    n "Do you want me to just pretend I'm not mad at you?"
    n u22s314 "As if."
    "She has a point..."
    mc "Look, I'm sorry about what happened. I really didn't mean to upset you."
    show natsuki u22s111
    "Natsuki peeks at me through the corner of her eye."
    mc "The truth is...I really like you."
    mc "Y-You know, in the friend sort of way..."
    mc "I haven't always been the best friend to people. It's something I feel really guilty about sometimes."
    mc "So I was trying to be as supportive to you as I could because I wanted us to become good friends."
    mc "But instead I guess I just ruined things."
    mc "So, I'm sorry. I can't promise it won't happen again, but I can promise that I only have the best intentions."
    mc "If you want me to leave you alone now, I will."
    "I start to walk away."
    n u114214 "W-Wait..."
    mc "Hm?"
    n u114234 "I..."
    n "Maybe I'm the one who should be apologizing."
    n u116214 "You didn't do anything that bad. You were clearly just trying to be nice."
    n "I didn't mean to overreact. But..."
    n u11s231 "People...aren't...usually so nice to me..."
    n u11s234 "And maybe I didn't know how to handle it."
    n "I want to be friends with you too."
    n xu4214 "So, I'm...I'm..."
    n xu4254 "{i}I'm sorry...{/i}"
    "Her apology is so quiet that I can just barely make it out."
    "But it is enough."
    mc "If that's the case, I'm willing to put it behind us if you are."
    mc "Do you want to share poems now?"
    n u113131 "Yeah, fine."
    n "Mine's a little embarrassing, but whatever."
    n u116214 "Just read it, okay?"
    call showpoem(poem_n3)
    stop music
    n u116114 "..."
    n "What?"
    n xu6214 "Why are you looking at me like{nw}"

    window hide
    show natsuki myghost
    show screen tear(50, 0.1, 0.1, 40, 80)
    play sound "sfx/glitch2.ogg"
    pause 0.5
    hide screen tear
    pause 3.5

    show vignette zorder 10:
        alpha 0.0
        linear 2.0 alpha 0.5

    play music justsayori
    window auto
    $ style.say_dialogue = style.edited
    n "{cps=30}I see what you are.{/cps}"
    $ style.say_dialogue = style.normal
    mc "Natsuki?? What the fuck is going on?"
    $ style.say_dialogue = style.edited
    n "{cps=30}Hell is a real place, [player].{/cps}"
    n "{cps=30}Where real people live out horrific realities.{/cps}"
    n "{cps=30}And demons are but angels of another name.{/cps}"
    $ style.say_dialogue = style.normal
    mc "Please, Natsuki, I'm scared."
    $ style.say_dialogue = style.edited
    n "{cps=30}The destiny of our world is upon your shoulders.{/cps}"
    n "{cps=30}But it seems you’ve chosen unwisely.{/cps}"
    $ style.say_dialogue = style.normal
    mc "W-Why can’t I see anything?"
    mc "Who {i}are{/i} you?"
    $ style.say_dialogue = style.edited
    n "{cps=30}You’ve sown the seeds.{/cps}"
    n "{cps=30}Now it is time to collect what you’ve wrought.{/cps}"
    $ style.say_dialogue = style.normal
    mc "Please, no!!"
    mc "It hurts..."
    mc "Help meeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeeee{nw}"
    stop music
    scene black
    play sound "sfx/gnid.ogg"
    pause 7
    stop sound

    pause 1

    return
