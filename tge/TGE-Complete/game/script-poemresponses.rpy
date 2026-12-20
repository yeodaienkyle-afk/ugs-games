label poemresponse_start:
    $ poemsread = 0
    $ skip_transition = False
    label poemresponse_loop:
        $ skip_poem = False
        if renpy.music.get_playing() and not (renpy.music.get_playing() == audio.t5 or renpy.music.get_playing() == audio.t5c):
            $ renpy.music.play(audio.t5, fadeout=1.0, if_changed=True)
        if skip_transition:
            scene bg club_day
        else:
            scene bg club_day
            with wipeleft_scene
        $ skip_transition = False
        if not renpy.music.get_playing():
            play music t5
    label poemresponse_start2:
        if chapter == 2 and poemsread == 3:
            $ monishowchoice = True
        elif chapter == 1:
            $ monishowchoice = True
        else:
            $ monishowchoice = False
        if poemsread == 0:
            $ menutext = "Whom should I share with first?"
        else:
            $ menutext = "Whom should I share with next?"

        menu:
            "[menutext]"

            "Sayori" if not s_readpoem:
                $ s_readpoem = True
                #if chapter == 1 and poemsread == 0:
                #    "I think I agree with you."
                #    "Sayori's opinion is the most important to me here."
                call poemresponse_sayori
            "Natsuki" if not n_readpoem:
                $ n_readpoem = True
                #if chapter == 1 and poemsread == 0:
                #    "Natsuki is a good choice."
                #    "She's already warming up to me after all."
                call poemresponse_natsuki
            "Yuri" if not y_readpoem:
                $ y_readpoem = True
                #if chapter == 1 and poemsread == 0:
                #    "I'm intrigued by Yuri as well."
                #    "She's the most talented one here and I know she's at least as nervous as I am."
                call poemresponse_yuri
            "Monika" if monishowchoice and not m_readpoem:
                $ m_readpoem = True
                #if chapter == 1 and poemsread == 0:
                #    "Really? Monika first?"
                #    "Fine. If that's your choice."
                call poemresponse_monika
        $ poemsread += 1
        if poemsread < 4:
            jump poemresponse_loop

    # Reset variables for next time
    $ s_readpoem = False
    $ n_readpoem = False
    $ y_readpoem = False
    $ m_readpoem = False
    $ poemsread = 0
    return

label poemresponse_sayori:
    scene bg club_day
    show sayori 1a at t11 zorder 2
    with wipeleft_scene
    $ nextscene = "ch" + str(chapter) + "_s"
    call expression nextscene
    return

label poemresponse_natsuki:
    scene bg club_day
    show natsuki 1c at t11 zorder 2
    with wipeleft_scene
    $ nextscene = "ch" + str(chapter) + "_n"
    call expression nextscene
    return

label poemresponse_yuri:
    scene bg club_day
    show yuri 1a at t11 zorder 2
    with wipeleft_scene
    $ nextscene = "ch" + str(chapter) + "_y"
    call expression nextscene
    return

label poemresponse_monika:
    scene bg club_day
    show monika 1a at t11 zorder 2
    with wipeleft_scene
    $ nextscene = "ch" + str(chapter) + "_m"
    call expression nextscene
    return

