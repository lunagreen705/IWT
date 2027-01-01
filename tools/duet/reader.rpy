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
    # B03 sound sources are reviewed by event and file; all existing clips are
    # one-shots, not a new loop or a score. Door+pump pre-mix stays on SFX.
    duo_room_cues = frozenset((
        (2, "sound/cue2.ogg"), (120, "sound/cue120.ogg"),
        (129, "sound/cue129.ogg"), (404, "sound/cue404.ogg"),
        (558, "sound/cue558.ogg"), (1125, "sound/cue1125.ogg"),
        (2031, "sound/b15_wind.ogg"), (2391, "sound/b30_river.ogg"),
        (2869, "sound/b30_river.ogg"), (2920, "sound/b30_river.ogg"),
    ))
    # These three audible movies have premixed effects, not a music score.
    renpy.music.set_mixer("movie", "sfx")

    def duo_audio_quiet():
        return bool(renpy.is_skipping() or renpy.in_rollback() or iwt_part1_restore_pending)

    def duo_audio_stop(fade=0.0):
        for channel in ("iwt_room", "sound", "iwt_detail"):
            renpy.music.stop(channel=channel, fadeout=fade)

    def duo_audio_interact():
        if iwt_mode == "part1" and duo_audio_quiet():
            duo_audio_stop()

    config.start_interact_callbacks.append(duo_audio_interact)

    def duo_visible_scape(event, scape):
        # Technical continuity fixes: the authored action ends, not a new
        # scene or candidate adoption. Also correct existing saves on load.
        if 177 <= event < 400 and scape == "duet/reference/art/a11/game/art/cg/cg_ch01_aurelia_catch.png":
            return None
        if 1662 <= event < 1680 and scape == "duet/reference/art/a11/game/art/cg/cg_ch11_laurent_hat_brim.png":
            return "duet/images/greenhouse.webp"
        if 1936 <= event < 1941 and scape == "duet/images/nape.webp":
            return "duet/images/barber.webp"
        if event == 1941 and scape in ("duet/images/nape.webp", "duet/images/barber.webp"):
            return None
        return scape

    def duo_stage_fx(event, scape):
        # The exact approved image blobs also exist in the DUO30 media.
        if 106 <= event <= 118 and scape == "duet/reference/game/art/stage/bg_gothic_clear_window.webp":
            return ("window_light", 0.22)
        if 405 <= event < 732 and scape == "duet/reference/game/art/stage/bg_old_attic_night_lamp.png":
            return ("rain", 0.22)
        return ("off", 0.0)

    def duo_memory_fx(event, skipping=False, hidden=False):
        # 1628 is a non-interactive stage direction; 1629 is its first
        # visible diagnostic. The next ordinary beat clears the effect.
        # 1639 is separate. Neither belongs to the later watch insert.
        if skipping or hidden:
            return None
        return {1629: "clock_shift", 1639: "anomaly"}.get(event)

    def duo_clear():
        store.duo_scape = None
        store.duo_layer = None
        store.duo_tint = None
        # Don't cut the authored dinner bell or other one-shot bridge.
        renpy.music.stop(channel="iwt_room", fadeout=0.0)

    def duo_cue(event, files):
        if event in (220, 1662, 1941):
            store.duo_scape = duo_visible_scape(event, store.duo_scape)
        if event in (54, 105):
            duo_audio_stop()
        elif event in (336, 720, 1135, 1818):
            renpy.music.stop(channel="iwt_room", fadeout=0.3)
        quiet = duo_audio_quiet()
        if quiet:
            duo_audio_stop()
        shots = 0
        for f in files:
            p = "duet/" + f
            if f.endswith(".ogg"):
                if not quiet:
                    if (event, f) in duo_room_cues:
                        channel = "iwt_room"
                    else:
                        # Two effects in a single reviewed cue must not replace
                        # each other (2128 and 3446).
                        channel = "sound" if shots == 0 else "iwt_detail"
                        shots += 1
                    if renpy.loadable(p):
                        renpy.music.play(p, channel=channel, loop=False, fadeout=0.0)
                    else:
                        renpy.log("IWT | missing B03 cue | " + p)
            elif f in ("images/aurelia_attic.webp","images/aurelia_loose.webp","images/vera_short.webp") or "silver_watch_" in f:
                store.duo_layer = p
            else:
                store.duo_layer = None
                store.duo_scape = p
        if event in (336,1135,1818):
            store.duo_tint = "#a175cf" if event==1818 else "#ff943e"

    def duo_cut(ch):
        duo_audio_stop()
        try:
            if not duo_audio_quiet():
                renpy.movie_cutscene("duet/%d.webm" % ch)
        finally:
            renpy.music.stop(channel="movie",fadeout=0)
            duo_audio_stop()

