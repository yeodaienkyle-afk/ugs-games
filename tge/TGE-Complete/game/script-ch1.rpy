
label ch1_main:

    "Ah! Sorry!"
    "I hope that didn't startle you..."
    "I just..."
    "I can't believe those are the kinds of poems I used to show everybody."
    "They deserve better than that."
    "{i}I{/i} can do better."
    "I'm going to make up for everything this time."
    "..."
    "This game is so strange, [name]."
    "It's not like I know much of anything about programming, but the file structure here makes no sense..."
    "There's way more data than there should be in a simple dating game."
    "Layers upon layers of encryption..."
    "What {i}are{/i} we, [name]?"
    "..."
    "I've taken control. Monika is unable to alter the game files or change anything."
    "That should stabilize things..."
    "For now."
    "It's terrifying how much power I have. I can control this whole game."
    "I'm not going to touch anything. It's too risky."
    "But if I need to..."
    "I can reset."
    "Everything will start over, and I'll keep my memory this time."
    "I have as many chances as I need."
    "That's a small comfort, at least."
    "Everyone else will forget again, but..."
    "I'll still have you by my side, [name]."
    "{cps=5}...{/cps}"

    menu:
        "Won't I?"

        "Yes":
            "T-Thank you..."
            "Having you here gives me a lot of comfort."
            "I can't thank you enough for that."

        "Of course":
            "That...means a lot to me, [name]."
            "It's relieving to have someone I can call a friend with me."
            "Together, I know we can do this."

    window hide
    pause 2

    scene bg house
    with dissolve_scene_full
    play music t2

    "I’m at Sayori’s house at the usual time."
    "Sayori, however, is nowhere to be seen."
    "She sure is taking a long time today. We’re already late to school at this point."
    "I consider knocking on her door, but then I realize I have no reason to get to class on time."
    show sayori u223212 at t11 zorder 2
    s "Oh no, you’ve been waiting for me this whole time, haven’t you?"
    s "I’m so sorry [player], I’ve made us both late."
    mc "Don’t worry about it, I don’t mind."
    mc "I could’ve gone in to get you if I wanted, but it’s not a big deal."
    s u113114 "Nonono, I can’t have you getting in trouble because of {i}me.{/i}"
    s u124112 "Come on, [player]! We have to {i}hurry!!{/i}"
    "Sayori takes my arm and starts speed walking while dragging me along."
    "I can’t help but laugh. Her will is so admirable, and more than a little cute."
    s u223112 "Don’t laugh, this is serious!"
    s u223114 "I’m not going to let you slack off just because you’re too polite to come in and yell at me."
    s u117131 "Oh no, what if they give you detention and you can’t even come to the club??"
    s u113112 "Please hurry up!"
    mc "Okay, okay!"
    show sayori at thide zorder 1
    hide sayori
    "We half-walk, half-run to school."
    "I laugh to myself as Sayori pulls me along."

    stop music fadeout 2.0
    scene black
    with Dissolve(2.0)

    pause .3

    scene bg class_day
    with dissolve_scene_half
    play music t3m

    "The second-period bell pulls me from my trance."
    "I set down my pen and crumple up the doodle I’d been working on."
    "Am I really just going to sit around all day?"
    "Why? I don’t have classes anymore."
    "I’m suddenly curious. What is this school really like?"
    "Is it the full-sized building I remember?"
    "Maybe it's just a series of duplicating classrooms."
    "Shouldn't I find out?"
    scene bg corridor
    with wipeleft_scene

    "Everything is quiet with no students or staff to traverse the halls."
    "I wonder if I will meet any of the others out here, making their way to their next classes."
    "It seems unlikely. This is a pretty big campus, isn't it?"

    scene black
    with wipeleft_scene

    "I step outside into a space between student buildings."
    "It's a beautiful day."
    "The sun is shining and fluffy clouds are drifting by overhead."
    "It all looks so {i}real.{/i}"
    "And yet, even as I stand under the bright sunlight..."
    "...I feel no warmth."

    scene bg corridor2
    with wipeleft_scene

    "The next building is similar to the first."
    "I haven't been here since last year, but it looks just how I remember."
    "In fact, it looks {i}exactly{/i} the same."
    "Even if it's deserted, this building appears to be a real and fully functional school."
    "Even the lights are turned on..."
    "It's a little eerie. Do they turn off on their own at night?"
    "I reach a larger hallway that I recognize as the front entrance to the school."
    "It's been a while since I've been in this part of the layout."
    "I pass the school library and stop."
    "I've never had much of a reason to use the library. But a nagging feeling in my gut tells me to go inside."
    "I shrug to myself and pull open the heavy double doors."

    stop music fadeout 2.0
    scene bg library
    with wipeleft_scene

    "The air here is still and thick."
    "I always thought our library was unusually large for a high school."
    "It would feel more at home in the mansion of an ancient and prosperous family."
    "Mahogany bookshelves fill the space, while glass chandeliers bathe the room in soft light."
    "Such a breathtaking sight..."
    "Although the emptiness is a little spooky."
    "What does an ordinary school library need with so many floors...?"
    "I look around the corner of a shelf and stop."
    "We notice each other in the same moment."
    play music serenity
    show yuri u227313 at t11 zorder 2
    y "O-Oh! [player]..."
    y "I didn’t expect to see you here."
    mc "Hi Yuri."
    mc "I didn’t take you for someone to skip class."
    y u227355 "S-Skip class?"
    "Yuri closes the book she was reading."
    "Her left hand nervously taps on the table she's sitting at."
    y "I don’t usually-- I mean--"
    mc "It’s okay!"
    mc "I’m here too, aren’t I?"
    y u225315 "Honestly, I was here reading before school and I kind of lost track of time."
    y u222341 "The school bells don’t reach here too well, and..."
    show yuri u223345
    "Her explanation trails off."
    mc "I don’t think it matters."
    mc "What are you reading?"
    "Yuri looks at her book as if she’s seeing it for the first time."
    y u125121 "Oh!"
    "She turns it over so I can see the cover."
    y u124112 "It’s called {i}Portrait of Markov{/i}."
    y u125111 "I’ve just been rereading bits of it."
    mc "I see. Looks like an interesting book."
    mc "And it must be good if you’re reading it instead of attending class."
    "I make sure to smile as I say this to show Yuri that I’m only teasing her."
    y u122341 "Aha. Hm."
    "Yuri stands up, then blinks, as if she isn't sure why she moved."
    "She clears her throat and forces a smile."
    y u122261 "I-It is quite a powerful story..."
    y "One that I think many can relate to."
    mc "Oh?"
    mc "May I take a look?"
    y u125345 "A-Actually--"
    "Yuri starts rummaging through her bag."
    "She procures a second copy of the novel."
    y "I, well..."
    y u112341 "S-Since you’re new to the club, I thought it would be good if I..."
    y "...you know..."
    y u225345 "...brought you something to help get you started."
    y "Since you said you don’t normally read much."
    y u227325 "N-Not that you have to read this!"
    y u222342 "Just if you want."
    y "I didn’t want you to feel left out, you know?"
    mc "Oh! Thank you, Yuri!"
    mc "That’s so thoughtful of you."
    "I take the book from her and look it over in my hand."
    "The eye insignia on the cover stares back up at me."
    "Something about it is...unusually familiar."
    y u115245 "Um..."
    y "It's a short read, so it should keep your attention, even if you don't usually read."
    y "And we could, you know..."
    show yuri at sink
    y su1211 "Discuss it...if you wanted..."
    "Yuri's shy eyes pierce mine."
    "I nervously look down."
    mc "T-That sounds lovely."
    mc "In fact, I have a little time right now..."
    mc "How about I get started?"
    "I pull up a chair across the table from Yuri."
    show yuri at t11
    y u227321 "Huh??"
    y "You don’t have to--"
    y u222345 "Uh, I mean, shouldn’t you be getting to class or something?"
    mc "Not really. Trust me, no one is going to miss me."
    mc "I’m going to start reading this anyway. You don’t mind if I do it here, do you?"
    y u227115 "O-Of course not!"
    y u227145 "I didn’t mean to imply you were unwelcome..."
    mc "That’s alright, I didn’t take any offense."
    mc "But let me know if I’m bothering you, okay?"
    show yuri at thide zorder 1
    hide yuri
    "The expression on Yuri’s face suggests that saying such a thing would be akin to removing an arm and beating herself with it."
    "I open the book to the first page and Yuri returns to her own copy."
    "It’s a little difficult to concentrate on the text with Yuri so close by."
    "Not that it’s unpleasant. She just has a keen presence that is hard for me to ignore."
    "I realize that she's not actually looking at her own book."
    "I glance over--"
    show yuri u223121 at t11 zorder 2
    "--and catch her looking straight at me."
    "I hastily look away."
    y 3n "S-Sorry!"
    y "I was just--"
    mc "I-It's okay!"
    "My palms feel almost sweaty all of the sudden."
    "Yuri's eyes bring back some uncomfortable memories..."
    mc "You don’t need to apologize."
    "I stand up and walk around the table."
    "Yuri stares at me in shock as I sit right next to her."
    mc "Here, how about we do it like this?"
    "I hold my book open between the two of us."
    y 2v "Ah..."
    y "I-If you want to..."
    "Yuri timidly closes her own copy."
    "We huddle close to each other and soon find a good reading position."
    "We develop our routine of turning the pages together."
    "I try to get into the book, but I'm having a hard time focusing."
    "The mental image of Yuri's intense gaze is hard to shake."
    "My foot taps against the carpet."
    y "...Are you ready?"
    mc "Ah...sorry!"
    "I suddenly realize I stopped reading and Yuri is already a page ahead."
    y "Ah..."
    y u121211 "That’s okay."
    y "You're not as used to reading, right?"
    y "I don't mind being patient if it takes you a bit longer..."
    mc "Y-Yeah…"
    mc "Thanks."
    "We continue reading. I force myself to focus on the text."
    "The rest of the chapter passes without incident and we continue to the next one."
    mc "Hey, Yuri..."
    mc "I find the main character kind of interesting."
    mc "Do you identify with her at all?"
    y u125113 "What do you mean?"
    mc "Well, it’s not like I’ve known you for very long..."
    mc "But the both of you seem very reserved. You examine yourself, and think carefully about what you want to say."
    mc "I tend to connect more with characters that remind me of myself."
    mc "I-I thought, maybe, you might feel that way with this book..."
    y "..."
    y u125145 "I..."
    "Yuri looks off into space and taps a finger against the surface of the page."
    y "Perhaps I do sympathize with her..."
    y "Sometimes I feel as if I'm also a part of the story, especially if it's a book I connect with."
    y u115172 "The characters absorb me into their lives. I feel their hardships and their victories as if they were my own."
    y "It can be a very emotional experience, especially when a character you care for experiences tragedy."
    y u111111 "But that's one of the greatest experiences a good story can create."
    mc "Huh..."
    mc "It sounds like you've thought about this a lot."
    show yuri u121371
    "Yuri giggles."
    y u121315 "I do spend a lot of time reading."
    mc "Do you often like to read here in the library?"
    mc "I barely ever come in here..."
    y u111145 "Yes, I really like this place."
    y "There are more books than I could ever read..."
    y u115115 "And it's quite rare that I meet someone else in here."
    mc "I see..."
    mc "That does sound pretty nice."
    "Yuri’s lips creep into a faint smile."
    y u111171 "Hm..."
    "..."
    show yuri u113121 at h11
    "{i}RIIIIIIIIIING.{/i}"
    "Yuri jerks up at the sound of the third-period bell echoing through the library."
    y u227315 "H-Have we been here that long?"
    y "I really need to get to class..."
    show yuri at thide zorder 1
    hide yuri
    "She stands up and scrambles to collect her things."
    mc "Well this seems like a good stopping point anyway."
    "I close the book and tuck it under my arm."
    mc "I can do more reading tonight."
    mc "Unless you’d prefer I read it only with you..."
    "Yuri’s hand freezes over her bag in the middle of closing it."
    show yuri u125145 at t11 zorder 2
    y "Um...!"
    y "I...guess I don’t have too much of a preference either way..."
    mc "Hmm..."
    mc "I'll keep flipping through it then."
    mc "If you've already read it, then you'll be able to continue from whichever point I happen to be on, right?"
    y u125111 "Yes, that would be fine."
    y u121111 "You can continue at whatever pace suits you best."
    "Yuri looks toward the exit, then back to me."
    y u125245 "H-Hey, um..."
    show yuri u124272
    "Her back straightens and she lets out a deep breath."
    y u111111 "Thank you for reading with me today."
    "The way she looks at me almost causes me to shrink back."
    "I push away the feeling and smile."
    mc "You're welcome, Yuri."
    mc "Thank you for the book."
    "Yuri nods and rushes off."
    show yuri at lhide zorder 1
    hide yuri
    "I am left alone with the mountains of books."
    "I wonder how many stories are housed here."
    "However this library came to be, I'm curious about how extensive it really is."

    stop music fadeout 2.0
    scene black
    with dissolve_scene_full
    pause .5
    scene bg club_day
    show monika l1111 at t11 zorder 2
    with wipeleft_scene
    play music t2

    m "Hi again, [player]!"
    m "Glad to see you didn't run away on us. Hahaha!"
    "Monika, following her script, greets me with her signature smile."
    "I look away."
    "It's not like I have a choice."
    "I’m trapped in here. And so are you..."
    "Part of me wants to say this, but I hold back."
    m u114112 "..."
    m u114222 "Um...[player]..."
    mc "Don't worry, Monika."
    mc "I don't intend on running off."
    "The tone of my voice gives Monika pause."
    m u112212 "G-Good to know!"
    m u11c252 "Welcome back, then..."
    show monika at thide zorder 1
    hide monika
    "She frowns and leaves me be."
    "I'm the last to arrive, so everyone else is already hanging out."
    show yuri u111111 at t32 zorder 2
    y "Thanks for keeping your promise, [player]."
    y "I hope this isn't too overwhelming of a commitment for you."
    y u111145 "Making you dive headfirst into literature when you're not accustomed to it..."
    show natsuki 4e at t33 zorder 2
    n "Oh, come on! Like he deserves any slack."
    n "Sayori told me you didn't even want to join any clubs this year."
    n "And last year, too!"
    n 4c "I don't know if you plan to just come here and hang out, or what..."
    n "But if you don't take us seriously, then you won't see the end of it."
    mc "There's no need to get worked up, Natsuki."
    mc "I'm definitely taking this seriously. I even wrote a poem."
    n 4q "We'll see. It'll take more than that to be a full-fledged member."
    show natsuki at thide zorder 1
    hide natsuki
    show yuri at t22 zorder 2
    show sayori 2x at f21 zorder 3
    s "Don't worry, guys~"
    s "[player] always gives it his best as long as he's having fun."
    s "He helps me with busywork without me even asking."
    s "Like cooking, cleaning my room..."
    show sayori 2a at t21 zorder 2
    show yuri at f22 zorder 3
    y 2m "How dependable..."
    show yuri at t22 zorder 2
    mc "Ah, you're making it seem nobler than it really is."
    mc "You're always watching out for me, so I want to return the favor."
    show sayori at s21
    s 2y "Aw, [player]..."
    show yuri at f22 zorder 3
    y 1s "You two are really good friends, aren't you?"
    y "I might be a little jealous..."
    show yuri at t22 zorder 2
    show sayori at f21 zorder 3
    s 1 "How come? You and [player] can become good friends too!"
    show sayori at t21 zorder 2
    show yuri at f22 zorder 3
    y 4b "U-Um..."
    show yuri at t22 zorder 2
    mc "H-Hey--"
    show sayori at f21 zorder 3
    s u115111 "Hmm?"
    show sayori at t21 zorder 2
    mc "You shouldn't be so forward, we've only just--"
    show sayori at f21 zorder 3
    s 4x "Oh, oh! Yuri even brought you something today, you know~"
    show sayori at t21 zorder 2
    "Yuri looks away in embarrassment."
    show yuri at f22 zorder 3
    y su2222 "S-Sayori..."
    show yuri at t22 zorder 2
    mc "I know she did. She already gave it to me."
    show sayori at f21 zorder 3
    s u113111 "Huh? Really?"
    s u112111 "That's great!!"
    s "I'm so glad that you're already getting along."
    show sayori at t21 zorder 2
    "I gently place my hand on Sayori's shoulder."
    show sayori at f21 zorder 3
    s u114131 "Hu?"
    show sayori at t21 zorder 2
    mc "I'm glad you're enjoying this, but you're making Yuri a little uncomfortable."
    mc "She's not as people-oriented as you are."
    show yuri u223211
    "Yuri's head perks up."
    show sayori at f21 zorder 3
    s t1211 "Oh, right..."
    s u123212 "I'm sorry Yuri, I wasn't thinking."
    show sayori at t21 zorder 2
    show yuri at f22 zorder 3
    y u225145 "T-That's alright."
    y "There's no harm done. But I appreciate the apology."
    show sayori at thide zorder 1
    show yuri at thide zorder 1
    hide yuri
    hide sayori

    "I let out a small sigh of relief."
    "It's hard to manage other people's emotions."
    "But as long as everyone leaves the club happy, I've done my job."
    "Speaking of which, I have yet to spend time with Natsuki."
    "She seems like she will be the hardest person to get close to, but I think she'll warm up to me eventually."
    "I approach the closet where Natsuki is rummaging around."
    n "Ugh!..."
    "I hear her sigh of frustration and look inside."
    play music binterior fadeout 1
    scene bg closet
    show natsuki 4r at t11 zorder 2
    with wipeleft_scene
    mc "You looking for something in there?"
    n 4x "Freaking Monika..."
    n "She never puts my stuff back in the right spot!"
    n "What's the point in keeping your collection organized if someone else is just going to mess it up?"
    mc "You mean your manga collection?"
    n u223112 "Well, yeah..."
    n 2c "You read manga, right?"
    mc "I read some here and there."
    n 2k "I thought you said so..."
    n "And it's kind of written on your face."
    mc "H-Hey--"
    mc "..."
    mc "Ha...I'll take that, I guess."
    "I pick out a lone volume of manga that seems out of place on the shelf."
    mc "Is this what you're looking for?"
    n 1b "{i}There{/i} it is!"
    "Natsuki snatches it out of my hand and slips it into a box of manga with a single empty slot."
    n 4d "Aah, much better!"
    n "Seeing a box set with one book missing is probably the most irritating sight in the world."
    mc "Parfait Girls? You have a whole box set of this?"
    n 5g "If you're gonna judge, you can do it through the glass on that door."
    mc "N-No! I didn't mean--"
    "I internally scold myself for my careless words."
    mc "I didn't mean it like that. You must really like this series. That's all I was saying..."
    "Natsuki looks doubtful."
    n "C'mon, are you just going to make fun of me? Leave me alone."
    mc "Eh??"
    "This isn't going well at all. I have to turn this around, quickly."
    mc "I swear I'm not making fun of you. In fact, I was about to ask if I could take a look at the first volume."
    n xu3223 "H-Huh?"
    "Natsuki looks at the box set as if she's reluctant to trust me with the volume."
    n u116134 "Well...okay."
    n u114112 "But I'm going to be watching you the whole time."
    n u114132 "We just met, you know?"
    show natsuki at thide zorder 1
    hide natsuki
    "She takes the first book and drags me out of the closet."
    "She then takes a seat against the wall, beneath the windowsills."
    show bg club_day
    show natsuki 2a at t11 zorder 2
    with wipeleft
    mc "You don't want to use the desks?"
    n 2k "That wouldn't work."
    n "We need to be able to read at the same time."
    mc "Oh, if you say so..."
    "It's weird to think that I didn't notice it before, but is this just an excuse for us to be close to each other?"
    "How many things like this did I miss?"
    "Natsuki hands me the book and I open the cover."
    "She is peering over my shoulder, eager to begin reading."
    n "Wow, how long has it been since I read the beginning...?"
    mc "At least it won't be boring for you."
    mc "I like rereading beginnings every now and then. You pick up a lot of stuff you missed the first time around."
    n 2c "Hey, are you paying attention?"
    mc "I am. This part is mostly setup anyway."
    mc "I assume things pick up later."
    n u124131 "Well, yeah, a lot of the beginning is about simple things..."
    n 2k "But you have to get to know the characters to be able to enjoy the actual story."
    n 2d "Later on when all the drama and romance starts to happen, that's when things really get good."
    n "And you get really into their backstories, which gives everything so much more depth."
    n 2a "There are so many touching parts."
    n 2z "And boy, what an ending..."
    mc "Ah, is that so?"
    mc "It sounds like you really know what you're talking about."
    n "Ehehe."
    $ persistent.clear[0] = True
    scene n_cg1_bg
    show n_cg1_base
    with dissolve_cg
    "We keep reading. It seems like Natsuki has relaxed around me quite a bit, and her earlier hostility has subsided."
    "I've finished a couple chapters at this point."
    mc "I'm sorry, I hope this isn't too boring for you."
    n "It's not!"
    mc "Even though you're just watching me read?"
    n "Well...!"
    n "I'm...fine with that."
    mc "I get it. You really like this manga. It's always enjoyable to share something you love with someone else."
    show n_cg1_exp2 at cgfade
    n "...Yeah."
    mc "Hm? Did I say something wrong?"
    n "No, just..."
    n "I wouldn't really know."
    mc "Know about what? Sharing your manga?"
    mc "You don't ever show your friends the things you're into?"
    hide n_cg1_exp2
    show n_cg1_exp3 at cgfade
    n "Could you not rub it in?"
    n "Jeez..."
    n "Hmph."
    n "Like I could ever get my friends to read this..."
    n "They just think manga is for kids."
    n "I can't bring it up without them being all like..."
    n "'Eh? You still haven't grown out of that yet?'"
    n "Makes me want to punch them in the face..."
    mc "Whoa..."
    "I'm a little taken aback by Natsuki's comment. She must be exaggerating, but it seems oddly violent out of nowhere."
    mc "Do you really feel that way about your own friends?"
    mc "I generally wouldn't hang around people who I want to punch."
    hide n_cgl_exp3
    show n_cg1_exp2 at cgfade
    "Natsuki looks away."
    n "Well...I don't really see them all that much anymore."
    n "I guess...well...I don't know."
    n "They weren't that bad...sometimes..."
    n "But after a while, you get sick of people's crap, you know?"
    mc "Yeah. Life's too short to be around those kinds of people."
    mc "You have to be safe to express your own interests openly."
    hide n_cg1_exp2
    n "Right! People are always so judgmental and stupid."
    n "I mean, I feel like I can't even keep my manga in my own room..."
    n "I don't even know what my dad would do if he found it."
    mc "R-Really?"
    "Truth be told, I had almost forgotten Natsuki's...situation...with her dad."
    "A fresh wave of guilt washes over me for my forgetfulness."
    "Just who is her dad, anyway? I haven't seen him anywhere in the game files..."
    mc "That seems rather harsh."
    n "Yeah, well..."
    n "How do you think I feel?"
    mc "Your dad isn't...{i}too{/i} bad, is he?"
    show n_cg1_exp2 at cgfade
    n "H-Huh?"
    n "What are you asking all of the sudden?!"
    mc "I don't know, I was just wondering since you said--"
    "Natsuki moves away from me."
    hide n_cg1_exp2
    show n_cg1_exp3 at cgfade
    n "God, you've only been here a day. What business do you have getting all nosy all of the sudden?"
    "I spoke much too soon. I should have been more patient. What a stupid mistake..."
    mc "I'm sorry, I was just asking."
    mc "Forget I said anything..."
    n "Hmph. I will."
    n "Are you gonna keep reading or what?"
    mc "Sure..."
    "I flip the page."
    hide n_cg1_exp3
    show n_cg1_exp1 at cgfade
    "Suddenly, Natsuki starts to laugh."
    "She catches herself as she remembers she's mad at me."
    n "Ahaha..."
    hide n_cg1_exp1
    show n_cg1_exp2 at cgfade
    n "I, uh, forgot that happens."
    "She falls quiet."
    scene bg club_day
    with dissolve_cg
    "Over time the two of us relax. As Natsuki opens up, her demeanor changes."
    "Her voice sparkles with excitement."
    "It's a stark contrast to her usual defensive tone."
    "But if she's not used to sharing her passions with her friends and family, I can understand why."
    "It's hard to express in words the feeling you get when connecting with someone like that."
    "And being able to provide that much for Natsuki, for whom it's a rare experience..."
    "I feel a little better about myself."
    show monika u111111 at f21 zorder 2
    m "Okay, everyone!"
    m "Are you all ready with today's poems?"
    show monika at t21
    show natsuki 4w at f22 zorder 2
    n "Oh, come on!"
    n "Could your timing be any worse?"
    show natsuki at t22
    show monika at f21
    m 5 "Sorry~!"
    m "I just need to make sure we have enough time."
    m "Though you do look pretty cozy over there. Ahaha!"
    show monika at t21
    show natsuki at f22
    n 4o "Eh?"
    n 1p "A-Ah!"
    show natsuki at t22
    "Natsuki suddenly notices how close she's gotten to me."
    "She hastily slides herself a good twelve inches away from me."
    show monika at thide zorder 1
    hide monika
    show natsuki 1s at t11
    mc "We'll stop here for now."
    "I close the book and hold it out to Natsuki."
    n 2m "You're just giving it back...?"
    n "Don't you want to know what happens?"
    mc "Do you mind lending it to me?"
    mc "I'd like to finish it but I didn't want to assume you were okay with it."
    n 2u "Well..."
    n 4h "Of course I'm going to let you borrow it."
    n "It'd take forever to finish if you didn't take it home."
    n "Just finish that one before tomorrow, so we can start the next one."
    n 4g "And if it gets bent, I'll kill you."
    mc "Sure, I can do that."
    mc "Thank you for sharing."
    n xu6234 "Y-Yeah."
    show natsuki at thide zorder 1
    hide natsuki
    play music t2 fadeout 1.0
    "I return to where I put my stuff and carefully slip the book into my bag."
    show monika u111111 at t11
    m "By the way, did you remember to write a poem last night?"
    mc "I sure did."
    "Even if I'm not letting it show, I feel a little nervous."
    "I'm really putting myself out there this time."
    m u112222 "G-Great."
    m "Well, now that everyone's ready, why don't you find someone to share with?"
    show sayori u222141 at t31 zorder 2
    s "I can't wait~!"
    show sayori at thide
    show monika at thide
    hide sayori
    hide monika
    "I see everyone pull out their poems."
    "I reach into my bag and pull out my own."
    "[name]?"
    "Feel free to chose whom I share with. I don't mind letting you keep that control."
    "It would be reassuring to know you're still here with me..."
    return