label ch1_m:
    $ todayspoem = "monika"
    m u112221 "Ah, hi [player]."
    m u114111 "I'm confused. Did you not write a poem for today?"
    mc "Of course I did. I have it right here."
    "I brandish the piece of paper in my hand."
    m u114223 "Y-You do? How strange."
    m u112222 "Well then, would you, um, like me to take a look at it?"
    mc "Sure."
    mc "Please let me know what you think."
    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/158.txt")
        except: open(config.basedir + "/158.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/158.txt").read())
    call showpoem(poem_mcm1)
    m u117111 "Oh my God..."
    m u114112 "{i}Is this...?{/i}"
    mc "I-Is something wrong?"
    m u113222 "..."
    m u112222 "It's, um, good. I like it."
    m u112232 "Haha."
    m u112112 "Well that should do it right? You still have to share this with everyone else now, don't you?"
    mc "Wait, you haven't shown me your poem!"
    mc "Don't we {i}all{/i} have to share?"
    m u114142 "Ah."
    m "So we do."
    show monika u11c222
    "Monika's poem trembles in her hands."
    mc "Monika, is something wrong?"
    m u112212 "W-Wrong??"
    m "Haha, what could be wrong, [player]?"
    m u112222 "Why would anything be wrong?"
    m u113224 "..."
    m u114112 "{i}R-Right?{/i}"
    mc "..."
    "I still haven't told Monika about my awakening."
    "I just...don't feel comfortable opening up to her yet. Not after what I saw her do."
    "What does she think is happening?"
    "It must be frightening that I'm going off-script."
    mc "Nothing is wrong."
    mc "I can read your poem now."
    m u113124 "..."
    m u113122 "Okay..."
    m u114112 "Here it is."
    call showpoem(poem_m1)
    mc "Wow. I like this a lot."
    m u114111 "You do?"
    mc "Of course!"
    mc "You're much better at this than I am."
    m u112221 "Ah...!"
    m "I wouldn't say that..."
    m "You write very genuinely."
    m u114222 "It's not a contest or anything..."
    mc "To be honest, I really like your style."
    mc "I think I can relate to it more than the other kinds of poems here."
    m u114311 "R-Really?"
    mc "Yeah, I love freeform!"
    mc "It can be a ton of fun to experiment with spacing and structure to create a visual effect."
    show monika u113312
    "Monika blinks at me."
    show monika u111351
    "She moves her hand to cover her face a little."
    m "T-Thank you..."
    m u111311 "I really tried to express myself with this poem."
    m "It means a lot to me to hear you appreciate it."
    m u11c322 "..."
    m "I'm not..."
    m u11a342 "{i}I'm not used to...{/i}"
    m "{i}...used to being...{/i}"
    mc "M-Monika, are you alright??"
    "Monika's face scrunches up and her lips quiver. It's as if she's holding something back."
    "I'm stunned. I never imagined seeing Monika so emotional."
    "It almost makes me worried about her..."
    show monika u11c252
    "She looks out the window and squeezes her hands together."
    m u112141 "You know [player], I think you have a lot of potential in this club."
    m u112112 "You seem more...aware than the others."
    m u112222 "If that makes sense..."
    m u114112 "It can be hard to be awake in the world all by yourself."
    m "But it may help if you aren't completely alone."
    m u113122 "..."
    m u114112 "Do you know what I'm saying?"
    mc "I, uh..."
    "It's clear what Monika is asking me."
    "Is this my chance to reveal everything?"
    "Can the two of us work together?"
    mc "..."
    mc "I'm sorry Monika, I'm not sure what you're talking about."
    mc "I think there's been a misunderstanding."
    "Monika's face falls."
    m u11c142 "Ah..."
    m "Nevermind."
    m u11c122 "..."
    m u212131 "T-Thank you for sharing today!"
    m u213222 "..."
    m u11c142 "..."
    mc "Y-You're welcome..."
    mc "Thank you for reading..."
    show monika at thide zorder 1
    hide monika
    "I couldn't do it."
    "I'm terrified of being alone..."
    "But..."
    "Accepting Monika's offer would feel like forgiving her."
    "And I..."
    "...I don't know if I'm ready for that yet..."
    return

label ch2_m:
    m u112222 "H-Hi [player]."
    m "Did you write another...special...poem today?"
    mc "I-I wrote a few..."
    mc "You can take a look at whichever one you want."
    "I place the two sheets of paper I have left on the desk in front of Monika."
    "She looks as though she's afraid to touch them."
    "She carefully picks both poems up."
    m u114112 "Oh...I see."
    m u114124 "How...studious."
    m u113122 "..."
    m u112212 "I-I wrote something for today too..."
    m u114352 "I worked a long time at this."
    m "It's very...heartfelt."
    m u112242 "S-So I hope you like it..."
    "I examine Monika's face."
    "She...She's just a girl..."
    "Please, help me [name]!!"
    "This isn't meeeee{nw}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    m "..."
    m u114212 "Here you go."

    window hide
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.25
    show vignette zorder 10:
        alpha 0.8
    show monika u336585 at face
    hide screen tear

    play music inter
    pause .5
    $ style.say_dialogue = style.edited
    "{cps=10}YOU WILL GIVE ME HER BLOOD.{/cps}{nw}"
    $ style.say_dialogue = style.normal
    stop music
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.15
    stop sound
    play music t5
    hide vignette
    show monika u115471 at i11
    hide screen tear

    pause .5
    m "..."
    mc "Hm. This is not a bad poem."
    mc "I mean, it's not {i}great...{/i}"
    mc "I can't say I understand what you were trying to do here. I honestly thought you'd do better than this."
    mc "But I suppose being president hardly means you have to be a good writer."
    mc "Oh well! I can't blame you for a bad start. I'm as new to this as you are!"
    m "..."
    $ style.say_dialogue = style.edited
    mc "You're such a failure. No wonder you're so alone."
    $ style.say_dialogue = style.normal
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.25
    hide screen tear
    mc "I look forward to seeing what you come up with tomorrow!"
    m "..."
    return