screen duo_plate(reading_top=457, art_only=False):
    $ plate = duo_visible_scape(duo_event, duo_scape)
    $ missing_plate = bool(plate and not renpy.loadable(plate))
    $ missing_layer = bool(duo_layer and not renpy.loadable(duo_layer))
    add Solid("#0a0e13")
    if plate and not missing_plate and "/plans/" in plate:
        add Solid("#eae4d6")
        if "w17_now" in plate and renpy.loadable("duet/plans/w17_old.png"):
            add Transform("duet/plans/w17_old.png",xysize=(828,466),fit="contain",xalign=0.5)
        add Transform(plate,xysize=(828,466),fit="contain",xalign=0.5,alpha=0.83)
    elif plate and not missing_plate:
        add Transform(plate,xysize=(1280,720),fit="contain",align=(0.5,0.5))
    else:
        add Solid("#111a20") pos (80,91) xysize (1120,1)
        add Solid("#111a20") pos (80,101) xysize (1,295)
    if duo_layer and not missing_layer:
        $ foreground_height = 720 if art_only else max(240, reading_top - 64)
        add Transform(duo_layer,xysize=(570,foreground_height),fit="contain",xalign=0.84,ypos=(0 if art_only else 64))
    if missing_plate or missing_layer:
        text "媒體缺失｜請完整解壓遊戲包" pos (80,104) size 18 color "#B5C1C8"

