## Skywave — screens ---------------------------------------------------------
## Dark UI. The instrument panel is the centrepiece: real hotspots over the
## meters, a live needle that drifts while you're deciding, and a phase
## readout that reflects game state rather than paint.

init offset = -2

################################# BASE STYLES #################################

style default:
    font gui.text_font
    size gui.text_size
    color gui.text_color

style button_text is default:
    font gui.interface_text_font
    size gui.button_text_size
    idle_color gui.idle_color
    hover_color gui.hover_color
    selected_color gui.accent_color
    insensitive_color gui.insensitive_color

style label_text is default:
    font gui.interface_text_font
    size gui.label_text_size
    color gui.accent_color

style bar:
    ysize 30
style vbar:
    xsize 30

style frame:
    background Frame(Solid("#0a0d11ee"), 20, 20)
    padding (30, 24, 30, 24)


#################################### SAY #####################################

style window:
    xfill True
    yalign 1.0
    ysize gui.textbox_height
    background Solid("#05070aee")

style say_dialogue is default:
    xpos 92
    ypos 44
    xsize 1100
    line_spacing 6

style namebox:
    xpos 76
    ypos 6
    background Frame(Solid("#12181feb"), 18, 10)
    padding (24, 8, 24, 8)

style say_name is default:
    font gui.name_text_font
    size gui.name_text_size
    color gui.accent_color

screen say(who, what):
    window id "window":
        if who is not None and who != "":
            frame id "namebox" style "namebox":
                text who id "who" style "say_name"
        text what id "what" style "say_dialogue"
    if quick_menu:
        use quick_menu


#################################### INPUT ###################################
## Used once, for the last entry in the log. Styled as handwriting on paper.

screen input(prompt):
    zorder 60
    frame:
        xpos 300
        ypos 300
        xsize 700
        background Frame(Solid("#00000000"), 4, 4)
        vbox:
            spacing 10
            if prompt:
                text prompt style "say_dialogue" xpos 0
            input id "input":
                color "#2b2620"
                font "fonts/Lora-Variable.ttf"
                size 34
                xalign 0.0
                caret Solid("#2b2620", xsize=2, ysize=36)
    text "type, and press enter":
        xpos 300
        ypos 372
        size 18
        color "#6d6455"


#################################### CHOICE ##################################

style choice_button is default:
    xsize 980
    xalign 0.5
    padding (34, 15, 34, 15)
    background Frame(Solid("#080b0fd8"), 14, 10)
    hover_background Frame(Solid("#16222bf0"), 14, 10)

style choice_button_text is default:
    font gui.text_font
    size gui.text_size
    idle_color gui.idle_color
    hover_color gui.hover_color
    xalign 0.5
    text_align 0.5
    layout "subtitle"

screen choice(items):
    vbox:
        xalign 0.5
        yalign 0.5
        spacing 14
        for i in items:
            textbutton i.caption action i.action style "choice_button"


############################ THE INSTRUMENT PANEL ############################
## Hotspots sit over the meters drawn in bg_panel.png. Coordinates come from
## the art generator, so the buttons and the paint can never drift apart.

transform needle_creep(a0, a1, secs):
    subpixel True
    xanchor 0.5 yanchor 0.5
    transform_anchor True
    rotate a0
    ease secs rotate a1

transform t2_flicker:
    alpha 1.0
    ease 1.6 alpha 0.72
    ease 1.6 alpha 1.0
    repeat