label ch1_s:
    $ todayspoem = "sayori"
    s "Hi [player], are you ready?"
    mc "I-I think so..."
    mc "Remember, this is my first poem..."
    mc "I've never really written before, and I only had one night, and--"
    s u222141 "Oh my God [player], it's fine!"
    s "Just give it to me already~"
    mc "O-Okay..."
    "I hand Sayori the sheet of paper."
    "My heart is pounding so hard that I'm almost afraid she'll hear it..."
    call showpoem(poem_mcs1)
    show sayori u114111
    "Sayori’s eyes widen."
    s u113131 "Oooh..."
    s u113111 "This isn’t what I was expecting at all."
    mc "Hehe, well..."
    mc "What do you think?"
    "I am surprisingly nervous."
    "I didn’t think I could be so concerned with Sayori’s opinion. She’s always so nice."
    "But after revealing part of my heart with this poem, it’s important to me that she likes it."
    s u116121 "Hmm, I’m trying to think of the word..."
    s u113111 "Solemn. It’s oddly solemn."
    s "This feels like a very personal poem. I think it’s about a certain feeling you’ve had, right?"
    mc "That’s...more true than you know."
    s u111112 "It means a lot to me that you would do so much for this activity."
    s u111122 "I was a little worried you wouldn’t take this seriously."
    s u111111 "But I can see now that I was wrong about that."
    s u111141 "It’s a good poem. It’s very freeform, but I kind of like that about it."
    s u111112 "Thank you, [player]."
    mc "Y-You're welcome, Sayori."
    mc "Thank you for reading."
    mc "But anyway, you brought a poem in too, right?"
    show sayori at h11
    s u222141 "Of course!"
    call showpoem(poem_s1)
    mc "Haha. That's cute."
    mc "You wrote this this morning, didn't you?"
    s u112222 "Ehh! Noooo..."
    s "Maybe a little..."
    mc "That's okay. I may have forgotten too if I wasn't so nervous about it."
    mc "Not wanting to disappoint you really motivated me though."
    s u123111 "H-Huh?"
    s u123122 "Really?"
    s "I should have tried harder at this then."
    mc "No!"
    mc "I'm sorry, I didn't mean to make you feel bad..."
    mc "Your poem is really nice!"
    mc "It's visual, in a very beautiful way."
    mc "You wrote about a moment that everyone experiences and takes for granted..."
    mc "But it's a moment that is truly special and worth cherishing."
    mc "That's what your poem means to me."
    s u124112 "..."
    s u125322 "[player]..."
    s u113312 "I don't know what to say."
    s "I expected you to think this was just a silly poem."
    mc "Have...Have I really made you think that's how I see you?"
    mc "I haven't been that awful, have I?"
    s u115112 "Hm?"
    s "Awful?"
    s u111112 "No, [player]. You're not awful."
    s "Thank you for the feedback on my poem."
    s u111122 "And...thank you for trying today..."
    mc "Ah..."
    mc "You're welcome, Sayori."
    return

