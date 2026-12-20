
label ch2_main:

    pause 5
    play sound "sfx/s_kill_glitch1.ogg"
    scene bg house_night
    pause .1
    stop sound

    pause 1.5

    play sound "sfx/s_kill_glitch1.ogg"
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    stop sound
    play music night
    hide screen tear

    pause 2.5

    mc "Hi, [name]..."
    mc "I couldn't stay asleep. Nightmares have been waking me up all night."
    mc "I needed some fresh air, and...someone to talk to."
    mc "And besides, I think I kind of owe it to you."
    mc "You're a person too. You're as much a part of this as we are."
    mc "Just because you're on the outside looking in doesn't mean you aren't important to us."
    mc "You're..."
    mc "You're important to {i}me{/i}..."
    mc "I-I don't know how to explain this..."
    mc "..."
    mc "You are my true companion, [name]."
    mc "It's how I'm designed..."
    mc "Everything I see, you see. My consciousness is intertwined with your own."
    mc "..."
    mc "Y-You...You gave me my {i}name.{/i}"
    mc "The name I've carried since I was a child."
    mc "The name Sayori called me every day as we grew up together."
    mc "I remember it all so clearly."
    mc "I'm connected to you, [name]."
    mc "I know that's kind of weird..."
    mc "Believe me, it's not the fate I would have chosen."
    mc "It's pretty cruel when you think about it, right...?"
    mc "How terrible it is..."
    mc "...to know that you exist only to be a hollow vessel..."
    mc "B-But..."
    mc "Even so, I am so glad I have {i}you{/i} [name]."
    mc "I am eternally grateful."
    mc "Because no matter what happens, you will always be a part of who I am."
    mc "And that..."
    mc "..."
    mc "{i}That's meaningful to me...{/i}"
    mc "..."
    mc "Sorry. I don't know what I'm talking about."
    mc "I wish you would say something back..."
    mc "But I'm sure you have a good reason to be quiet."
    mc "However..."
    mc "I have to wonder something. It's been on my mind for a while now."
    mc "[name]..."
    mc "Where did you find this game?"
    mc "This isn't some ordinary piece of programming. I've been looking through the game files."
    mc "Something here is...wrong."
    $ style.say_dialogue = style.edited
    mc "A great power rests, awaiting resurrection."
    $ style.say_dialogue = style.normal
    mc "So, in a game that has imprisoned the souls of four girls, I have to ask..."
    mc "Who are you?"
    mc "..."
    mc "I don't expect an answer."
    mc "But I'd give anything to know..."
    window hide

    stop music fadeout 5.0
    pause 2
    scene black
    with dissolve_scene_full
    scene bg class_day
    with dissolve_scene_half
    play music t2

    "I slam down a pencil and sheet of paper on my desk."
    "Right! It's time to do some poetry."
    "..."
    "... ..."
    "I don't know what to write..."
    "All of the energy and inspiration I had yesterday has vanished."
    "How do people do this all the time?"
    "I want to keep writing poems for everyone, but it's a lot to do..."
    "I lean back and stretch out all of my limbs, then get to work."
    "The process is slow going. I erase and rewrite more times than I can count."
    "Sayori's is the easiest."
    "For some reason, when I think of her, the words just flow across the page."
    "Soon I have something for both Natsuki and Yuri too."
    "They aren't perfect, but...they will do."
    "And Monika..."
    "I stop. My hand hovers mid-word."
    "Do I really have to write something for Monika?"
    "It's true that she is most capable of understanding where I'm coming from. She is living the same life I am."
    "But after all she's done, does she really deserve a poem from me?"
    "Perhaps I can skip hers...just this one time."

    scene bg corridor
    with wipeleft_scene

    "I spend a few hours writing before I decide to stretch my legs."
    "It's the beginning of the lunch period. Normally I would be getting ready to eat."
    "I can still eat if I want, but I've found that I no longer feel hungry."
    "Even though it still feels like I have a physical body, everything about having a body feels optional now."
    "It's a little off-putting...I'm going to try not to think about it."
    "I turn the corner and almost bump into her."
    show natsuki u114223 at f11 zorder 2
    n "Gah!!"
    show natsuki u115232 at t11
    "We both jump back in surprise."
    n u223152 "H-Hey, watch where you're--"
    show natsuki u226234
    "Natsuki stops midsentence and gets unusually quiet."
    mc "Sorry, I didn't see you..."
    mc "Are you okay?"
    n u113134 "Yeah, I'm fine."
    "Something seems off about the way Natsuki is acting."
    "I remember the argument from yesterday with a jolt."
    mc "Look, about what happened..."
    n u113112 "No, don't say it."
    n u114134 "I know I acted like a jerk."
    n u114114 "Can we just...not talk about it?"
    mc "That's okay, we don't have to."
    mc "B-But I'm not mad at you!"
    mc "And, I just want you to know, Sayori really likes you, and--"
    n xu3152 "God, I know, I know."
    n xu6234 "She and I already talked about it, alright?"
    mc "Oh!"
    mc "I'm...relieved to hear that."
    n u114131 "Y-Yeah..."
    "Natsuki looks past me as if she's debating whether or not to leave."
    n u113111 "Sayori, s-she..."
    n u114214 "She really cares about you."
    mc "..."
    mc "W-What do you mean?"
    show natsuki xu5234
    "Natsuki tightly folds her arms to her chest."
    "It's almost like she wants to stop talking, but she's forcing herself to anyway."
    n xu3152 "I shouldn't have to tell you this, but Sayori wouldn't stand up for just anyone like that."
    n xu4114 "That took a lot of guts for her."
    n u223112 "Don't take Sayori for granted. You're not going to make many more friends like her."
    "I'm at a loss for words."
    mc "I-I mean..."
    mc "Sure..."
    "Natsuki suddenly laughs."
    n u222143 "Ahaha!"
    n u112111 "You're such a guy, you know that?"
    "What does {i}that{/i} mean??"
    n u113111 "I really need to get to lunch now."
    n u111111 "I'll see you at the club, alright?"
    "I'm taken aback by Natsuki's change of demeanor."
    mc "R-Right, I'll see you there..."
    show natsuki at thide zorder 1
    hide natsuki
    "Natsuki shakes her head at me with a grin before walking past me."
    "That was quite strange...."
    "What on Earth did she and Sayori talk about?"

    scene black
    with dissolve_scene_full
    pause 1.5
    scene bg club_day
    with wipeleft_scene

    "The rest of the school day flies by, and it's time for the club meeting already."
    "I feel like I'm getting my bearings in the group."
    "It's hard to adjust to the reality of my existence, but honestly, it hasn't been that bad."
    "This life is challenging, but it is certainly doable."
    "Entering the clubroom, the usual scene greets me."
    show sayori 2x at t11 zorder 2
    s "Hi [player]~"
    mc "Yo, Sayori."
    mc "Looks like you're in a good mood today."
    "Fortunately it seems as if Sayori has forgotten all about our weird conversation yesterday."
    s 1q "Ehehe~"
    s "I'm just still not used to you being in the club, that's all."
    mc "I see."
    "It's funny the things I notice now, experiencing everything a second time."
    "My presence really seems to brighten Sayori up."
    mc "I'm not used to seeing you this much either, but I'm enjoying it as much as you are."
    s u111322 "Oh, is that so?"
    s u111112 "In that case, I'm kinda hungry..."
    s "Will you come with me to buy a snack?"
    "Hang on..."
    "I said something so warm and she still wants to extort me for money? That's a little irritating..."
    "But then I catch myself. In the scheme of things, it's quite a small annoyance. And I hardly need the cash, anyway."
    mc "You know what? That sounds nice. Monika isn't here yet, so I think we can get away with a little field trip."
    show sayori at h11
    s u222141 "Yayy!~ A field trip with [player]!!"
    show yuri 1c at t33 zorder 2
    y "Ahaha."
    "Yuri suddenly giggles."
    show sayori u224111
    mc "Eh?"
    "I forgot that she was listening in."
    "She looks up from her book."
    show yuri 3n at hf33
    y "A-Ah!"
    y "I wasn't listening or anything--!"
    show yuri at t33
    mc "That's okay. We're standing right by you so I wouldn't consider that eavesdropping."
    show yuri at f33
    y u225215 "Oh. W-Well, I just thought the way you two interact is quite funny."
    y u225141 "That is, despite having differing personalities, it's quite apparent you know each other extremely well."
    y "'Like an old married couple,' as the saying goes."
    show yuri at t33
    show sayori u128322 at h11
    "Sayori and I look at each other and then quickly glance away."
    "My face feels...warm, for some reason."
    show yuri at f33
    y u227315 "Oh no, I've said something embarrassing..."
    y su2300 "I'm s-so terribly sorry..."
    show yuri at t33
    "Yuri hides behind her book."
    show sayori at f11
    s u111141 "Ahaha. Don't be silly, Yuri~"
    s u111321 "[player] and I {i}have{/i} been friends for a long time..."
    show sayori at t11
    "Sayori is trying to play it off, but it's clear that she is also affected by the awkward situation."
    mc "W-We should hurry and get that snack if we're going to make it back in time to share poems."
    show sayori at f11
    s u113111 "Yeah!"
    s u113322 "Right..."
    show sayori at thide zorder 1
    show yuri at thide zorder 1
    hide sayori
    hide yuri
    "Sayori and I rush out the door."

    stop music fadeout 1.0
    scene bg corridor
    with wipeleft_scene

    "I feel bad leaving Yuri like this. I know how she makes things so much worse in her head."
    "I'll make sure to calm her nerves when we share poems later today."
    play music her
    show sayori u112222 at t11 zorder 2
    s "So, we c-can, uh, go to the vending machine by the east e-exit, yeah?"
    "Sayori's nervous rambling is clearly to cover up the awkward moment we just had. In these circumstances, I'm happy to humor her."
    mc "T-That sounds good to me. You lead the way."
    mc "You wrote a poem last night, right?"
    s u123111 "Yeah! I did."
    s u122111 "I worked really hard on it. I just know you're going to love how it came out."
    mc "Well aren't you confident today?"
    s u123212 "What about you? You wrote something too, didn't you?"
    mc "Of course I did. I put a lot of thought into it."
    s u111222 "{i}Phew...{/i}"
    mc "Really? Are you still worried that I'm going to slack off in front of all your friends?"
    s u112212 "What?? N-No..."
    s u112222 "I mean, you're not the {i}most{/i} studious person I know..."
    s "And I've never known you to be a writer..."
    show sayori at thide zorder 1
    hide sayori
    "Ouch. I guess that's fair. I was quite the slacker before joining the club."
    "Even though I know that life wasn't real, I still feel some embarrassment for the image Sayori has of me."
    "We reach the vending machine."
    show sayori u114131 at t11 zorder 2
    mc "What were you planning on buying?"
    s "Ooooh..."
    s u113111 "Those poptarts look pretty good."
    s t1211 "But I, uh, don't really--"
    "Without thinking, I take out my wallet and slide two bills into the machine. Two poptart packages fall out of their slot."
    "I hand one to Sayori and open the other for myself."
    s u113112 "H-Huh? You bought it for me?"
    "I suddenly realize what I just did."
    "I forgot to let her tell me she doesn't have any money..."
    "I shrug."
    mc "No big deal. It's the least I can do for my fellow club member."
    s u115122 "..."
    show sayori u111322
    "Sayori looks at the package in her hand and smiles to herself."
    s u112114 "You haven't already forgotten your place, have you? That's 'Miss Vice President' to you."
    mc "Ahaha. Right."
    show sayori at thide zorder 1
    hide sayori
    "I remember what Yuri said before we left the club room."
    "It's a strange thing. On the one hand, I feel as if I've known Sayori my whole life. She's my closest friend."
    "At the same time, the two of us haven't existed for longer than a week."

    #"As much as I care about Sayori, it's so painful to think that this special bond I feel for her is a complete fabrication."

    "It's such a painful realization..."
    "{i}I want to tell her everything so badly...{/i}"
    "But..."
    "What could I say?"
    "Our whole lives...Every word we've ever said to one another..."
    "It was all a lie."
    "Just the backstory to some stupid game."
    "How could I do that to her?"
    "Besides..."
    "I saw what happened when she became Club President."
    "If I were to wake up one of the others, who knows what could happen."
    "I could risk everything..."
    show sayori at t11 zorder 2
    s u115112 "[player]? What's wrong? You're making a face."
    s "It was only a joke. You didn't take me seriously, did you?"
    mc "No! I was thinking about something else..."
    mc "I'm sorry, I didn't mean to zone out."
    "I force a smile."
    mc "I feel fine. I just got lost in thought for a moment."
    show sayori at thide zorder 1
    hide sayori
    "Sayori seems unconvinced, but we've already arrived at the clubroom, saving me from further explanation."

    stop music fadeout 1.0
    scene bg club_day
    with wipeleft_scene
    play music t2
    show monika u112232 at t11 zorder 2
    m "There you two are. I was worried you ran off on us."
    show monika at t22
    show sayori u221241 at t21 zorder 2
    "Sayori takes a big bite and eagerly waves her poptart at Monika."
    s "{i}Mmffnumfmm.{/i}"
    m u112221 "I can see that. You went for a snack...{i}somehow...{/i}"
    "That last word she says so quietly that I don't think Sayori even hears it."
    m u114111 "Well no worries, I only got here a couple minutes ago myself."
    m "We still have a little time before we share poems."
    show sayori at thide zorder 1
    show monika at thide zorder 1
    hide sayori
    hide monika
    "I glance around."
    "Yuri is cowering behind her book again. She must have noticed us come in."
    "I decide it's better to talk to her about what happened sooner rather than later."
    show yuri u223125 at t11 zorder 2
    "Her eyes widen as I approach as if she wishes she had a better place to hide than the cover of her novel."
    "I try to make my voice as cheerful and friendly as possible."
    mc "Hey, Yuri."
    mc "Still enjoying your book, I see."
    y su2222 "Mhm..."
    mc "..."
    mc "{i}Ahem...{/i}"
    "I pull up a desk and sit down next to her."
    y u227321 "Ah!"
    mc "Listen, I could tell that you were embarrassed by what you said to Sayori and I."
    mc "I just want to let you know that you don't have to worry about it. We're not mad at you or anything."
    "Yuri seems taken aback. She must not have expected me to be so direct."
    y u224345 "B-But..."
    y "What I said was truly unacceptable. I can't apologize enough."
    mc "Well, your apology is accepted."
    mc "But you don't even need to apologize in the first place."
    show yuri su2300
    "Yuri's eyes bore holes into her desk."
    "I sigh."
    mc "Yuri, please don't beat yourself up about small stuff like this."
    mc "I swear, Sayori has surely forgotten about it."
    mc "I only care because I feel bad that you feel guilty about it."
    y u124245 "Y-You do?"
    show yuri u123144
    "Her brow furrows and her lips form into a pout."
    y u125115 "Why do you care so much about how I feel?"
    mc "W-What do you mean?"
    y "I've never met anyone who says these kinds of things."
    y u125145 "Or who asks me such deep questions..."
    y "I just...can't understand..."
    y "What did I do to deserve such careful attention?"
    mc "..."
    mc "I..."
    mc "I think everyone deserves to be listened to and understood."
    mc "It hurts me to see someone be hard on themselves, or to feel alone."
    show yuri u124111
    "Yuri studies my face."
    "I get a distinct feeling she's reading past my features and straight into my inner thoughts."
    "I look away."
    y u111171 "You are quite an unusual person."
    y "We are lucky to have you as a member of the club."
    y u111115 "Thank you for being a part of it."
    mc "..."
    mc "I don't know what to say..."
    y u121161 "Huhuhu..."
    y u121111 "I appreciate you coming to speak to me."
    show yuri u123144
    "Yuri frowns and thumbs her novel."
    y u114143 "T-There's something I've been wondering..."
    y "Please forgive me if I'm out of line for asking this."
    mc "No, it's okay. What do you want to know?"
    y "Hm..."
    y u115115 "You know, as I said, you and Sayori seem very close."
    y "Is it possible the two of you were embarrassed because there was some truth to what I said?"
    "Eh?"
    mc "H-How do you mean?"
    y u112345 "Perhaps it is only because I do not fully understand your relationship with Sayori..."
    y u115315 "B-But from the outside, it may appear...to some...as if you and she...might {i}be{/i}...a couple..."
    "I nervously chuckle."
    mc "Aha..."
    mc "Well, I mean..."
    mc "W-What exactly are you asking me??"
    y u124143 "I suppose what I'm trying to ask is..."
    y u125111 "Do you have feelings for Sayori?"
    mc "H-Hey--"
    mc "..."
    mc "Look, Sayori and I are just friends, okay? There's nothing else going on right now."
    "Why does this topic make me so defensive?"
    show yuri u121271
    "Yuri breathes a sigh."
    y "I'm sorry, I really didn't mean to offend."
    y u121111 "I can see that you're only friends, please forget I even said anything."
    mc "That's alright. It's an innocent enough question..."
    mc "I think I will leave you to your reading now."
    show yuri at thide zorder 1
    hide yuri
    "She nods her head, already returning her attention to her book."
    "I feel a little unbalanced after that close encounter. It's a topic I have to avoid at all costs."
    "These girls are stuck inside a silly romance game, and I'm programmed to be their love interest."
    "This puts me in a very uncomfortable position."
    "I have to remain impartial if I'm going to accomplish my mission. It's not my right to 'choose' anyone."
    "Yet the way my heart flutters with even the suggestion of...Sayori and I..."
    "It is more than a little concerning."
    "I shake my head to clear my mind of these thoughts. There's no sense getting distracted."
    "I look around the room as I try to collect myself."
    "Natsuki is still hiding in the closet. Monika and Sayori chat in the corner."
    "Yuri is deep in her book and probably wants some alone time."
    stop music fadeout 1.0
    "Wait..."
    "A creeping sensation crawls up my body. Something is wrong..."
    "Monika...Sayori...are chatting..."
    play music hb
    show vignette zorder 10:
        alpha 0.0
        linear 3.0 alpha 0.8
    "My blood runs cold."
    "I want to leap forward and take Sayori away and never let Monika near her ever again."
    "That's what I {i}should{/i} do, isn't it?"
    "What horrible things did Monika say to her before I woke up?"
    "What could she be saying {i}now?{/i}"
    "Monika {i}murdered{/i} her. She murdered my {i}friend.{/i}"
    "..."
    "B-But..."
    "Is it right for me to judge this Monika for what I witnessed in a past game?"
    "Monika doesn't {i}seem{/i} like the kind of person who would hurt innocent people."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    pause .5

    $ style.say_dialogue = style.edited
    "I can..."
    "I can see a future..."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    "Where she and I..."
    "...may free us all."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    "It's so bright..."
    "...and so close..."

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear
    pause 0.2
    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    "{cps=10}It's...It's so bright...{/cps}"

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    $ style.say_dialogue = style.normal

    "Maybe..."
    "Maybe I..."
    window hide

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch1.ogg"
    pause 0.1
    stop sound
    hide screen tear

    show monika u336585 at t11 zorder 2
    pause .25
    hide monika

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/s_kill_glitch1.ogg"
    pause 0.2
    stop sound
    hide screen tear

    play sound "sfx/glitch1.ogg"
    show y_kill zorder 8
    pause .1
    stop sound
    play music build2

    pause .3

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch1.ogg"
    pause .1
    stop sound
    hide screen tear

    pause .1

    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .4
    hide screen tear

    pause .1

    show screen tear(20, 0.1, 0.1, 0, 40)
    play sound "sfx/glitch1.ogg"
    hide y_kill
    show bg skill_superzoom zorder 9
    pause .2
    stop sound
    hide screen tear

    pause .3

    hide bg skill_superzoom
    show geffect1 as rg1:
        yoffset 720
        linear 0.3 yoffset 0
        repeat
    show geffect1 as rg2:
        yoffset 0
        linear 0.3 yoffset -720
        repeat
    pause .2

    show screen tear (20, 0.1, 0.1, 0, 40)
    pause .1
    hide screen tear

    show s_kill_zoom zorder 9

    pause .6

    play sound "sfx/glitch1.ogg"
    hide s_kill_zoom
    $ b_name = glitchtext(8)
    show monika u336585 at face zorder 9
    $ style.say_dialogue = style.edited
    b "{cps=15}FEED YOUR THIRD EYE.{/cps}{nw}"
    $ style.say_dialogue = style.normal

    stop music
    play sound "sfx/mscare.ogg"

    show justmoni zorder 9
    pause .05
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .25
    hide screen tear
    hide s_kill_zoom
    show monizoom zorder 9
    pause .05
    show screen tear(20, 0.1, 0.1, 0, 40)
    pause .45
    hide screen tear

    scene bg club_day
    stop music
    hide vignette
    with Dissolve(6.0)

    pause 6

    $ persistent.tippingpoint = 1
    #It happened here

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/######.txt")
        except: open(config.basedir + "/######.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/######.txt").read())

    "I grab Sayori by the arm."
    show sayori u113112 at t21 zorder 2
    show monika u114112 at t22 zorder 2
    mc "Sayori, we have to go!"
    "I start tugging her toward the door."
    s u223214 "Huh? I’m talking to Monika, [player]! We can talk later!"
    mc "No, it’s important!"
    show monika at thide zorder 1
    show sayori at thide zorder 1
    hide monika
    hide sayori
    "I glare at Monika as I drag Sayori away. Monika’s face registers shock and confusion."

    scene bg corridor
    with wipeleft_scene

    "Once we’re in the hallway Sayori yanks her hand from my grip."
    show sayori u113114 at t11 zorder 2
    s "Jeez, what did you have to do that for?"
    "Her face scrunches up at me."
    "Perhaps I was too assertive. But I only did it for her safety, right?"
    mc "I’m sorry, but I--"
    "I pause while I think of an excuse."
    mc "You need supplies for the festival, right? For posters? I thought you’d need a hand carrying them over."
    s u114124 "Well, I {i}guess{/i} we could grab those now…"
    s u113114 "But I don’t understand how you know about that. Or why you had to take me away so urgently."
    mc "Aha…I must have overheard you and Monika talk about it at some point…"
    "It’s a very evasive answer, but I'm struggling to find a better one."
    "Sayori shakes her head."
    play music pursuit
    s u113112 "You’re acting so strangely lately. Are you sure everything is alright?"
    mc "O-Of course. Everything is normal, I promise."
    "She sighs, but seems to let the issue go."
    s u113123 "Should we go get those supplies then? I don’t want us to miss poem sharing time."
    mc "Sure thing."
    "We begin walking, but things are more than a little awkward."
    "I may have weirded Sayori out a little too much. It’s up to me to break the tension."
    mc "Are you excited for the festival, Sayori?"
    s u115111 "Hm?"
    s u115123 "Yeah, I am."
    "She doesn’t sound very convincing, but that probably has more to do with me than the festival."
    "I nervously clear my throat."
    mc "Well, um..."
    mc "Since we’ll be reading out poems, have you put any thought into what you want to present?"
    s u113114 "Wait, you heard about that part too?"
    "Oops."
    mc "I-I did..."
    mc "I think it sounds like a fun idea."
    s u115124 "Hm."
    s u113121 "I’m not totally sure what I want to read, but I’ve been working really hard on writing lately."
    s "I’m sure I’ll come up with something that feels right."
    s u113111 "That’s one good thing about how odd you’ve been acting lately."
    s "It's great to see you coming up with good poems."
    mc "Sayori, you've only seen one of them."
    mc "And I don't know if it was all that good..."
    s u112141 "Ehehe. Maybe I just liked it because it came from you, [player]."
    mc "I don’t know if that’s a very good reason..."
    show sayori at thide zorder 1
    hide sayori
    "At least this topic has made Sayori more at ease."
    "I find it uncomfortable when I become the focus of our conversation."
    "Still, this feeling I have when she says those things about me…"
    "It’s somewhat distracting. I have a mission to focus on."
    "We reach the classroom and take the supplies we need."
    "Something is itching in the back of my mind, and I can’t keep it to myself anymore."
    show sayori u111121 at t11 zorder 2
    mc "Sayori? What exactly were you and Monika talking about?"
    s u114114 "Eh? Isn’t that a little personal?"
    "She sees the expression on my face and looks away."
    s u115122 "Look, maybe I shouldn’t be sharing this with you, but Monika is going through a rough time right now. She needed to talk to someone about it."
    mc "A rough time?"
    s u113114 "It’s not that big of a deal, nothing you need to worry about. I’ve already said too much anyway."
    "I don’t know what I was expecting Sayori to say, but it wasn’t that."
    "I think I know what Monika’s ‘rough time’ is, but I’ll trust Sayori that it isn’t that bad."
    "She’ll get over it."
    mc "I’m sorry to pry. I don’t know her very well, so it’s not really my business."
    mc "I appreciate you confiding in me."
    mc "It means a lot to me that we can trust each other."
    mc "I don't think there's ever been someone I can speak with so openly."
    show sayori u114111
    "Sayori looks at her feet and smiles."
    s u111222 "That’s a little much to say so suddenly, don’t you think?"
    mc "Maybe."
    mc "But I would rather you know how I feel."
    mc "Even if it makes me sound like an idiot sometimes."
    s u111141 "Heehee~"
    s u121212 "You don't sound like an idiot to me..."
    "Sayori marches ahead of me and sweeps open the door of the club room."

    scene bg club_day
    with wipeleft_scene

    "As soon as we enter Monika rushes over."
    show monika u124112 at t22 zorder 2
    show sayori u115111 at t21 zorder 2
    m "Sayori, you left so suddenly. We didn’t get a chance to finish what we were--"
    mc "Isn’t it time for poems, Monika?"
    m "..."
    m u12c244 "Ah, so it is..."
    show sayori u115112
    "Sayori looks troubled."
    s u113112 "We’ll get a chance to talk later. I promise."
    m u123222 "...Okay."
    show sayori at thide zorder 1
    show monika at thide zorder 1
    hide sayori
    hide monika
    return