screen duo_say(who, what):
    default hide_panel = False
    $ terminal = duo_ch == 0 and duo_event < 54
    $ big = persistent.iwt_part1_large
    $ kind = duo_dos_text_kind()
    $ geometry = duo_dos_geometry_enabled() and not terminal
    $ ink = {"amber": "#F1AC67", "violet": "#A175CF"}.get(kind, duo_tint or "#B5C1C8")
    $ inner = {"amber": "#976239", "violet": "#6B4E8D"}.get(kind, "#515B62")
    $ line_ink = duo_dos_line_color()
    $ tinted = kind in ("amber", "violet") or duo_tint is not None
    $ portrait = iwt_part1_portrait(who or ("埃斯特" if iwt_part1_view.startswith("01") else "")) if not terminal and not geometry and iwt_part1_view != "無旁白鏡頭" else None
    $ top, reading_size, reading_width, body_height, overflowing = iwt_part1_layout(what, big, bool(portrait))
    $ panel_height = 636 - top
    $ reading_left = 208 if portrait else 64
    use duo_plate(top, hide_panel)
    $ mode, strength = duo_stage_fx(duo_event, duo_visible_scape(duo_event, duo_scape))
    if mode != "off" and not hide_panel and not renpy.is_skipping():
        add Transform(IwtPart1StageFx(mode, strength, top, phase=renpy.get_game_runtime()), alpha=iwt_part1_stage_fx_alpha(mode,strength)) id "duo_stage_fx" pos (0,101)
    $ memory_fx = duo_memory_fx(duo_event, renpy.is_skipping(), hide_panel)
    if memory_fx == "clock_shift":
        # The approved original static blue offset geometry, not a timer
        # or new clock image; reduced motion keeps the same static marks.
        fixed:
            id "duo_clock_shift"
            for x,y,w,h in ((24,108,70,2),(30,113,70,2),(1180,108,70,2),(1174,113,70,2),
                           (24,647,70,2),(30,642,70,2),(1180,647,70,2),(1174,642,70,2)):
                add Solid("#80bbff99") pos (x,y) xysize (w,h)
    elif memory_fx == "anomaly":
        # Keep the new B03 plate; only dim its upper DOS strip. The old
        # anomaly renderer clips its cold marks to y104..127.
        add Solid("#0a0e13B0") pos (24,101) xysize (1232,28)
        add Transform(IwtPart1StageFx("anomaly",0.15,top,phase=0.0), alpha=iwt_part1_stage_fx_alpha("anomaly",0.15)) id "duo_memory_anomaly" pos (0,101)
    if duo_event == 1502 and not persistent.iwt_reduced:
        default first = True
        if first:
            add Transform("duet/images/align.webp", xysize=(1280,720),fit="contain")
            timer 1.0 action SetScreenVariable("first",False)
    if terminal:
        add Solid("#000000")
    if geometry and not hide_panel:
        add Solid("#000000AE")
    if not terminal and not hide_panel:
        use iwt_part1_header
        text duo_scene pos (1208,56) xanchor 1.0 size 18 font lamp_font color "#A9B2B9" xmaximum 668
    if terminal or geometry:
        $ left, text_top = (84,65) if terminal else (132,375) if kind == "rise" else (137,274)
        if geometry and not hide_panel:
            add DynamicDisplayable(duo_dos_geometry_frame, kind) id ("p1_fx_" + kind) pos (iwt_sheets[kind][1],iwt_sheets[kind][2])
            text ">" id "duo_dos_prompt" font lamp_font size 30 color "#ADB7BC" pos (82,text_top+22)
        window:
            id "window"
            background None
            padding (0,0)
            margin (0,0)
            pos (left,text_top)
            xysize (1092 if terminal else 1040, 470 if terminal else 632-text_top)
            at Transform(alpha=(0.0 if hide_panel else 1.0))
            text what:
                id "what"
                font lamp_font
                color line_ink
                size (54 if geometry and kind == "rise" else 38 if terminal and big else 32)
                xmaximum (1092 if terminal else 1030)
                line_spacing (7 if terminal else 0)
                outlines []
                language "unicode"
                slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
    else:
        window:
            id "window"
            at Transform(alpha=(0.0 if hide_panel else 1.0))
            background Solid("#020304")
            pos (72,top)
            xysize (1136,panel_height)
            padding (0,0)
            margin (0,0)
            fixed:
                add Solid(ink) id "duo_dos_frame" pos (0,0) xysize (1136,1)
                for x,y,w,h in ((0,panel_height-1,1136,1),(0,0,1,panel_height),(1135,0,1,panel_height)):
                    add Solid(ink) pos (x,y) xysize (w,h)
                add Solid(inner) id "duo_dos_inner_frame" pos (4,4) xysize (1128,1)
                for x,y,w,h in ((4,panel_height-5,1128,1),(4,4,1,panel_height-8),(1131,4,1,panel_height-8)):
                    add Solid(inner) pos (x,y) xysize (w,h)
                frame:
                    id "duo_dos_nameplate"
                    pos (34,13)
                    background Solid(ink if tinted else "#DBE2E6")
                    padding (10,2)
                    if who:
                        text who id "who" font lamp_font size 24 color "#000000" substitute False
                    else:
                        text ("鏡頭" if iwt_part1_view == "無旁白鏡頭" else "旁白") font lamp_font size 24 color "#000000"
                $ speaker_code = iwt_part1_speaker_code(who or ("埃斯特" if iwt_part1_view.startswith("01") else ""))
                if speaker_code:
                    text speaker_code pos (270,16) font lamp_font size 18 color "#C6CFD5"
                $ reverse_badge = duo_reverse_badge(duo_event)
                if reverse_badge:
                    add Transform(IwtPart1ReverseBadge(reverse_badge[0],reverse_badge[1]),xysize=(72,34),fit="contain") id "duo_reverse_badge" pos (475,10)
                if portrait:
                    add Solid("#76828A") pos (35,72) xysize (143,143)
                    add Transform(portrait,fit="contain",xysize=(139,139),matrixcolor=SaturationMatrix(0.0)) id "duo_dos_portrait" pos (37,74)
                text ">" id "duo_dos_prompt" pos (reading_left-(24 if portrait else 35),59) font lamp_font size 25 color (ink if tinted else "#ADB7BC")
                if overflowing:
                    text "長文｜滾輪或 ↑ ↓ 捲動" xanchor 1.0 pos (1100,17) size 17 color "#C6CFD5"
                    $ scroll_id = "duo_text_scroll_" + str(hash(str(what)))
                    viewport:
                        id scroll_id
                        pos (reading_left,59)
                        xysize (reading_width,body_height)
                        mousewheel True
                        draggable True
                        arrowkeys True
                        text what:
                            id "what"
                            font lamp_font
                            size reading_size
                            color line_ink
                            xmaximum reading_width
                            line_spacing 5
                            slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                            language "unicode"
                            outlines []
                    vbar:
                        pos (1100,59)
                        xysize (8,body_height)
                        value YScrollValue(scroll_id)
                        top_bar Solid("#343A3E")
                        bottom_bar Solid("#343A3E")
                        thumb Solid("#C6CFD5")
                else:
                    text what:
                        id "what"
                        pos (reading_left,59)
                        font lamp_font
                        size reading_size
                        color line_ink
                        xmaximum reading_width
                        line_spacing 5
                        slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                        language "unicode"
                        outlines []
        if not hide_panel:
            use iwt_part1_stain_edges(top,panel_height)
    if not terminal:
        key "K_h" action [Preference("auto-forward","disable"), ToggleScreenVariable("hide_panel")]
    if not hide_panel:
        use iwt_part1_controls
        if not terminal:
            textbutton "隱藏 / H" pos (276,650) style "iwt_p1_tool" action [Preference("auto-forward","disable"), SetScreenVariable("hide_panel",True)]
    else:
        key "K_m" action Preference("all mute","toggle")
        key "dismiss" action SetScreenVariable("hide_panel",False)
        key "game_menu" action SetScreenVariable("hide_panel",False)
        textbutton "返回文字 / H" id "duo_art_return" style "iwt_option" xsize 230 pos (977,650) action SetScreenVariable("hide_panel",False)