label ch2_s:
    $ todayspoem = "sayori"
    mc "So, this poem I wrote..."
    mc "It may seem, I don't know, kind of weird."
    s u113111 "Huh? What do you mean?"
    mc "You see, I thought I would try emulating your writing style a little..."
    mc "I don't know if I did a good job or not. But it was fun to write."
    s u124212 "R-Really?"
    s u121322 "I see..."
    mc "Sorry, I just thought that I should explain..."
    s u111312 "I-It's okay, that sounds like a fun idea."
    s u112311 "Do you want to show me now?"
    mc "Y-Yeah, I do..."
    "Here goes..."
    call showpoem(poem_mcs2)
    show sayori u114131
    "Sayori's face slowly spreads into a grin as she reads my poem."
    s u122112 "Wow...I really really like this."
    s u121322 "I'm impressed, [player]."
    s "This is my favorite kind of poem, and you wrote it very well."
    mc "Ah, t-thank you..."
    "I look down and smile in relief."
    mc "Don't worry, I'm not going to start copying you or anything."
    s u111112 "I don't think you're copying me."
    s "You wrote this poem all on your own."
    show sayori u114222
    "Sayori lowers her head for a moment as she considers something."
    s u111222 "A-Are you showing this to everyone else, too?"
    mc "..."
    mc "I..."
    mc "I'm not. I only wrote this for you."
    show sayori u114111
    "Sayori looks up at me and her eyes widen."
    "My heart is beating faster all of the sudden."
    "I'm the first to look away."
    s u111312 "I see."
    s "Thank you for writing this for me."
    show sayori u111322
    "Sayori squeezes her hands together. She holds my poem close to her body."
    mc "Y-You can keep it!"
    mc "You know, i-if you want..."
    "I blurt this out without thinking."
    "Sayori is unable to contain her smile."
    s u122321 "If you're sure you don't need it, then..."
    s u121312 "I don't mind holding onto it for you."
    "She delicately folds the paper up and slips it into the side pocket of her bag."
    "My stomach feels like it's turning inside out."
    s u122312 "Here, you should read my poem now."
    mc "Oh!"
    mc "O-Of course, I've been looking forward to it."
    mc "You {i}have{/i} been doing a lot of bragging."
    s u111141 "Hehehe~"
    s u111111 "I only brag when I know I've earned it."
    "I take Sayori's poem and begin to read."
    call showpoem(poem_s2)
    show sayori u114111
    "My smile slips away."
    "It's...the same poem as last time."
    s u123112 "W-What's wrong? Don't you like it?"
    mc "Oh, yeah, it's really good. I'm super impressed."
    mc "I just was hoping--"
    mc "Er, I mean..."
    mc "I didn't expect you to write something so sad."
    s u125122 "S-Sad?"
    s u113111 "It's a little sad. I've been getting really in touch with my feelings lately..."
    s u113112 "Do you not like that kind of thing?"
    mc "..."
    "I don't know how to answer."
    s u115112 "..."
    s u115122 "[player]...do you really hate it that much?"
    mc "I-It's not that I don't like it. But it just seems completely unlike you."
    mc "I don't understand. What are you so sad about?"
    "Sayori's eyes droop to the floor."
    s "I'm sorry. I wouldn't have written this if I'd known it would upset you."
    s u111122 "Ehehe..."
    s u223112 "Do you only want me to write happy poems? I can do that."
    window hide
    pause 1.5
    stop music
    play sound "sfx/glitch1.ogg"
    scene bg skill_superzoom
    pause .05
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .5
    stop sound
    hide screen tear
    scene bg club_day
    play music t5
    window auto
    show sayori u223112 at i11
    "I feel a sickness in the pit of my stomach. My palms are sweating."
    "What did I do {i}wrong?{/i}"
    mc "Please don't apologize. I should be the one who is sorry."
    "I hand Sayori's back her poem."
    "I smile, but my expression probably looks more like a grimace."
    mc "It was insensitive of me to respond the way I did. I was only concerned for you and the way you're feeling."
    mc "I actually really like your poem. It came out good and you should be proud of it."
    mc "Much better than mine, in fact."
    "Sayori looks down at the paper in her hand. She lifts her head and gives me a small smile."
    s u111112 "I should be grateful to have someone so concerned about me."
    s u111141 "Don't worry about it [player]. I understand where you're coming from."
    mc "I'm serious, you don't have to pretend to write something happy just to please me."
    mc "Your--Your feelings are important to me, and you should express yourself however you like."
    s u116122 "..."
    s u111112 "Aw. That's sweet of you to say~"
    s u121111 "I promise to write something even better tomorrow, okay?"
    mc "Yeah...sure."
    show sayori at thide zorder 1
    hide sayori
    "Even as Sayori gives me a reassuring smile, I'm left feeling terrible about myself."
    "I was so sure I'd been helping. I thought I was able to keep Sayori away from her bad feelings."
    "And I didn't help the situation at all."
    "Sayori acted as if she was okay afterward, but I have a sinking feeling that I just made things even worse."
    return