screen meters_panel(prompt, pd, hr, seen_set):

    ## live needle on the tower-2 current-ratio meter. It creeps while you
    ## read, and nothing in the dialogue ever mentions that it moved.
    $ _a0 = -120 + 240 * min(max((pd - 0.2) / 4.0, 0.0), 1.0)
    $ _a1 = -120 + 240 * min(max((pd + 0.18) / 4.0, 0.0), 1.0)
    add "images/needle.png" at needle_creep(_a0, _a1, 14.0) xpos 790 ypos 210

    ## live tower-2 phase readout
    $ _t2 = ("+%.1f" % pd) if pd >= 0 else ("%.1f" % pd)
    text "[_t2]":
        xpos 369 ypos 484
        xanchor 0.5
        font "fonts/Mono.ttf"
        size 34
        color ("#e27a60" if pd >= 3.0 else "#96c8be")
        at (t2_flicker if pd >= 3.0 else None)

    ## hotspots
    for tag, x, y, r, lbl in [
            ("plate",  250, 210,  96, "plate voltage / current"),
            ("common", 520, 210,  96, "common point current"),
            ("ratio",  790, 210,  96, "tower 2 current ratio"),
            ("phase",  355, 500, 235, "antenna monitor — phase"),
            ("listen", 900, 500, 165, "monitor receiver"),
        ]:
        ## a read instrument is disabled — except the receiver, whose reading
        ## genuinely changes between hearing it (early) and timing it (later).
        $ _spent = (tag in seen_set) and (tag != "listen")
        button:
            xpos (x - r)
            ypos (y - (105 if tag == "phase" else (110 if tag == "listen" else r)))
            xsize (r * 2)
            ysize (210 if tag == "phase" else (220 if tag == "listen" else r * 2))
            background None
            hover_background Solid("#7ed0be1c")
            sensitive (not _spent)
            action Return(tag)
            tooltip lbl
            if _spent:
                add Solid("#000000") alpha 0.42

    ## caption + tooltip
    frame:
        xalign 0.5
        ypos 640
        background Frame(Solid("#04070ae8"), 16, 10)
        padding (28, 12, 28, 12)
        has vbox
        spacing 4
        text prompt size 26 color "#9fb4c4" xalign 0.5
        $ tt = GetTooltip()
        if tt:
            text "[tt]" size 20 color "#7ed0be" xalign 0.5
        else:
            text "tap an instrument" size 20 color "#4d5a63" xalign 0.5

    textbutton "close the panel":
        xalign 0.5
        ypos 690
        action Return("close")
        text_size 22

    ## the room is still running underneath
    key "game_menu" action ShowMenu("save")


################################# QUICK MENU #################################

default quick_menu = True

screen quick_menu():
    zorder 100
    if quick_menu:
        hbox:
            xalign 0.5
            yalign 1.0
            yoffset -6
            spacing 26
            textbutton _("Back") action Rollback() text_size 19
            textbutton _("Skip") action Skip() alternate Skip(fast=True, confirm=True) text_size 19
            textbutton _("Auto") action Preference("auto-forward", "toggle") text_size 19
            textbutton _("Save") action ShowMenu('save') text_size 19
            textbutton _("Menu") action ShowMenu() text_size 19


################################# NAVIGATION #################################

screen navigation():
    vbox:
        xpos 78
        yalign 0.5
        spacing 10
        if main_menu:
            textbutton _("Begin") action Start()
        else:
            textbutton _("Save") action ShowMenu("save")
        textbutton _("Load") action ShowMenu("load")
        textbutton _("Preferences") action ShowMenu("preferences")
        textbutton _("About") action ShowMenu("about")
        if main_menu:
            textbutton _("Quit") action Quit(confirm=False)
        else:
            textbutton _("Main Menu") action MainMenu()
            textbutton _("Quit") action Quit(confirm=True)


################################## MAIN MENU #################################

screen main_menu():
    tag menu
    add "bg title"
    frame:
        xpos 40
        yalign 0.5
        xsize 300
        ysize 380
        background Solid("#03050899")
    use navigation
    text "SKYWAVE":
        xalign 0.5
        ypos 470
        font "fonts/Mono.ttf"
        size 62
        color "#cfd8dd"
        outlines [(2, "#000000", 0, 0)]
    text "970 kHz · Vernon, Colorado":
        xalign 0.5
        ypos 546
        font "fonts/Mono.ttf"
        size 20
        color "#7ed0be"
    text "v[config.version]" xpos 20 ypos 690 size 15 color "#4a5259"


################################## GAME MENU #################################

screen game_menu(title, scroll=None, yinitial=0.0):
    tag menu
    add "bg room dim"
    add Solid("#04070ad8")
    text title:
        style "label_text"
        size 40
        xpos 78
        ypos 38
    frame:
        xpos 350
        ypos 112
        xsize 870
        ysize 520
        background Solid("#0a0e13cc")
        if scroll == "viewport":
            viewport:
                yinitial yinitial
                scrollbars "vertical"
                mousewheel True
                draggable True
                side_yfill True
                vbox:
                    transclude
        else:
            vbox:
                transclude
    use navigation
    textbutton _("Return") action Return() xpos 78 ypos 630