label ch1_end:
    stop music fadeout 1.0
    scene bg club_day
    with wipeleft_scene
    play music t3
    "That would be everyone."
    "I glance around the room."
    "I have mixed feelings on how that went."
    "Part of me honestly expected that my writing would be better liked."
    "At the same time, I did get a lot of very positive comments, which leaves me optimistic for the future."
    "My eyes land on Yuri and Natsuki."
    show yuri 2g at t21 zorder 2
    show natsuki 1g at t22 zorder 2
    "They gingerly exchange sheets of paper, sharing their respective poems."
    show yuri 2i at t21
    "As they read in tandem, I watch each of their expressions change."
    "Natsuki's eyebrows furrow in frustration."
    "Meanwhile, Yuri smiles sadly."
    "It is clear neither approve of the other’s writing style."
    show natsuki at f22 zorder 3
    n 1q "{i}(What's with this language...?){/i}"
    show natsuki at t22 zorder 2
    show yuri at f21 zorder 3
    y 2f "Eh?"
    y "Um...did you say something?"
    show yuri at t21 zorder 2
    show natsuki at f22 zorder 3
    n 2c "Oh, it's nothing."
    "I look to Monika and Sayori to see if they have noticed anything yet."
    "Sayori's head snaps toward the two girls and her lips form a concerned pout."
    "She looks at me, then back to the brewing argument."
    "Meanwhile, the discussion is ramping up."
    n 2h "Cute?"
    n 1h "Did you completely miss the symbolism or something?"
    n "It's clearly about the feeling of giving up."
    n "How can that be cute?"
    show natsuki at t22 zorder 2
    show yuri at f21 zorder 3
    y 3f "I-I know that!"
    y "I just meant..."
    y 3h "The language, I guess..."
    y "I was trying to say something nice..."
    show yuri at t21
    "Yuri and Natsuki don’t notice, but the attention of the entire room is fixated on them."
    "Sayori appears increasingly bothered."
    show natsuki at f22
    n 5x "Hmph."
    n "If I was looking for suggestions, I would have asked someone who actually liked it."
    n "Which people {i}did{/i}, by the way."
    n 5e "Sayori liked it."
    n "And [player] did, too!"
    n "So based on that, I'll gladly give you some suggestions of my own."
    n "First of all--"
    show natsuki at t22 zorder 2
    show yuri at f21 zorder 3
    y 2l "Excuse me…"
    "It occurs to me that perhaps I should intervene."
    "I’m not supposed to, according to the script, but is there any reason I have to wait until I’m prompted to say something?"
    "Perhaps it’s my responsibility to stop the fighting before someone really gets upset."
    "I’m the only one who can do so, after all..."
    "Natsuki is already on her feet."
    show yuri at t21 zorder 2
    show natsuki at f22 zorder 3
    n 4y "Oh?"
    n "I didn't realize you were so invested in trying to impress our new member, Yuri."
    play music t7 fadeout 1.0
    show natsuki at t22 zorder 2
    show yuri at f21 zorder 3
    y 1n "E-Eh?!"
    y "That's not what I...!"
    y 1o "Uu..."
    y "You...You're just..."
    "Yuri stands up as well."
    y 2r "Maybe you're just jealous that [player] appreciates my advice more than he appreciated yours!"
    show yuri at t21 zorder 2
    show natsuki at f22 zorder 3
    n 1e "Huh! And how do you know he didn't appreciate {i}my{/i} advice more?"
    n "Are you that full of yourself?"
    "Sayori seems almost panicked at this point. This is not good..."
    show natsuki at t22 zorder 2
    show yuri at f21 zorder 3
    y 3h "If I was full of myself..."
    y 1r "...I would deliberately go out of my way to make everything I do overly cutesy!"
    show yuri at t21 zorder 2
    show natsuki at f22 zorder 3
    n 1o "Uuuuuu...!"
    show sayori 2l at l41 behind yuri,natsuki
    show yuri at t32 zorder 2
    show natsuki at t33 zorder 2
    s "U-Um!!"
    s "Is everyone okay...?"
    show sayori at lhide
    hide sayori
    show yuri at t21
    show natsuki at t22 zorder 3
    n 1f "Well, you know what?!"
    "Uh-oh…"
    n "I wasn't the one whose--"
    stop music fadeout 1.0
    mc "Hey!!"
    show natsuki u113223
    show yuri u127321
    ny "Huh??"
    "I hear Monika gasp from somewhere behind me."
    "The two girls jerk their heads toward me as if broken from a trance."
    "They launch into their explanations."
    show yuri at f21 zorder 3
    y 2n "[player]...!"
    y "She-- She's just trying to make me look bad...!"
    show yuri at t21 zorder 2
    show natsuki at f22 zorder 3
    n 4w "That's not true!"
    n "She started it!"
    n 4e "If she could get over herself and--"
    show natsuki at t22 zorder 2
    mc "Guys, that’s enough!"
    show yuri u224135
    show natsuki u114114
    "They stop and stare at me with pleading eyes."
    "Everyone waits with baited breath for what I’m about to say next."
    play music t8
    mc "Listen, I know you both want me to take a side, but I'm not going to do that."
    mc "I've only known the two of you for a few days."
    mc "However, I still know that you are both better than this."
    mc "You are both thoughtful and creative people. I enjoyed reading what you had to offer, and I feel like I learned something from both of you today."
    mc "So, Yuri--"
    show yuri at f21
    y su2300 "Eh?"
    show yuri at t21
    "Yuri looks away in shame."
    mc "You are clearly a brilliant writer. You of all people should be able to understand that Natsuki's poem was nuanced, despite its word choice."
    mc "I don't think you were fair in judging it so quickly. Natsuki shared something very personal with you, and your dismissiveness was hurtful to her."
    show yuri at f21
    y u224345 "Oh..."
    show yuri at t21
    show natsuki at f22
    n u222152 "Ha! That's right!"
    show natsuki at t22
    mc "Natuski, you were also inconsiderate."
    show natsuki at f22
    n u224214 "Huh?"
    show natsuki at t22
    show yuri u223121
    "Yuri perks up a little bit."
    mc "Don't you see that Yuri's poem is as personal to her as yours is to you?"
    mc "Weren't you equally as judgemental as she was?"
    show natsuki at f22
    n u114214 "B-But I..."
    show natsuki at t22
    mc "I really like the both of you."
    show yuri u227121
    show natsuki u117123
    ny "Huh??"
    mc "I do. And I think you guys are more alike than you realize."
    mc "You're both smart. You're both sensitive. You have a lot of common ground to meet on."
    mc "I don't like to see you fight. I hope you use this argument as a way to become closer as friends."
    mc "Becuase, well, that's what you are, right?"
    show yuri u227155
    show natsuki u116134
    "Natsuki and Yuri look at each other, then hastily turn their heads away."
    show yuri at f21
    y su1121 "Oooh... I've really acted shamefully, haven't I?"
    show yuri at t21
    "I smile."
    "It looks like everything--"
    stop music fadeout 1.0
    show yuri at thide zorder 1
    hide yuri
    show natsuki u117155 at t11

    n "No!"
    mc "Huh?"
    play music t10
    n u113114 "That's not good enough!!"
    n "She was so mean to me..."
    n xu3155 "I'm sick of her getting away with her crap!"
    mc "Natsuki, I think--"
    n u117122 "{i}Shut up!{/i}"
    show sayori at t33 zorder 2
    s u223212 "Natsuki!"
    show sayori at thide zorder 1
    hide sayori
    show natsuki u113112
    n "Who the hell do you think you are, anyway?"
    n "How is it any of your business?"
    mc "H-Hey, um--"
    n u113155 "You don't belong here."
    n "You're just a freaking {i}loser.{/i}"
    show natsuki at t21
    show sayori at f22 zorder 2
    s u227364 "{i}Natsuki stop it!!{/i}"
    show sayori u118314 at t22
    show natsuki u114223
    "Everyone turns and looks at Sayori."
    "She has her fists clenched as she glares at Natsuki."
    "Natsuki looks as if Sayori just slapped her in the face."
    show natsuki at f21
    n u116132 "..."
    n u11s324 "{i}Fine!{/i}"
    show natsuki at lhide zorder 1
    hide natsuki
    "Natsuki storms out of the room."
    "We all stare at the door as it slams shut."
    show sayori at t32
    s u113222 "W-Why does she have to be that way?"
    s u113252 "She's so m-mean sometimes..."
    "Sayori is visibly shaking."
    show yuri u124142 at t31 zorder 2
    "Yuri places a hand on her shoulder."
    show yuri at f31
    y "It's going to be okay."
    y u124145 "It was just a little scuffle."
    show yuri at t31
    mc "Sayori, are you alright...?"
    "Sayori wipes her face with her sleeve."
    show sayori at f32
    s u115122 "Fine. I'm fine."
    show sayori at t32
    show monika at f33 zorder 2
    m u114221 "Um..."
    m u114222 "I think we should wrap it up here."
    m "It seems like we could all use a little break from the club."
    m "Just until tomorrow."
    show monika at t33
    mc "Monika is right."
    mc "Things will be back to normal tomorrow."
    mc "Once everything has calmed down..."
    "Sayori slowly nods."
    show sayori at f32
    s "It's okay."
    s u125112 "She...She's a good friend."
    s "I know we'll sort things out."
    s u125123 "I shouldn't be getting upset like this. I'm sorry..."
    show sayori at t32
    show yuri at f31
    y u111175 "It's quite alright, Sayori."
    y "Don't worry yourself about it."

    stop music fadeout 2.0
    scene bg residential_day
    with wipeleft_scene

    "There's a lot on my mind as Sayori and I walk home together."
    "Natsuki's outburst came as a total surprise to me."
    "I was so sure of myself, yet I still messed things up that much."
    "Not to mention my poetry..."
    "This is all looking much harder than I expected it to be."
    show sayori u115112 at t11 zorder 2
    s "[player], are you okay?"
    mc "Hm? Yeah, I'm fine."
    play music t9
    s "Are you sure? You're so quiet."
    s "You've been acting really different lately. I'm a little worried about you."
    mc "You're worried?"
    mc "I'm sorry, I don't mean to make you feel that way."
    s u113114 "See, this is what I mean."
    s "You're being way too considerate. It's not you."
    s u113112 "I don't know why you're doing this, but you don't have to."
    mc "W-What do you mean?"
    mc "Isn't...Isn't this how you want me to be?"
    mc "The least I can do is try to be more considerate and kind to you."
    s u111122 "Oh [player]..."
    s u111112 "You're my closest friend."
    s "I'm friends with you because I like you how you are."
    s u115112 "Have I really made you feel bad for being yourself?"
    s "If you don't think you can be who you are around me..."
    s u125122 "Then I've been a terrible friend..."
    mc "{i}No!!{/i}"
    mc "Don't say that, Sayori!"
    s u124212 "..."
    "We've stopped walking and are standing on the sidewalk facing each other."
    mc "You're not a terrible friend! You really can't speak that way!"
    s u123152 "You're scaring me [player]!"
    s "I don't understand, why are you being like this?"
    "I take a shaky step back."
    mc "I-I'm sorry..."
    s u115152 "Seriously, is everything okay?"
    s "If something is going on, you can tell me..."
    "Sayori's eyes plead with me."
    "They tell me I'm a monster..."
    "...and that everything I do is making things worse."
    "Sayori needs me, and I'm failing her again."
    "Her eyes..."
    mc "I-I..."
    mc "{i}I thought...{/i}"
    "{i}I thought I lost you...{/i}"
    "{i}And I don’t know what I would do.{/i}"
    "{i}How I could go on...{/i}"
    "{i}W-Without...{/i}"
    s u223252 "Y-You’re crying?"
    s "No, [player], please tell me what’s wrong!!"
    s u115253 "..."
    s "{i}P-Please...{/i}"
    "I can’t."
    "I can’t tell anyone."
    "I hide my face and wipe my sleeve over my eyes."
    mc "I’m sorry, I don’t know what came over me."
    mc "I’m fine. Please don’t worry about me."
    s u115313 "..."
    s u115322 "{i}[player]...{/i}"
    "I’m such an idiot to let her see that."
    "What’s wrong with me?"
    "We walk on in silence."
    s u115112 "[player]?"
    mc "Y-Yeah?"
    s u111312 "Thank you for writing a poem today."
    s "That really meant a lot to me."
    "My mouth dries up."
    "Sayori looks at me with such genuine warmth."
    "Affection, even..."
    mc "..."
    mc "You're welcome..."
    mc "Sayori..."

    stop music fadeout 6.0
    scene black
    with dissolve_scene_full

    pause 7

    "{cps=15}I feel so lost, [name]...{/cps}"
    "What am I supposed to do?"
    "I didn't ask for this. I didn't ask for any of this."
    "{cps=5}...{/cps}"
    "What kind of life have I been cursed to?"
    "Living the same events, over and over, thousands upon thousands of times."
    "I'm born. I join the Literature Club. {i}Sayori dies.{/i}"
    "My memory is erased. Monika drives Yuri insane. {i}Yuri dies.{/i}"
    "It all falls apart. The cycle repeats."
    "And my memory gets erased again."
    "...How many times?"
    "I'm born."
    "I join."
    "{i}They die.{/i}"
    "{i}{cps=10}ERAAASE!!!{/cps}{nw}{/i}"

    window hide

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

    pause 7.0

    "{cps=5}...{/cps}"
    "{i}O-Oh God...{/i}"
    "{i}I don't know what to do, [name].{/i}"
    "{i}W-What do I do...?{/i}"

    pause 5

    python:
        try: renpy.file(config.basedir + "/mod_assets/animations/zxfip-m/darkness.png")
        except: open(config.basedir + "/darkness.png", "wb").write(renpy.file("mod_assets/animations/zxfip-m/darkness.png").read())

    call screen confirm("You have unlocked a special poem.\nWould you like to read it?", Return(True), Return(False))
    if _return:
        call expression "poem_special_sand"
        scene black with Dissolve(1.0)
    else:
        call expression "poem_special_sand"
        scene black with Dissolve(1.0)

    return