label ch1_n:
    $ todayspoem = "natsuki"
    n u223132 "So, you actually wrote something, right?"
    mc "I actually did. See for yourself."
    call showpoem(poem_mcn1)
    show natsuki xu6134
    "Natsuki keeps quiet for a while. She rereads my poem, then reads it again."
    mc "Um, is it okay?"
    "I thought Natsuki would like something like this, but perhaps I misjudged her."
    n u213112 "[player], did you copy this from somewhere?"
    mc "What?? No! I wrote this last night!"
    mc "Come on, why are you so suspicious of me?"
    n u213155 "Look, you've been acting odd ever since you came here."
    n u213112 "You randomly joined a club with all girls."
    n "You're clearly not all that interested in literature."
    mc "Hey, I've been friends with Sayori since we were little kids."
    mc "We're literally closer to each other than anyone else."
    mc "You seem like you're good friends with her. Do you think we would be that close if I was the kind of person to plagiarize?"
    n xu3155 "Hmph. I don't know!"
    n xu3112 "You have to admit, it looks weird. Don't you have any guy friends?"
    mc "..."
    mc "Natsuki, I promise I wrote this poem. I don't have any ill intentions. Really."
    mc "Did you like it? I worked pretty hard on it."
    n xu6234 "..."
    n u223155 "Fine. Yes. It's a good poem."
    n u223112 "There. Are you happy?"
    n u113132 "God, how is it fair you wrote something like this right off the bat?"
    mc "Do you like it that much?"
    n xu3112 "Don't get a big head now. You're only a one hit wonder so far."
    mc "Thank you anyway. I was thinking of your opinion when I wrote it."
    mc "That means something to me."
    "My comment manages to knock Natsuki off her defensive stance."
    n u114114 "Y-You were?"
    n u116134 "..."
    n u113131 "Well, fine. You did a good job."
    n u114131 "...I guess."
    "She's only repeating herself now. It's probably up to me to keep things moving."
    mc "So can I read your poem now?"
    n u113113 "Oh..."
    n "Oh yeah..."
    n u113231 "You won't like it, but alright."
    mc "You don't think so? I'll take a look anyway."
    call showpoem(poem_n1)
    n 2q "Yeah..."
    n "I told you that you weren't going to like it."
    mc "Come on, I do like it."
    mc "Why are you so convinced I shouldn't?"
    n u113111 "It's not that you {i}shouldn't{/i}. I'm really great at writing."
    n u116134 "..."
    n u114131 "But most people just see it as cute or innocent. They don't appreciate the effort or meaning that goes into it."
    mc "Really? That seems short-sighted."
    mc "I suppose I can see how someone might think this poem is 'cute', but that's not the way it felt to me at all."
    mc "The subject matter is quite serious."
    mc "There's a deep meaning that is anything but cute."
    n u113123 "Y-Yeah!"
    n u113232 "I mean..."
    n xu4234 "That's what I was trying to portray..."
    mc "Do you really feel like that a lot?"
    show natsuki u114223
    "Natsuki's eyes widen and she begins to stammer."
    n "I-I..."
    n u115232 "..."
    n xu3155 "Hey!"
    n "You're getting awfully personal, aren't you?"
    mc "O-Oh, um--"
    n "We're discussing poems here. This isn't a therapy session."
    n xu3112 "Or do you want me to over-analyze everything you write too?"
    mc "...Sorry."
    "Natsuki frowns and glances over her shoulder."
    n xu9132 "..."
    n u113152 "Are we done here?"
    n u113131 "Thanks for sharing, I guess."
    n "Just don't forget to write something for tomorrow, okay?"
    mc "I-I won't..."
    show natsuki at thide
    hide natsuki
    "That went well..."
    return

