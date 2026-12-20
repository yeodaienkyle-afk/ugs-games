#This is a copy of console.rpy from DDLC.
#Use this as a starting point if you would like to override with your own.

#Explanation for console.rpy
#This script defines the "fake console" that sometimes appears in the game when
#monika deletes characters


#Styling for the console text
style console_text_2:
    font "gui/font/F25_Bank_Printer.ttf"
    color "#00CC00"
    size 18
    outlines []
    #slow_cps 20

style console_text_console_2 is console_text_2:
    slow_cps 30

#image console_text_2 = ParameterizedText(style="console_text_console_2", anchor=(0,0), xpos=30, ypos=10)
#image console_2_history = ParameterizedText(style="console_text_2", anchor=(0,0), xpos=30, ypos=50)
#image console_caret_2 = Text(">", style="console_text_2", anchor=(0,0), xpos=5, ypos=10)

default console2history = []
image console_text_2 = ParameterizedText(style="console_text_console_2", anchor=(0,0), xpos=325, ypos=300)
image console_2_history = ParameterizedText(style="console_text_2", anchor=(0,0), xpos=325, ypos=340)
image console_caret_2 = Text(">", style="console_text_2", anchor=(0,0), xpos=225, ypos=300)

image cblink = "mod_assets/animations/blink.png"

#This defines a function that displays text in the console
label updateconsole2(text="", history=""):
    show console_caret_2 zorder 100
    show console_text_2 "_" as ctext zorder 100
    play sound "mod_assets/sound/typing.ogg"
    show console_text_2 "[text]" as ctext zorder 100
    $ pause(len(text) / 30.0)
    stop sound
    pause 0.5
    hide ctext
    show console_text_2 "_" as ctext zorder 100
    call updateconsole2history(history)
    pause 0.5
    return

#This function clears the console history
label updateconsole2_clearall(text="", history=""):
    $ pause(len(text) / 30.0 + 0.5)
    pause 0.5
    return

#Seems to be an unused alternative console function
label updateconsole_old(text="", history=""):
    $ starttime = datetime.datetime.now()
    $ textlength = len(text)
    $ textcount = 0
    show console_bg zorder 100
    show console_caret zorder 100
    show console_text "_" as ctext zorder 100
    label updateconsole_loop:
        $ currenttext = text[:textcount]
        call drawconsole(drawtext=currenttext)
        $ pause_duration = 0.08 - (datetime.datetime.now() - starttime).microseconds / 1000.0 / 1000.0
        $ starttime = datetime.datetime.now()
        if pause_duration > 0:
            $ renpy.pause(pause_duration / 2)
        $ textcount += 1
        if textcount <= textlength:
            jump updateconsole_loop

    pause 0.5
    hide ctext
    show console_text "_" as ctext zorder 100
    call updateconsolehistory(history)
    pause 0.5
    return

    label drawconsole(drawtext=""):
        #$ cursortext = "_".rjust(len(drawtext) + 1)
        show console_text "[drawtext]_" as ctext zorder 100
        #show console_text cursortext as ccursor zorder 100
        return

#This adds the passed text to the console history
label updateconsole2history(text=""):
    if text:
        python:
            consolehistory.insert(0, text)
            #if len(consolehistory) > 5:
            #    del consolehistory[5:]
            consolehistorydisplay = '\n'.join(map(str, consolehistory))
        show console_2_history "[consolehistorydisplay]" as chistory zorder 100
    return

#This hides all of the parts of the console
label hideconsole2:
    hide console_caret_2
    #hide ccursor
    hide ctext
    hide chistory