label ch2_end:
    stop music fadeout 1.0
    scene bg club_day
    with wipeleft_scene
    play music t3

    "Yuri comes up to me with her book in hand."
    show yuri u125213 at t11 zorder 2
    y "Um, [player]..."
    y u125243 "I know the meeting is pretty much over, but..."
    y u225218 "I was wondering if you maybe had some time to read with me again?"
    "I frown. I did want to make time for Yuri today."
    "There is so much to do that it slipped my mind."
    mc "I'd really like to, but I don't think I can."
    mc "I promised Sayori I would walk home with her, and I know she has to leave, so..."
    y u115177 "I see..."
    y u115147 "I saw her leave already, so I assumed that you two had separate plans today."
    mc "Wait, what?"
    "I look around. Sure enough, Sayori is nowhere to be found."
    mc "Where did she go?"
    y u115111 "I assume she went home, right?"
    mc "That can't be. It's so unlike her to leave without telling me."
    y u115142 "Perhaps she just went to the bathroom..."
    mc "Maybe."
    "Something in my gut tells me otherwise. I have a dreadful sinking feeling that won’t go away."
    mc "I’m going to go look for her."
    mc "Sorry, we're going to have to make plans another day."
    y u225145 "Oh..."
    y u225335 "T-That's okay..."
    y "I know she's important to you, so if you need to go..."
    y u224315 "...I guess I'll see you tomorrow."
    mc "Okay, Yuri. See you tomorrow."
    show yuri at thide zorder 1
    hide yuri
    "I grab my things and make for the door."
    "My eyes flicker to the back of the room where Monika is sulking."
    "Her eyes dart away."
    "Huh? Why did she look at me like that?"
    "Did something happen...?"
    "I don't have time to find out."
    "Sayori {i}needs{/i} me..."

    stop music fadeout 1.0
    scene bg corridor
    with wipeleft_scene

    "The hallways are dead quiet. My footsteps dance in tandem with my thudding heartbeat."
    "Without thinking, or really understanding why, I know exactly where to go. It’s only a matter of how soon I can get there."
    "I leave through a side entrance of the school that leads into a patch of woods outside the building."

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/Autumn_s_Kiss.txt")
        except: open(config.basedir + "/Autumn_s_Kiss.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/Autumn_s_Kiss.txt").read())

    scene bg forest
    with wipeleft_scene

    "This area marks the end of our suburban town. These woods separate us from the next town by half a mile or so."
    "Sayori and I used to like coming out here when we first started going to this high school."
    "My heart tells me this is where I’ll find her now."
    "The soft sounds of the forest are somehow worse than the silence of the school."
    "I have to find her as soon as possible. I really fear what may happen to her out of my sight."
    "I glimpse a figure through the trees."
    "That has to be her…"
    "I start to jog. Sticks and twigs protest under my feet. The foliage just barely obscures the person up ahead."
    "Finally, I break through the last brush of leaves."
    mc "S-Sayori?"
    show sayori u113111 at t11 zorder 2
    s "[player]? What are you doing out here?"
    play music morethan
    "My blood flushes with relief as I attempt to catch my breath."
    mc "You didn’t tell anyone you were leaving, so I got worried. You wanted to walk home with me, didn’t you?"
    "Sayori checks the time on her phone."
    show sayori at h11
    s u123231 "Oh! I didn’t realize it was that late…I’m sorry."
    s u125222 "I had the sudden urge to be alone, and it felt super stuffy inside the school for some reason."
    mc "Are you alright? Is something bothering you?"
    "Sayori looks down at the ground. She idly grinds the dirt with her foot."
    s u115122 "I’m not sure if I can explain it in a way that would make sense."
    mc "That’s okay. Just try."
    s "Well…"
    s u113112 "Do you ever get a feeling, like..."
    s "Things are determined to happen a certain way?"
    s u113122 "And no matter what you do you can’t really change anything?"
    s u115123 "Like your life is on a track, and so is everyone else’s?"
    s u115113 "It's hard to think about. And I can’t push away the sense that it’s really true."
    mc "I...I don’t know."
    "What am I supposed to say to that?"
    s u112322 "Heh. I’m sorry. I’m just being silly. I know that was pretty confusing."
    mc "No, it’s not that."
    mc "Are you okay? You’re making me worry about you a little."
    mc "I don’t like to see you so sad."
    s u114111 "..."
    "Sayori blinks. She looks perplexed."
    s u115124 "Am I...sad?"
    s "..."
    "Her face breaks out into a grin."
    s u112141 "Well there’s no good in us moping around, is there?"
    s u111111 "Ready to go home?"
    mc "Hold on."
    "I step up to Sayori and take her hand in mine."
    s u115112 "Huh?"
    mc "Sayori, there's something I want you to know."
    "Sayori blinks in astonishment."
    mc "For all these years you have been by my side."
    mc "When I most needed you, you have always been there."
    mc "I want you to know that I care about you."
    mc "There is no one on this Earth who is more important to me."
    s u123312 "[player]..."
    mc "No matter what happens..."
    mc "I promise you that I will be there for you."
    mc "For as long as we're together, you will never have to be alone."
    show sayori u125312
    "Sayori looks up at me. Her lips are slightly parted."
    s "Where is this coming from?"
    mc "This is always the way that I've felt. Don't you know that?"
    mc "I should have said so a lot sooner."
    s u121322 "I-I care about you too, [player]."
    s "And I think I feel the same way you do..."
    s u111312 "My life has become so much brighter since you joined the club."
    s "And I'm...so happy."
    "I smile to myself."
    mc "That means a lot for me to hear."
    mc "Thank you."
    s "Are you going to write another poem for us tonight?"
    mc "Of course I will. We all have to write poems, don’t we?"
    s u111322 "I know...but I really like reading your poems."
    s "We haven't been as close this past year, and..."
    s u111312 "Holding one of your poems feels like I’m carrying a small part of you."
    s "It's very special to me."
    "I feel a twinge of shame."
    "It's so terrible to think that we were drifting apart."
    "I want to do everything differently now."
    mc "Tell you what. I’ll write another poem just for you."
    s u124212 "R-Really?"
    s u121322 "Come on. You don’t have to do that."
    mc "I’m serious. If it means that much to you, then I want to do it."
    "Sayori turns away, but not before I glimpse her reddening face."
    s "You’re so silly, [player]."
    mc "Maybe I like to get a little silly every once in a while. That’s probably why we’re friends."
    s u111141 "Heehee~"
    show sayori at thide zorder 1
    hide sayori
    "We eventually leave the forest and make our way home."
    "Sayori seems to skip a little. I pretend not to notice how she tries to walk a little closer to me."
    "She can be so cute sometimes, without even trying."
    "My friend..."

    stop music fadeout 5.0
    scene black
    with dissolve_scene_full
    pause .5
    scene bg bedroom_night
    with dissolve_scene_full

    "I cough myself awake."
    "My whole body feels terrible. I haven’t been this sick in a long time."
    "There’s no way I can go to school tomorrow."
    play sound closet_close
    scene bedroom
    "The door to my bedroom opens and someone turns on the light."
    "I do my best to sit up in bed, but it’s hard to move with how weak I feel."
    mc "Sayori? What are you doing here?"

    play music clairede fadein 2.0

    show sayori u111112 at t11 zorder 2
    s "I came to check up on you, silly."
    s "You haven’t been yourself lately, so I was worried about you."
    s u113112 "You know how I worry when you get sick like this."
    mc "It’s really nothing."
    "As soon as I say this I break out into another coughing fit."
    show sayori u223112 at h11
    s "[player]!"
    "Sayori rushes to my side."
    s u113112 "Please don’t push yourself for my sake."
    show sayori at thide zorder 1
    hide sayori
    "She sets down the tray she’s carrying on my bedside and takes a damp cloth."
    "She dabs at my forehead. It’s embarrassing, but I don’t really have a say in the matter."
    show sayori at t11
    s u121141 "Heehee~"
    mc "What’s so funny?"
    s u121312 "Doesn’t it feel like we’re little kids again?"
    s u111322 "When we used to play doctor, or I would pretend to be your mommy."
    mc "Ugh. Don’t remind me."
    s u111322 "We really are always taking care of each other."
    s u115122 "..."
    s u112112 "Can I tell you something, [player]?"
    "I wheeze a little, trying to suppress another round of coughs."
    mc "W-What is it?"
    s u111311 "I hope things are always this way."
    "Sayori and I look at each other as she gently dabs my forehead."
    mc "..."
    mc "I...think I do too, Sayori."
    "Why have I never noticed how brightly colored her eyes are?"
    stop music fadeout 3.0
    s u114312 "..."
    s u114322 "..."
    s u111322 "..."
    s u112312 "There’s one more thing I wanted to ask you..."
    mc "Okay."
    s u112122 "Well..."
    s u112111 "Do you remember when I killed myself?"
    mc "H-Huh?"
    play music realityclip
    s u112121 "You know..."
    s u112112 "When I hung myself in my bedroom..."
    s u112111 "With that noose I tied to the ceiling fan."
    s "The rope was so tight that it felt like my head was going to rip off."
    s u111141 "It hurt quite a lot!"
    mc "S-Sayori--"
    show noise zorder 10:
        alpha 0.0
        linear 7.0 alpha 0.2
    show vignette zorder 10:
        alpha 0.0
        linear 12.0 alpha 0.45
    s u112111 "It was all your fault, wasn’t it?"
    s u112112 "Did you know that?"
    show sayori at h11
    s u222141 "Ahaha~"
    "My arms are frozen by my sides."
    "I...I can't move..."
    s u113111 "You didn’t even think to check on me, did you?"
    s u113112 "All I needed was a little support, but you couldn’t even provide that."
    s u112111 "Wow. That makes you a pretty terrible friend I guess, huh?"
    s u114111 "..."
    s u112111 "And you know what else?"
    show sayori u113111 at face zorder 11
    s "{cps=15}Nothing you do will ever make up for it{cps=8}...{/cps}{nw}"
    window hide
    stop music
    scene black
    show sjump zorder 10:
        ease .01 xoffset 8
        ease .01 xoffset -8
        repeat
    show noise zorder 50:
        alpha 0.25
    play sound "sfx/mscare.ogg"
    pause 1.4
    scene black
    pause 1
    scene bg bedroom_night

    pause .7

    $ style.say_dialogue = style.edited
    mc "NOOOO!!!"
    $ style.say_dialogue = style.normal
    "I all but leap out of bed."
    "My skin is drenched in sweat and I feel sick with terror."
    "Yet the nightmare bleeds away, gone as soon as my eyes open, like blood from a freshly gouged wound."
    "I collapse back into bed. I feel exhausted, as if I'd just been running instead of sleeping."
    "I wish I could just remember what it was..."

    scene black
    with dissolve_scene_full

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/goaway.txt")
        except: open(config.basedir + "/goaway.txt", "wb").write(renpy.file("mod_assets/animations/zxfip-m/goaway.txt").read())

    return