label ch2_n:
    $ todayspoem = "natsuki"
    n u113131 "I hope you wrote something as good as yesterday."
    mc "Well..."
    "I look down at my paper. I'm suddenly having second thoughts."
    mc "I don't know if it's good. But I put a lot of myself into it."
    "Natsuki raises an eyebrow."
    n u113112 "Oookay..."
    n "Let's see it, then."
    call showpoem(poem_mcn2)
    n u114123 "..."
    n u114131 "Huh..."
    mc "Uh, what does that mean?"
    n u114132 "I...don't know..."
    n xu4234 "This isn't what I was expecting."
    n xu4214 "I didn't expect you to suddenly write something so...grim."
    mc "Oh..."
    mc "Does it seem grim to you?"
    n u113113 "I mean, yeah!"
    n u113134 "It's about someone who's...trapped, or something..."
    n "Or at least that feeling."
    mc "Do you not like it then?"
    n u116114 "I don't like it at all."
    mc "Oh."
    "My heart sinks."
    "And I worked so hard at this one..."
    "Maybe I'm wasting my time with this."
    n u224114 "Hang on. I didn't say it wasn't good."
    n u224134 "It's...good."
    n "I just don't like it. That's all."
    mc "I-I don't really know what that means..."
    mc "But I'll take it as a success."
    mc "What don't you like about it?"
    n xu6132 "I just..."
    n "I just don't, okay?"
    n xu6114 "I'm sorry."
    mc "No, don't be sorry."
    mc "It's good that you are being honest with me. I want to know how you really feel."
    mc "It takes a lot of guts to call it a good poem, even if you don't like it."
    mc "And I value your opinion. If you say it's good, then that means a lot to me."
    "Natsuki looks at her feet."
    n u116232 "..."
    n u114211 "Yeah, well..."
    n u113214 "Thanks. A lot."
    "She grips her poem tightly in her hand. I uncomfortably shift my feet."
    mc "May I read your poem now?"
    n u113113 "Oh! Yeah, of course."
    n "Here."
    call showpoem(poem_n2)
    n u112234 "N-Not bad, right?"
    mc "Wow, this is quite longer than yesterday's."
    n u123255 "Yesterday's was way too short..."
    n "I was just warming up!"
    n u124111 "I hope you didn't think that was the best I could do."
    mc "Hey, I liked that one."
    mc "But I did kind of expect you to step it up a little."
    mc "I can see the analogy you were using in this piece."
    n "Well, sometimes you can explain complicated issues with much simpler analogies..."
    n "And it helps people realize how stupid they're being."
    n u126112 "Like, anyone would agree that the subject of this poem is an ignorant jerk..."
    mc "Do you know a lot of people like that?"
    mc "I know we were talking about some of your old friends yesterday..."
    mc "Is this about them?"
    n u115122 "Hnn..."
    n u115132 "Well...not just those people."
    n xu3134 "There are a lot of jerks out there. It's not like I go around making friends with {i}all{/i} of them."
    mc "Of course not."
    mc "Do you feel judged by most people then? Even the ones you're not friends with?"
    n xu3255 "I don't know!"
    n xu3212 "Why are you asking these kinds of questions all of the sudden?"
    n xus334 "Way to get all 'Doctor [player]' on me."
    "Ouch..."
    mc "I was just trying to be understanding."
    mc "You don't need to get all defensive just because I'm talking to you."
    n u227112 "And what makes you think I even {i}want{/i} your understanding?"
    "Natsuki snatches her poem from my hands."
    n u125155 "I'm doing just fine on my own, thank you. I'm not a freaking child."
    n "I don't need your stupid pity."
    mc "Well fine. If you want me to leave you alone, I will."
    n xus314 "{i}Good.{/i}"
    show natsuki at thide zorder 1
    hide natsuki
    "Why does she have to be this way? I'm only trying to help."
    "I didn't have to do this. She can't possibly understand how hard this is."
    "...Have I already messed things up?"
    "We both need some time to cool down. I'll leave her alone for a little while."
    return

