default duo_event = 0
default duo_common = (None,None)
default duo_ch = 0
default duo_tags = ()
default duo_scape = None
default duo_layer = None
default duo_scene = ""
default duo_tint = None
default duo_verse_id = 0

init python:
    def duo_clear():
        store.duo_scape = None
        store.duo_layer = None
        store.duo_tint = None

    def duo_cue(event, files):
        for f in files:
            p = "duet/" + f
            if f.endswith(".ogg"):
                if not (renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending):
                    renpy.music.play(p, channel="sound", loop=False)
            elif f in ("images/aurelia_attic.webp","images/aurelia_loose.webp","images/vera_short.webp") or "silver_watch_" in f:
                store.duo_layer = p
            else:
                store.duo_layer = None
                store.duo_scape = p
        if event in (336,1135,1818):
            store.duo_tint = "#a175cf" if event==1818 else "#ff943e"
        if event in (336,720,1135,1818):
            renpy.music.stop(channel="iwt_room",fadeout=0.3)

    def duo_cut(ch):
        renpy.music.stop(channel="sound",fadeout=0)
        if not (renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending):
            renpy.movie_cutscene("duet/%d.webm" % ch)
        renpy.music.stop(channel="movie",fadeout=0)
        renpy.music.stop(channel="sound",fadeout=0)

screen duo_plate():
    add Solid("#0a0e13")
    if duo_scape and "/plans/" in duo_scape:
        add Solid("#eae4d6")
        if "w17_now" in duo_scape:
            add Transform("duet/plans/w17_old.png",xysize=(828,466),xalign=0.5)
        add Transform(duo_scape,xysize=(828,466),xalign=0.5,alpha=0.83)
    elif duo_scape:
        add Transform(duo_scape,xysize=(1280,720),fit="cover",align=(0.5,0.5))
    else:
        add Solid("#111a20") pos (80,91) xysize (1120,1)
        add Solid("#111a20") pos (80,101) xysize (1,295)
    if duo_layer:
        add Transform(duo_layer,xysize=(570,748),fit="contain",xalign=0.84,yalign=0.0)

screen duo_say(who, what):
    default hide_panel = False
    use duo_plate
    $ terminal = duo_ch == 0 and duo_event < 54
    $ big = persistent.iwt_part1_large
    $ top = 410 if big or len(what)>94 else 457
    $ ink = duo_tint or "#bbcad0"
    if duo_event == 1502 and not persistent.iwt_reduced:
        default first = True
        if first:
            add Transform("duet/images/align.webp", xysize=(1280,720))
            timer 1.0 action SetScreenVariable("first",False)
    if not hide_panel and not terminal:
        add Solid("#06090ddd") xysize (1280,64)
        text iwt_part1_title pos (72,15) size 24 color "#e3e6e7"
        text duo_scene pos (1208,19) xanchor 1.0 size 18 color "#c0cbd3" xmaximum 668
        add Solid("#06090df2") pos (0,top) xysize (1280,720-top)
        add Solid(ink) pos (72,top) xysize (1136,1)
        use iwt_part1_stain_edges(top,635-top)
        if who:
            text who id "who" pos (94,top+13) size 22 color ink
        if iwt_part1_view != "01 埃斯特・魏斯":
            text iwt_part1_view pos (1188,top+14) xanchor 1.0 size 18 color "#adbec8"
    if terminal:
        add Solid("#000")
    window:
        id "window"
        background None
        padding (0,0)
        margin (0,0)
        pos ((84,65) if terminal else (94,top+(51 if who else 30)))
        xysize (1092,470 if terminal else 635-top-(51 if who else 30))
        at Transform(alpha=(0.0 if hide_panel else 1.0))
        text what:
            id "what"
            font lamp_font
            color "#f0f0ec"
            size (32 if terminal else 30 if big else 26)
            line_spacing 7
            language "unicode"
            slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
    key "K_h" action ToggleScreenVariable("hide_panel")
    if not hide_panel:
        use iwt_part1_controls
        textbutton "隱藏 / H" pos (276,650) style "iwt_p1_tool" action ToggleScreenVariable("hide_panel")
    else:
        key "dismiss" action SetScreenVariable("hide_panel",False)

screen duo_verse(who, what):
    $ n = duo_verse_id
    default still = False
    add Solid("#080a0f")
    $ base = "duet/verse/%d" % n
    add (base+".png") xalign 0.5
    if not (still or persistent.iwt_reduced or renpy.is_skipping() or renpy.in_rollback()):
        add Movie(play=base+".webm", loop=False, image=base+".png", size=(720,720)) xalign 0.5
        timer 8.8 action SetScreenVariable("still",True)
    text iwt_part1_title pos (42,34) size 20 color "#c4cacf" xmaximum 220
    window:
        id "window"
        background None
        at Transform(alpha=0.0)
        text what id "what" slow_cps 0
    use iwt_part1_storage_keys
    key "game_menu" action ShowMenu("iwt_pause")
    key "K_TAB" action Function(iwt_part1_start_fast_skip)
    key "K_m" action Preference("all mute", "toggle")
    vbox:
        pos (1070,534)
        spacing 6
        textbutton "回退" style "iwt_p1_tool" action Rollback()
        textbutton "快轉 / TAB" id "p1_skip" style "iwt_p1_tool" action Function(iwt_part1_start_fast_skip)
        textbutton "選單" style "iwt_p1_tool" action ShowMenu("iwt_pause")

screen duo_slide(path, line):
    add Solid("#000")
    if path != "black":
        add Transform("duet/"+path,xysize=(1280,720))
    if line:
        text line align (0.5,0.88) size 36 outlines [(3,"#000",0,0)]
    key "dismiss" action Return(True)
    key "K_TAB" action Return(True)
    if preferences.afm_enable:
        timer 4.0 action Return(True)