################################## SAVE / LOAD ###############################

screen save():
    tag menu
    use game_menu(_("Save")):
        use file_slots(_("Save"))

screen load():
    tag menu
    use game_menu(_("Load")):
        use file_slots(_("Load"))

screen file_slots(title):
    fixed:
        vbox:
            xalign 0.5
            yalign 0.5
            spacing 18
            grid 3 2:
                spacing 16
                xalign 0.5
                for i in range(6):
                    $ slot = i + 1
                    button:
                        action FileAction(slot)
                        xsize 248
                        ysize 178
                        background Solid("#05080ccc")
                        hover_background Solid("#16222be0")
                        has vbox
                        spacing 6
                        add FileScreenshot(slot) xalign 0.5
                        text FileTime(slot, format=_("{#file_time}%b %d, %H:%M"), empty=_("— empty —")):
                            size 18
                            xalign 0.5
                            color gui.idle_color
            hbox:
                xalign 0.5
                spacing 8
                textbutton _("<") action FilePagePrevious()
                for page in range(1, 6):
                    textbutton "[page]" action FilePage(page)
                textbutton _(">") action FilePageNext()


################################# PREFERENCES ################################

screen preferences():
    tag menu
    use game_menu(_("Preferences"), scroll="viewport"):
        vbox:
            spacing 22
            xpos 28
            ypos 8
            hbox:
                box_wrap True
                spacing 80
                vbox:
                    spacing 6
                    text _("Display") style "label_text"
                    textbutton _("Window") action Preference("display", "window")
                    textbutton _("Fullscreen") action Preference("display", "fullscreen")
                vbox:
                    spacing 6
                    text _("Skip") style "label_text"
                    textbutton _("Unseen Text") action Preference("skip", "toggle")
                    textbutton _("After Choices") action Preference("after choices", "toggle")
            null height 10
            vbox:
                spacing 8
                text _("Text Speed") style "label_text"
                bar value Preference("text speed") xsize 540
                text _("Music Volume") style "label_text"
                bar value Preference("music volume") xsize 540
                text _("Sound Volume") style "label_text"
                bar value Preference("sound volume") xsize 540


#################################### ABOUT ###################################

screen about():
    tag menu
    use game_menu(_("About"), scroll="viewport"):
        vbox:
            spacing 14
            xpos 18
            ypos 8
            text "[config.name!t]" style "label_text" size 38
            text _("Version [config.version!t]")
            null height 6
            text "[gui.about!t]" xsize 780


################################### CONFIRM ##################################

screen confirm(message, yes_action, no_action):
    modal True
    zorder 200
    add Solid("#000000cc")
    frame:
        xalign 0.5
        yalign 0.5
        xsize 660
        background Frame(Solid("#0a0e13f6"), 24, 24)
        padding (44, 40, 44, 40)
        vbox:
            spacing 28
            xalign 0.5
            text _(message):
                xalign 0.5
                text_align 0.5
                layout "subtitle"
            hbox:
                xalign 0.5
                spacing 48
                textbutton _("Yes") action yes_action
                textbutton _("No") action no_action
    key "game_menu" action no_action


################################ SKIP INDICATOR ##############################

screen skip_indicator():
    zorder 100
    if renpy.is_skipping():
        frame:
            xpos 20
            ypos 20
            background Solid("#0a0e13d0")
            padding (16, 8, 16, 8)
            text _("Skipping") size 20 color gui.idle_color


#################################### NOTIFY ##################################

screen notify(message):
    zorder 250
    frame:
        xpos 38
        yalign 0.92
        background Solid("#0a0e13e6")
        padding (22, 10, 22, 10)
        text "[message!tq]" size 20
    timer 3.25 action Hide("notify")


##################################### NVL ####################################

screen nvl(dialogue, items=None):
    window:
        style "window"
        vbox:
            xpos 92
            ypos 20
            spacing 10
            for d in dialogue:
                text d.what