label ch1_y:
    $ todayspoem = "yuri"
    show yuri u113111
    "I fail to meet Yuri's eyes as I approach her."
    mc "H-Hey..."
    mc "I know you're probably nervous too, but would you mind if I read your poem first?"
    mc "I'm really sorry, but since this is my first time..."
    "My sentence trails off as my nerves overtake me."
    "If I'm going to take myself seriously as a writer, approval from Yuri is the real test."
    show yuri u124211
    voice "mod_assets/sound/voice/y.ogg"
    y "O-Oh?"
    show yuri su1221
    "Her face flushes as she hurriedly turns away."
    voice "mod_assets/sound/voice/y.ogg"
    y "Ah...I don't mind."
    voice sustain
    y u121335 "Y-You're going a long way for this club..."
    y "You know, writing a poem on your very first day..."
    y u121315 "If there's anything I can do to make you more comfortable, then I would consider it my duty."
    mc "Wow..."
    mc "Honestly Yuri, thank you."
    mc "This whole thing is really embarrassing..."
    mc "It means a lot to me that you've been so welcoming."
    y u223311 "..."
    y u221335 "I-I..."
    y "I'm glad..."
    y u224335 "...that you feel...I've been..."
    "Yuri falls quiet."
    "She looks down at her poem as if she's just remembered that she also has to share."
    mc "It's okay, I don't bite!"
    mc "I promise I'm more scared of doing this than you are."
    show yuri u221115
    "She smiles and gives a small nod before passing me her poem."
    call showpoem(poem_y1)
    mc "Oh my. That was very interesting."
    mc "Quite...sophisticated."
    y su3221 "Aha...Please, you don't have to say things like that."
    y su1212 "Y-You don't think it was too short?"
    mc "Not at all. In fact, it was very powerful at this length."
    y u221345 "T-Thank you..."
    "Yuri twists a lock of hair between her fingers."
    y u125115 "Believe it or not, I put a lot of thought into this piece."
    y u125111 "Sometimes the power in a poem is in its conciseness."
    y u125141 "But you can never be sure until someone else reads it."
    mc "Don't worry. This seems like a very thought out piece."
    mc "I like the eerie atmosphere you evoke."
    mc "Even though there are only a few lines, the feeling was very strong."
    y u113111 "Oh? Eerie?"
    y u125115 "Is that how it felt?"
    mc "A little. Was that unintentional?"
    y u125142 "Um..."
    y "I can't say for sure..."
    y "Maybe it's a feeling that I'm more comfortable with than most people..."
    y u115112 "So from an outside perspective it may appear 'eerie' in some ways."
    y u115115 "Does that make sense...?"
    mc "Huh. I think it does."
    mc "That's an interesting way to look at it."
    y u114121 "Oh!"
    y u121115 "I haven't even read your poem yet."
    y "Do you feel ready to share now?"
    mc "Yes, I think so..."
    call showpoem(poem_mcy1)
    show yuri u114121
    "Yuri's eyes widen as she scans the paper."
    y 2f "...Whoa."
    "She looks up at me."
    y u115111 "[player], I thought you said you had no experience with writing."
    mc "I really don't."
    mc "Having tried it, I'm thinking I may have a bit of a knack for it. But I've never written anything before last night."
    y u124121 "You...You haven't?"
    y u124145 "But...the way you write..."
    y "It seems like you thought this piece through very carefully."
    mc "Wow, that's very flattering."
    mc "Do you really see it as that unique?"
    y u115111 "No, it's not unique at all."
    mc "Oh..."
    "Yuri realizes what she just said and slaps a hand over her mouth."
    y u228335 "O-Oh my god, that came out so wrong!"
    y su2300 "I really didn't mean it that way...I'm such an idiot..."
    mc "Hey, Yuri, it's alright, really."
    mc "I'm sure you have good reasoning."
    mc "I'd love to hear your criticisms, they will help me improve."
    y su2212 "Uu..."
    y u225245 "Well...I'm glad to hear that..."
    y u225277 "Still, it was extremely careless of me to speak that way. I'll try to do better in the future."
    y u224255 "{i}Ahem.{/i}"
    y u115111 "The poem is certainly its own thing. But it falls for a common pitfall among new writers."
    y "It seems like you tried to emulate someone else's style. So while the idea is your creation, it lacks a voice of its own."
    y u125172 "It's that individual voice that gives a good poem its power."
    y u115142 "Of course, that takes a lot of time for a writer to develop."
    y u111115 "You should certainly be proud of this piece. I'm very impressed, to be honest."
    "It's really something to hear Yuri speak once she has a firm hold on a topic."
    "The confidence and power that resonates from her is intoxicating."
    mc "Well thank you. You clearly know writing very well, so your praise is meaningful to me."
    y u225255 "Y-You..."
    y su1222 "{i}...don't meant that...{/i}"
    "Yuri turns away as the colors in her cheeks deepen."
    "Then, she seems to remember something."
    y u125144 "This subject matter..."
    y u125111 "What is it that inspired you to write this?"
    mc "Ah...how do I explain this..."
    mc "I'd say I was thinking about inspiring others, rather than being inspired myself."
    mc "I enjoy poems that do that for people. Isn't that one of the highest purposes writing can have?"
    mc "So I wanted to try my hand at creating something that makes people think."
    y u123144 "I see."
    y u122241 "It is certainly very...hopeful."
    y u111211 "If you wanted to make people think...well, you've succeeded with at least one person."
    "I can't help but smile just a little at that comment."
    mc "That's...very good to hear."
    y u111171 "Still. You should work to develop an independent style."
    y u111111 "Your writing will flourish because of it."
    y "But if you write this well as a first attempt, I look forward to seeing what you can do in the future."
    "I look down at the sheet of paper in my hand."
    "Not too long ago I had been confident in this poem. Now, I'm not so sure."
    "I worked really hard on this..."
    mc "You've given me a lot to think about."
    mc "Thank you for your honest criticism. If today's poem fell short, then I will do better tomorrow!"
    y u121161 "Huhu..."
    y u121211 "So enthusiastic."
    y u121215 "Just do your best. That's all you can do as a beginner."
    return

