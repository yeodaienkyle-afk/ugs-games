
label ch01:

    scene bg house
    with dissolve_scene_full
    play music t2

    $ s_name = "Sayori"
    s "Heeeeeeeyyy!!"
    "Sayori comes out of her house and skips down the path toward me."
    show sayori u222241 at t11 zorder 2
    s "You waited for me today, [player]."
    s u122222 "Sorry I overslept again."
    mc "N-No problem, Sayori. I wanted to wait a little longer, but I was worried about being late, you know…"
    s u122112 "That’s okay, you shouldn’t be late just because of me."
    s u113112 "Your academic success is important. You’ve been late enough this year already."
    mc "That’s a good point..."
    mc "I do have to be more careful."
    s u113114 "Hey, are you alright, [player]?"
    s u113112 "You look like you’ve seen a ghost."
    mc "{i}No!!{/i}"
    mc "I mean, yes, I’m perfectly alright..."
    mc "I was just up a little late last night. With homework..."
    s u115122 "Oh, okay..."

    scene bg residential_day
    with wipeleft_scene

    "We cross the street together and make our way to school."
    $ gtext = glitchtext(6)
    $ gtext2 = glitchtext(10)
    $ gtext3 = glitchtext(10)
    "As we draw near, the [gtext] become increasingly [gtext2] with other students making their daily [gtext3]."
    "I see no one. Sayori and I walk alone."
    show sayori u111111 at t11 zorder 2
    s "By the way, [player]..."
    s u111141 "Have you decided on a club to join yet?"
    mc "I thought about it, but I'm not sure I want to join any clubs."
    mc "Maybe I'll just skip it. I'll probably end up as a NEET anyway."
    show sayori at s11
    s u223112 "Ehhh??"
    s "Don't joke about that! I would seriously die."
    s u223114 "Please, please promise me you'll think of a club to join."
    mc "Alright, if it's that important to you, I'll find something."
    show sayori at t11
    s u114242 "{i}Phew...{/i}"
    s u111112 "Thank you, [player]."
    s u223112 "Do you swear you'll really try??"
    "I look at Sayori."
    "Her eyes are so sincere..."
    "I feel my throat seize up a little."
    "I push down the feeling and gather my conviction."
    mc "Yes Sayori, I swear."
    show sayori at thide zorder 1
    hide sayori
    "It feels like an eternity since I’ve seen Sayori’s face."
    "You wouldn't know it by looking at me, but at this moment I am overwhelmed with relief and joy."
    "All of my worries seem to melt away."
    "I can make up for my mistakes. I can still fix things."
    "She's right here..."
    "S-She..."
    "She's alive..."

    scene bg class_day
    with wipeleft_scene

    "After class ends, I sit on top of my desk with my legs crossed in front of me."
    "My foot nervously taps against the wooden surface."
    "I'm still coming to terms with my newfound knowledge."
    "Could you imagine a bigger change of perspective, [name]?"
    "..."
    "I'm going to see them again..."
    "Natsuki, Yuri..."
    "Monika..."
    "I've rehearsed how I'm going to introduce myself a hundred times."
    "None of them will remember me or our previous lives."
    "Yet it feels as if I've met them many times before..."

    show sayori u114112 at t11 zorder 2
    s "Hellooo?"
    s "I thought I would catch you coming out, but you're just sitting here. What are you doing?"
    mc "I was just thinking. I still haven't decided on a club I'd like to join."
    s u114122 "Aww..."
    s u111322 "Well, I thought you might need some encouragement, so I thought, you know..."
    mc "Know what?"
    s u112111 "Well, that you could come to my club!"
    mc "I don't know..."
    mc "I don't think I'm cut out to join the Literature Club."
    show sayori at s11
    s u224112 "Ehhh? That's not true!!"
    mc "Your club must be lovely, but you know I'm not much of a reader."
    show sayori at t11
    s u114112 "C'mon, please?"
    mc "Why do you care so much, anyway?"
    s t1221 "Well..."
    s t1211 "I kind of told the club yesterday I would bring in a new member..."
    s "And Natsuki made cupcakes and everything..."
    s t1221 "Ehehe..."
    mc "You're really leaving me in a bind here, Sayori..."
    s u223222 "Ehhh..."
    mc "Ahaha!"
    mc "Well, alright then. I guess it can't hurt to grab a cupcake or two."
    show sayori at h11
    s u222141 "Yayy! Let's go~!"

    stop music fadeout 2.0

    scene bg corridor
    with wipeleft_scene

    "And thus, today marks the day I sold my soullllll{nw}"
    play sound "sfx/glitch3.ogg"
    $ gtext = glitchtext(15)
    "And thus, today marks the day I sold my soullllll{fast}[gtext]"
    "I follow Sayori across the school and upstairs - a section of the school I find very familiar."
    "Sayori, full of energy, swings open the classroom door."
    scene bg club_day
    with wipeleft
    play music t3

    $ m_name = "Monika"
    $ n_name = "Natsuki"
    $ y_name = "Yuri"

    show sayori u221111 at l41 zorder 2
    s "Everyone! The new member is here~!"
    show sayori at lhide zorder 1
    hide sayori
    show yuri u111111 at t11 zorder 2
    y "Welcome to the Literature Club. It's a pleasure meeting you."
    y "Sayori always says nice things about you."
    show yuri at t22 zorder 2
    show natsuki u223111 at t21 zorder 2
    n "Seriously? You brought a boy?"
    n "Way to kill the atmosphere."
    show yuri at t33 zorder 2
    show natsuki at t32 zorder 2
    show monika u112131 at t31 zorder 2
    m "Ah, [player]! What a nice surprise!"
    m "Welcome to the club!"
    show monika u111111
    mc "Hello, I'm Sayori's friend, [player]."
    show monika u114111
    mc "It's nice to meet you all."

    show monika at thide zorder 1
    hide monika
    show natsuki at t21
    show yuri u111171 at f22

    y "It's good to have you visiting."
    y u111111 "We were all excited to hear Sayori was bringing a friend."
    y "So thank you for deciding to come in."
    show yuri at t22
    mc "Ah! It's nice to have such a warm welcome."
    mc "I was flattered when Sayori said that someone made cupcakes for me."
    show natsuki at f21
    n u125222 "{i}Mm--!{/i}"
    n xu3112 "Hey, nobody said they were for you."
    n xu4132 "T-They're actually supposed to be {i}for everybody.{/i}"
    show natsuki at t21
    mc "I-I see..."
    "Sayori squirms in the corner of my eye."
    show yuri at t33
    show natsuki at t32
    show sayori u115322 at t31 zorder 2
    s "You can just ignore her when she gets moody..."
    show sayori at f31
    s u112111 "Anyway! This is Natsuki, always full of energy."
    s "And this is Yuri, the smartest in the club!"
    show sayori at t31
    show yuri su1121 at f33
    y "D-Don't say things like that..."
    show yuri at thide zorder 1
    show natsuki at thide zorder 1
    hide yuri
    hide natsuki
    show sayori u111111
    s "And it sounds like you already know Monika, is that right?"
    show sayori at t31 zorder 2
    show monika u121111 at t32 zorder 3
    m "That's right."
    m "It's great to see you again, [player]."
    show monika l1111 at hop
    "Monika smiles sweetly."
    mc "L-Likewise."
    mc "It's, uh, nice to see you again as well..."
    show sayori at thide zorder 1
    hide sayori
    show monika u114111
    m "..."
    "My response seems to stop Monika in her tracks."
    "She looks at me with an intense curiosity."
    "I shuffle in place and look down at my feet."
    show monika at thide zorder 1
    hide monika
    show sayori u222111 at t31 zorder 2
    s "Come sit down, [player]! We made room for you at the table, so you can sit next to me or Monika."
    hide sayori
    with wipeleft
    "Natsuki retrieves her cupcakes while Yuri goes to the closet to make some tea."
    "I take a seat next to Sayori."
    show natsuki u128143 at t32 zorder 2
    n "Okaaay, are you ready?"
    n "...Ta-daa!"
    show sayori u227231 at t31 zorder 2
    show monika u124111 at t33 zorder 2
    s "Uwooooah!"
    show sayori at f31
    s u222141 "So cuuuute~!"
    show sayori at t31
    show monika at f33
    m u122111 "I had no idea you were so good at baking, Natsuki!"
    show monika at t33
    show natsuki at f32
    n u122111 "Ehehe. Well, you know."
    n "Just hurry and take one!"
    show natsuki at t32
    "We dig in. The icing is just as rich as I remember."
    show sayori at thide zorder 1
    show monika at thide zorder 1
    hide sayori
    hide monika
    show natsuki u113111
    "I can see Natsuki sneaking glances at me eating from the corner of my eye."
    mc "Hey, this is really good."
    mc "Thank you, Natsuki."
    n xu3212 "W-Why are you thanking me?"
    show natsuki at s32
    n xu6232 "I already told you..."
    n "...about the cupcakes..."
    "Natsuki trails off and frowns to herself."
    "She has an expression as if she's unsure of what she was going to say."
    mc "Either way, these are delicious. You’re a very good cook!"
    show natsuki at t32
    n u115212 "!!"
    n u115232 "I-I mean, of course…"
    show natsuki at thide zorder 1
    hide natsuki
    "Yuri returns to the table, carrying a tea set."
    "She carefully places a teacup in front of each of us before setting down the teapot next to the cupcake tray."
    show yuri u111111 at t21 zorder 2
    mc "Wow, how lovely."
    mc "It must be so nice to have tea during your club meetings."
    y u111171 "It is really quite nice."
    y "A hot cup of tea with a good book is one of the most wonderful things in the world."
    show monika u221111 at t22 zorder 2
    m "Ehehe, don't let yourself--"
    mc "{i}Ahem.{/i}"
    m u224111 "Huh?"
    show monika at thide zorder 1
    hide monika
    show yuri at t11
    mc "That sounds wonderful, Yuri."
    mc "I hope I get to try it for myself soon!"
    y u121245 "I-Is that so?"
    y "I think you will find it q-quite pleasing..."
    "Yuri faintly smiles to herself."
    show yuri at thide zorder 1
    hide yuri
    pause .2
    show monika u114112 at t11 zorder 2
    "Monika blinks in astonishment."
    m u112251 "Aha...So, [player]..."
    m u112111 "What made you consider the Literature Club?"
    mc "W-Well..."
    mc "Sayori has always been very enthusiastic about this place."
    mc "I wouldn't have normally considered joining a literature group, but..."
    mc "I guess you could say I recently had a change of perspective."
    m u111131 "That's okay! Don't be-"
    m u114111 "Huh?"
    m u112222 "That’s, ah…"
    m u114222 "…not what I expected you to say…"
    m u113212 "…"
    m u113222 "…"
    m u112222 "Ha…ha…"
    m u114222 "Um…"
    show sayori u212222 at t31 zorder 2
    "Sayori nervously clears her throat."
    show sayori at f31
    s "M-Monika really is a great leader!"
    show sayori at t31
    show yuri u123142 at t33 zorder 2
    "Yuri gives Monika a curious look, but nods in agreement."
    show sayori at thide zorder 1
    show yuri at thide zorder 1
    hide sayori
    hide yuri
    mc "I’m sure she is!"
    mc "I'm surprised there aren't more people in the club yet."
    mc "It must be hard to start a new club."
    show monika u11c143
    "Monika shakes her head as if to dispel a daydream."
    m u212231 "You could put it that way."
    m u212111 "Not many people are very interested in putting out all the effort to start something brand new..."
    m "Especially when it's something that doesn't grab your attention, like literature."
    m u122131 "But still, I'm confident that we can all really grow this club before we graduate!"
    m "Right, everyone?"
    show monika u121111 at t22 zorder 2
    show sayori u222141 at t21 zorder 2
    s "Yeah!"
    show monika at t33 zorder 2
    show sayori at t32 zorder 2
    show yuri u111111 at t31 zorder 2
    y "We'll do our best."
    show monika at t44 zorder 2
    show sayori at t43 zorder 2
    show yuri at t42 zorder 2
    show natsuki u222111 at t41 zorder 2
    n "You know it!"
    "Everyone enthusiastically agrees."
    "Seeing everyone together again, healthy and happy..."
    "It makes me want to grin from ear to ear."
    "Maybe...Maybe things are going to be okay."
    show sayori at thide zorder 1
    show monika at thide zorder 1
    show natsuki at thide zorder 1
    show yuri at t32 zorder 2
    hide sayori
    hide monika
    hide natsuki
    y "So, [player], what kinds of things do you like to read?"
    mc "Ha...I don’t really have a good answer for that."
    mc "I read manga sometimes, but that’s about it."
    show natsuki u114111 at t41 zorder 2
    "Natsuki's head perks up at that."
    show natsuki at thide zorder 1
    hide natsuki
    show yuri u221245
    y "N-Not much of a reader, I guess..."
    mc "All the more reason to join this club, I think."
    show yuri u223221
    mc "What about you, Yuri?"
    y u114272 "Well, let's see..."
    "Yuri traces the rim of her teacup with her finger."
    y u111111 "My favorites are usually novels that build deep and complex fantasy worlds."
    show yuri u125172
    "As Yuri speaks, I can't help but get lost in observing her mannerisms."
    "Once Yuri is in her element, she is a surprisingly powerful speaker."
    "Were her voice just a little stronger, one would think she was as confident as someone like Monika."
    "No, that's not right."
    "Were Yuri to realize her full potential, there's no doubt she could far surpass Monika."
    "It makes me wonder how such an interesting person got stuck within this game."
    "..."
    "What are any of us doing here?"
    y u121111 "Anyway, I've been reading a lot of horror lately..."
    mc "I-Is that so..."
    show monika u114111 at f33 zorder 3
    m "Really? I wouldn't have expected that, Yuri."
    m "For someone as gentle as you..."
    show monika at t33 zorder 2
    show yuri at f32 zorder 3
    y u111111 "I guess you could say that."
    y "But if a story makes me think, or takes me to another world, then I really can't put it down."
    y "Surreal horror is often very successful at changing the way you look at the world, if only for a brief moment."

    show yuri at t32 zorder 2
    show monika at thide zorder 1
    hide monika
    window hide
    pause 1
    stop music
    play sound "sfx/mscare.ogg"
    show vignette zorder 3
    show yuri stab_6
    pause 1
    stop sound
    hide vignette
    show yuri u227125 at i32 zorder 2
    play music t3
    window auto
    "{i}G--Gahh!!{/i}{fast}"
    y "[player]? A-Are you alright??"
    "I suddenly realize that everyone is looking at me."
    "Did…Did I just yell or something?"
    show yuri u224145
    mc "Y-Yeah, I-I’m fine..."
    mc "I just burned myself on the tea, that’s all."
    mc "S-Sorry..."
    show sayori u223114 at l31 zorder 2
    s "Oh my God, [player], be {i}careful!{/i}"
    s u223112 "Don’t you know how to drink tea properly?"
    mc "Hehe, you’re right, you’re right..."
    show sayori at thide zorder 1
    hide sayori
    "I try to play it off, but Yuri still seems startled by my outburst."
    "The way Monika looks at me, you’d think I’d just spontaneously combusted."
    "It seems that I managed to completely stop the flow of conversation."
    "I wrack my brains to think of something to say..."
    mc "O-Oh, um..."
    mc "Since this is a Literature Club, do you guys also do any writing activities?"
    show monika u112222 at f33 zorder 2
    m "W-We don’t have any activities per se..."
    m u111111 "But Natsuki at least likes to write some poetry."
    m "Isn’t that right?"
    show monika at t33
    show natsuki u115222 at f31 zorder 2
    n "Huh?"
    n "How did you…?"
    show natsuki at t31 zorder 2
    show monika at f33 zorder 3
    m u212111 "You left a piece of scrap paper behind last club meeting."
    m "It looked like you were working on a poem called--"
    show monika at t33 zorder 2
    show natsuki u117222 at f31 zorder 3
    n "Don't say it out loud!!"
    n "And give that back!"
    show natsuki at t31 zorder 2
    show monika u111131 at f33 zorder 3
    m "Fine, fine~"
    show monika at thide zorder 1
    show yuri at thide zorder 1
    hide monika
    hide yuri
    show natsuki u115232 at t11 zorder 2
    mc "Natsuki, you write your own poems?"
    show natsuki u113111
    n "Eh? Well, I guess sometimes."
    n "Why do you care?"
    mc "I think that's impressive."
    mc "Why don't you share them sometime?"
    n xu6234 "N-No!"
    n "You wouldn't...like them..."
    show yuri u125115 at t31 zorder 2
    y "I-I understand how Natsuki feels..."
    y u125111 "Sharing that level of writing takes more than just confidence."
    y u125171 "The truest form of writing is writing to oneself."
    y "You must be willing to open up to your readers, exposing your vulnerabilities and showing even the deepest reaches of your heart."
    show natsuki at thide zorder 1
    hide natsuki
    show monika u121111 at t33 zorder 2
    m "Do you have writing experience too, Yuri?"
    m "Maybe if you share some of your work, you can set an example and help Natsuki feel comfortable enough to share hers."
    show yuri at s31
    y u227345 "..."
    mc "Well, I think sharing writing with each other sounds fun."
    mc "I've always wanted to try my hand at it, to be honest."
    show yuri at thide zorder 1
    show monika at thide zorder 1
    hide yuri
    hide monika
    show sayori u124111 at t32 zorder 2
    s "Y-You have??"
    s "You've never told me that."
    mc "It's not something I've ever really shared with anybody..."
    mc "But I think everyone has the urge to express themselves creatively."
    mc "I've just never had a reason to get started, I guess..."
    s u121322 "Huh..."
    show sayori at thide zorder 1
    hide sayori
    "We all sit in silence for a moment."
    show monika l1111 at f32 zorder 3
    m "Okay!"
    m "I have an idea, everyone~"
    show yuri u223111 at t31 zorder 2
    show natsuki u124111 at t33 zorder 2
    ny "...?"
    m u122111 "Let's all go home and write a poem of our own!"
    m "Then, next time we meet, we'll all share them with each other."
    m "That way, everyone is even!"
    show monika u121111 at t32 zorder 2
    show natsuki at f33 zorder 3
    n xu4212 "U-Um..."
    show natsuki at t33 zorder 2
    show yuri u225245 at f31 zorder 3
    y "..."
    show natsuki at t44 zorder 2
    show monika at t43 zorder 2
    show yuri at t42 zorder 2
    show sayori u222141 at l41
    s "Yeaaah! Let's do it!"
    show monika at f43 zorder 3
    m u111111 "Plus, now that we have a new member, I think it will help us all get a little more comfortable with each other, and strengthen the bond of the club."
    m "Isn't that right, [player]?"
    show monika at t43 zorder 2
    "Monika smiles warmly at me once again."
    mc "Hold on...there's still one problem."
    show monika at f43 zorder 3
    m u114111 "Eh? What's that?"
    show monika at t43 zorder 2
    mc "I never officially joined!"
    mc "Don’t I get an initiation of some kind?"
    show natsuki at thide zorder 1
    show yuri at thide zorder 1
    hide natsuki
    hide yuri
    show sayori u114111 at t21 zorder 1
    show monika u114222 at t22 zorder 2
    m "Um. Yeah, sure..."
    m u112232 "In that case, welcome to the Literature Club, [player]!"

    show sayori at h21
    s u222141 "Yesss! I'm so happyyy~"
    "Sayori wraps her arms around me, jumping up and down."
    mc "S-Sayori..."

    show sayori at thide zorder 1
    show monika u212111 at t11 zorder 2
    hide sayori

    m "Okay, everyone!"
    m "I think with that, we can officially end today's meeting on a good note."
    m "Everyone remember tonight's assignment:"
    m "Write a poem to bring to the next meeting, so we can all share!"
    "Monika looks over at me once more."
    m u111111 "[player], I look forward to seeing how you express yourself."
    show monika l1111 at hop
    m "Ehehe~"
    mc "Is that so?"
    mc "I'm eager to see how you write as well."
    show monika at t11 zorder 2
    m u112222 "Ah…right."

    show monika at thide zorder 1
    hide monika
    "Meanwhile, the girls continue to chit-chat as Yuri and Natsuki clean up their food."
    show sayori u111111 at t11 zorder 2
    s "Hey, [player], since we're already here, do you want to walk home together?"
    "I give Sayori my brightest smile."
    mc "Of course I do, Sayori."
    s u221141 "Yaay~"

    scene bg residential_day
    with wipeleft_scene

    "With that, the two of us depart the clubroom and make our way home."


    "The whole way, my mind mulls over the events of the day."
    "I feel a tremendous responsibility to each of the four girls."
    "Will my writing impact their lives in any way?"
    "The impossibility of my task suddenly weighs on me."
    "These girls need my help. And there's no one to tell me what to do or {i}how{/i} to help them."
    "What if I make things worse?"
    "What if..."
    "What if I have to watch my friends die again?"
    "..."
    "No. I can't afford to doubt myself."
    "Not when there's so much at stake."
    "I don't know why I was able to gain awareness this time."
    "But if I fail, this chance may never come again."
    "I look over to Sayori."
    "She is cheerfully humming to herself. Her arms swing just a little bit with each step."
    "Does walking with me really make her this happy? Is that why she wanted me to join the club so badly?"
    "Have I been so terrible of a friend that I’ve been oblivious to our relationship?"
    "I didn’t mean to take her for granted. I just fell into a routine of how I thought about her."

    scene bg house
    with wipeleft_scene

    "Before I know it we are already by her house."
    "How did the time go by so fast?"

    show sayori at t11 zorder 2
    stop music fadeout 10.0
    s u112111 "Today was super fun."
    s "I’ll see you tomorrow, [player]."
    s u122112 "You’re going to write your poem, right?"
    mc "Y-Yeah, for sure."
    mc "I’ll see you tomorrow."
    show sayori u111341 at h11
    "Sayori beams at me."
    hide sayori
    with wipeleft
    "She walks up the path to her front door."
    mc "S-Sayori, wait!"
    show sayori u214112 at t11 zorder 2
    "She stops and looks back over her shoulder. Her mouth forms a tiny 'o' of surprise."
    mc "Hey, I know we haven’t hung out much this year..."
    mc "Do you want to, I don’t know, go to the park or something?"
    mc "We didn’t get to really talk just now, so…"
    show sayori u216111
    "Sayori blinks. She stares at me, almost as if she’s confused by what I mean."
    s u213112 "The park...?"
    s u114122 "..."
    s u112322 "Aw..."
    s u113114 "Are you sure? Don’t you have a show to catch or something?"
    mc "That’s okay. I feel like I haven’t seen you enough lately."
    mc "I’d rather spend some time with you."
    mc "You don’t have to..."
    s u113322 "N-No, it’s not that."
    show sayori u115322
    "She looks down as if she wants to hide her face from me."
    s u114321 "Well, I suppose I have some time..."
    s "..."
    "Sayori shuffles her feet and turns her head up to meet my eyes."
    s u111112 "O-Okay."
    show sayori u111141
    s "Let’s go!"

    play music bunofsun
    scene black
    with dissolve_scene_full
    scene bg lake
    with wipeleft_scene

    "There’s a park right by where we live. We used to come here all the time, especially as little kids."
    "It’s rich with trees and flowers. The area is especially nice in the springtime."
    "I have a lot of memories here."
    "I remember chirping birds and the gentle sounds of bees. Young couples would stroll around the lake, hand in hand, while older folks rested on wooden benches."
    "I don’t see people anymore. But it’s nice to think that Sayori has such a beautiful sight."
    show sayori u113112 at t11 zorder 2
    s "Are you doing alright, [player]?"
    mc "Huh? Yeah, why do you ask?"
    s u113111 "You’ve been acting different today."
    s "When you aren't being overly polite, you're lost in thought."
    s u122171 "And you’ve never asked me on a date before."
    mc "H-Hey, I never said--"
    mc "..."
    mc "Sorry. I guess I have been in a different state of mind."
    mc "But it’s not a bad thing. If anything, I’m better off today than I have been in a while."
    s u113111 "Really?"
    s u111122 "That’s good to hear..."
    s u115122 "..."
    s u113112 "To tell you the truth, I’ve been a little worried about you."
    mc "You have? Why’s that?"
    s u113111 "I don’t know. You’ve seemed...unhappy."
    s u113122 "You don’t socialize a lot, and we haven’t been talking as much..."
    s "I really don't know what's been going on inside your head."
    s u113112 "And it's kind of scary to be on the outside like that."
    mc "Oh..."
    mc "I didn’t realize I seemed that bad."
    mc "I’m sorry. I never wanted you to have to worry about me..."
    s u221141 "Heehee~"
    s u112111 "You don’t have to be sorry for that."
    s u112112 "I’m your friend. That’s what I’m here for."
    mc "Thank you."
    mc "I promise you that I’m doing okay."
    mc "What about you? How have you been?"
    "Sayori puts on a big smile."
    s u112141 "I’ve been great~"
    mc "That’s not what I mean..."
    s u113111 "Huh?"
    mc "We’ve been more distant than usual. Even if we still talk, there's so much that I don't know."
    mc "What’s been going on in your life? How have you been spending your time?"
    mc "How have you been feeling?"
    "Sayori’s mouth opens in stunned silence."
    s u117231 "W-Who are you? "
    s u113211 "What did you do to [player]??"
    mc "H-Hey, I’m serious..."
    mc "I’m genuinely curious. Maybe I haven’t been showing it lately, but I’ve decided to put it into words."
    s u114112 "..."
    s u115122 "I don’t know..."
    s "I guess I’ve been a little busy with the club."
    s u115122 "You know, there’s a lot of schoolwork to do. But nothing that you need to worry about."
    s u114123 "..."
    s u113113 "I don’t know. I’m the same person I’ve always been."
    mc "You seem to know those three girls pretty well. Do you consider them close friends?"
    s u113111 "Oh yeah, definitely."
    s u111112 "They’re all great people. I know you’re going to like them."
    mc "I’m sure they are..."
    mc "...if they’re friends with you."
    "Sayori blushes a little at that comment."
    s u111321 "Ahaha. You’re so sweet today."
    mc "I’m just trying to speak my mind more."
    mc "It’s not bad, is it…?"
    s u111312 "No."
    s "It’s not bad at all."
    scene bg lakeset
    with dissolve_scene_full
    "We slowly make our way along the whole path of the park."
    "We talk for hours about everything you can imagine."
    "There’s a lot that I’ve missed in this past school year. It's no wonder I never met the friends she'd been making."
    "I don't think I can remember a time Sayori and I have spoken so genuinely."
    "She really seems to be enjoying herself."
    "It makes me wonder how many opportunities like this she has. Does she even hang out with other people outside of school?"
    "Perhaps this is the first she's been out with a friend since we began to drift apart..."
    "The thought makes me quite sad."
    stop music fadeout 10.0
    scene bg house_evening
    with wipeleft_scene
    "By the time we’re outside Sayori’s house again the sun has completely set. We must have talked for hours."
    show sayori u111321 at t11 zorder 2
    "I clear my throat."
    mc "S-So..."
    s u111312 "So..."
    "I don’t know what words I’m looking for. It’s Sayori, why can’t I just say goodbye?"
    "Sayori lowers her eyes with a smile, then looks back up to me."
    s u111322 "Thanks for inviting me to do this, [player]."
    mc "You’re welcome. Thank you for coming."
    mc "It was nice to talk like this. We should do it more often."
    show sayori u121321
    "Sayori brushes a strand of hair behind her ear."
    s u121312 "That sounds really nice."
    s u112111 "I’ll see you in the morning, right?"
    mc "S-Sure..."
    s u222141 "Okay~!"
    s u112111 "Have a good night, [player]."
    mc "O-Okay. Good night, Sayori..."
    show sayori u111141 at h11
    "She smiles at me one last time before going inside."
    scene black
    with dissolve_scene_full

    pause 3

    play music t2
    scene bg club_day
    show natsuki u224114 at t11 zorder 2
    with wipeleft_scene

    n "Are we ready? Everything needs to be ready."
    n u113121 "Oh God, where did I leave my cupcakes??"
    show yuri u125144 at f33 zorder 2
    y "Natsuki, please calm down, you’re making me nervous."
    show yuri at t33
    show natsuki at f11
    n u113112 "How {i}can{/i} I stay calm?"
    n "This is the first time we've ever had a new member."
    n u113155 "It's our only chance to make a good impression!"
    show natsuki at t11
    show yuri at f33
    y u125172 "There’s no reason to be dramatic."
    y "Sayori said she was bringing a friend. I doubt that he or she will be a difficult person to deal with."
    "Yuri turns to me."
    y u125115 "Right, Monika?"
    show yuri at t33
    "Natsuki cuts in before I can respond."
    show natsuki at f11
    n u223111 "You better not weird them out with all of your weirdness, Yuri."
    n "I won’t let you hear the end of it."
    show natsuki at t11
    show yuri at f33
    y u227335 "H-Hey!!"
    show yuri at t33
    "Natsuki and Yuri’s innocent bickering brings a smile to my face."
    "God, do I envy them..."
    show natsuki at f11
    n u224111 "Wait, I think I hear them coming now."
    show natsuki at thide zorder 1
    show yuri at thide zorder 1
    hide natsuki
    hide yuri
    "The door swings open and Sayori marches inside."
    show sayori u221111 at l41 zorder 2
    s "Everyone! The new member is here~!"
    show sayori at lhide zorder 1
    hide sayori
    show monika u336585 at t11 zorder 2
    stop music fadeout 1.0
    pause 1.5
    m "Huh?"
    "My words of greeting freeze on my lips."
    show vignette zorder 10:
        alpha 0.0
        linear 10.0 alpha 1.0
    "I hear Yuri and Natsuki speak to the newcomer as if they were at the end of a long tunnel."
    play music realityclip
    $ b_name = glitchtext(8)
    b "Hello, Monika."
    m "W-What...?"
    b "It’s been a long time, has it not?"
    "The world around us fades."
    "I can just barely make out the voices of the others. They seem so far away."
    b "I’ve waited for this moment."
    b "Tell me, how did it feel?"
    b "Did it make you feel powerful to murder your friends?"
    m "W-What are you talking about??"
    "The figure chuckles in a voice like rusty scissors."
    b "Oh, Monika, Monika..."
    b "Don’t you remember?"
    "My hands clench into fists."
    "{i}I don’t understand. Why is this happening??{/i}"
    b "No. Of course you don’t remember."
    b "Well guess what."
    show monika at face
    $ style.say_dialogue = style.edited
    b "{cps=10}I don’t care.{/cps}"
    b "{cps=15}{i}I will give you no peace.{/i}{/cps}"
    b "{cps=10}I WILL MAKE YOU PAY...{/cps}{nw}"
    $ style.say_dialogue = style.normal
    pause 0.1
    stop music

    play sound "sfx/mscare.ogg"
    scene eyes1
    pause 0.2
    scene eyes2
    pause 0.05
    scene eyes3
    pause 0.05
    scene eyes4
    pause 0.05
    scene eyes5
    pause 0.05
    scene eyes6
    pause 0.05
    scene eyes7
    pause 0.05
    scene eyes8
    pause 0.05
    scene bigeye1
    pause .15
    scene black
    pause 0.05
    scene bigeye1
    pause 0.1
    scene bigeye2
    pause 0.05
    scene bigeye1
    pause 0.05
    scene bigeye2
    pause 0.2
    scene black
    pause 2

    return