screen duo_verse(who, what):
    $ n = duo_verse_id
    default still = False
    default text_only = False
    $ poem_text = text_only or persistent.iwt_part1_large
    add Solid("#080a0f")
    $ base = "duet/verse/%d" % n
    if not poem_text and renpy.loadable(base+".png"):
        add (base+".png") xalign 0.5
        if not (still or persistent.iwt_reduced or renpy.is_skipping() or renpy.in_rollback()) and renpy.loadable(base+".webm"):
            add Movie(play=base+".webm", loop=False, image=base+".png", size=(720,720)) xalign 0.5
            timer 8.8 action SetScreenVariable("still",True)
    else:
        $ poem_text = True
    text iwt_part1_title pos (42,34) size 20 color "#c4cacf" xmaximum 220
    window:
        id "window"
        background None
        at Transform(alpha=(1.0 if poem_text else 0.0))
        align (0.5,0.47)
        text what id "what" font lamp_font size (38 if persistent.iwt_part1_large else 30) color "#EDF1F3" xmaximum 850 text_align 0.5 slow_cps 0
    use iwt_part1_storage_keys
    key "game_menu" action ShowMenu("iwt_pause")
    key "K_TAB" action Function(iwt_part1_start_fast_skip)
    key "K_m" action Preference("all mute", "toggle")
    key "K_t" action ToggleScreenVariable("text_only")
    vbox:
        pos (1070,534)
        spacing 6
        textbutton "原文 / T" style "iwt_p1_tool" action ToggleScreenVariable("text_only")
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