label ch2_y:
    $ todayspoem = "yuri"
    "I tightly grasp my poem in my hand as I approach Yuri."
    "She seems to pick up on my trepidation immediately."
    y u112115 "Still nervous to share, I see..."
    mc "Ahaha...Maybe a little."
    mc "I've spent a lot of time on this one."
    y u112111 "I don't mind sharing first again."
    y "If that would make you more comfortable."
    mc "I would appreciate that."
    "Even though I already know what it says..."
    call showpoem(poem_y2)
    show yuri u121171
    y "Um..."
    y "I was a little more daring with this one than yesterday's..."
    mc "I can see that."
    "Rereading her poem, its meaning all but slapped me in the face. It's hard to believe I didn't see it upon my first reading."

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/x.txt")
        except: open(config.basedir + "/x.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/x.txt").read())

    play music hb fadeout 2.0
    show vignette zorder 3:
        vignettefade(0)
    "An image flashes in my mind."
    "Cuts so deep, and so much blood spilling out..."
    "Can I really pretend that I don't know?"
    stop music
    play sound "sfx/glitch2.ogg"
    show yuri glitch
    pause 0.2
    hide vignette
    stop sound
    show yuri u127315
    pause .5
    play music t5
    y "[player]? A-Are you alright?"
    "I shake my head to clear my thoughts."
    mc "Fine. I'm fine."
    mc "Sorry, I zoned out a little...anyway."
    mc "This poem is more narrative driven. Like you're telling a small story."
    y u125345 "T-That's right..."
    y u114111 "It's a bit closer to my preferred writing style..."
    y u111111 "Using the poem as a canvas to express vivid imagery, and conveying emotions through them."
    mc "I see."
    mc "The poem feels very metaphorical..."
    "I swallow back a lump in my throat."
    "How should I word this...?"
    mc "What I'm wondering is..."
    mc "Is the story in this poem based on real events?"
    mc "A-Are you the subject of the poem?"
    y u127355 "I...um..."
    "My question seems to make Yuri uncomfortable."
    y u122345 "It--that is..."
    y u125345 "It's hard to say..."
    y u122315 "You know, with how...metaphorical...it is."
    mc "R-Right..."
    y u125112 "I-I think it's something that different people can relate to in their own way."
    y u125111 "I suppose it relates to certain things about myself that I usually keep private."
    y "Writing about them is a rare opportunity to share with others."
    "Yuri's body language is very guarded."
    "Her eyes trail the outline of a nearby desk."
    mc "Why do you keep them to yourself?"
    y u225245 "Be...Because..."
    y "They're embarrassing..."
    y "And people would make fun of me."
    y u125115 "Don't you have anything like that, [player]?"
    mc "I...don't know."
    mc "But I wouldn't make fun of you for it."
    y u125141 "Ah, that's..."
    y u111115 "Kind of you to say."
    "I shuffle my paper in my hand."
    mc "Would you like to read my poem now?"
    y u115121 "Oh! Yes, of course."
    y u111111 "Let's see what you've written for today."
    call showpoem(poem_mcy2)
    y u124121 "...{i}ohh{/i}..."
    "A small breath escapes Yuri's lips as her eyes graze the final line."
    "I clear my throat and her body tenses up."
    mc "Wh-What do you think?"
    y u228321 "Good! It's good!"
    y u227345 "Oh God, I just yelled at you, didn't I..."
    mc "Yuri, are you okay?"
    "She takes a deep breath."
    y u225175 "Fine. I'm fine."
    y u125145 "Sorry, I don't know..."
    y u113144 "Anyway."
    y u115111 "You rhymed in this one."
    mc "Yeah, I was experimenting with it."
    mc "I admired the poem you wrote yesterday, and I wanted to do something that also had a somber note."
    mc "As I wrote, the rhymes kind of...came to me. And they just felt right."
    y u111111 "Mhm. I'm not a believer in relying on rhymes to add to the meaning of a poem."
    y u111172 "If the message is powerful, it should stand on its own."
    y u113111 "But the rhymes in your poem enhance it quite nicely, I feel."
    y "The scheme is concise, which gives the rhymes more punch."
    y u124245 "And the..."
    y "...final line..."
    y u124273 "...lands very well."
    "She says that very cautiously."
    mc "You would say it's an improvement over yesterday? That's very relieving to hear."
    y u115121 "Oh yes! To be honest, I'm very impressed."
    y u115111 "It felt like you're perhaps finding your own unique style."
    y u112341 "I just...didn't expect that to happen so quickly."
    mc "Well I'm getting good advice."
    mc "I'm getting the impression that I can learn a lot from this club."
    y u124273 "Mm..."
    y u122271 "If that is how you feel about your experience here so far, then I am very glad."
    y "I hope you are feeling most welcome with us."
    "Yuri holds out my poem to hand it to me. Her eyes drift toward the page and she frowns."
    y u124243 "G-Great work today."
    y "I hope you are just as surprising tomorrow."
    mc "That's a lot of pressure, but I will do my best."
    mc "Thank you again for your feedback."
    return
