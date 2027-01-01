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
    # STAGING_TABLES
    renpy.music.register_channel("duo_room_detail", mixer="iwt_amb", loop=False)

    def duo_accent(event):
        duo_play_detail({55:143,170:1445,182:1169,312:498}[event])

    def duo_play_detail(event):
        if duo_audio_quiet():
            return
        channel, path = duo_stage_sounds[event]
        if event in ("confirm","back"):
            channel = "duo_ui"
        elif channel == "duo_room_detail" and duo_extra_at(event):
            return  # start_interact owns the loop
        if renpy.loadable(path):
            renpy.music.play(path, channel=channel, loop=False, fadeout=0.05)
        else:
            renpy.log("IWT | missing detail | " + path)

    def duo_shot(event):
        for start, end, kind, path in duo_stage_shots:
            if start <= event <= end and renpy.loadable(path):
                return kind, path
        return None, None

    def duo_face(actor, event):
        for start, end, name, base, patch, rect in duo_stage_faces:
            if actor != name or not start <= event <= end:
                continue
            if not renpy.loadable(base) or (patch and not renpy.loadable(patch)):
                return None
            if not patch:
                return base
            layers = []
            for x,y,w,h in iwt_character_patch_parts(rect):
                layers.extend(((x,y), Transform(base, crop=(x,y,w,h))))
            layers.extend(((rect[0],rect[1]),patch))
            return LiveComposite((1024,1536), *layers)
        return None

    # Keep effects (including isolated drips) out of the continuous sound beds.
    # Exclusive ends are scene cuts or explicitly authored room stops.
    duo_room_windows = ((2,54,"cue2"), (120,126,"cue120"), (129,336,"cue129"),
                        (404,558,"cue404"), (558,720,"cue558"),
                        (2031,2124,"b15_wind"), (2391,2422,"b30_river"),
                        (2869,2897,"b30_river"), (2920,2941,"b30_river"))

    def duo_room_at(event):
        if 55 <= event < 105:
            return "audio/amb/amb_boiler.ogg"
        for start, end, name in duo_room_windows:
            if start <= event < end:
                return "duet/sound/" + name + ".ogg"
        return None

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
        for channel in ("iwt_room", "sound", "iwt_detail", "duo_room_detail", "duo_ui"):
            renpy.music.stop(channel=channel, fadeout=fade)

    def duo_audio_interact():
        if iwt_mode != "part1" or main_menu:
            return
        if renpy.is_skipping():
            duo_audio_stop()
            duo_score_stop()
            return
        if renpy.in_rollback() or iwt_part1_restore_pending:
            for ch in ("sound", "duo_ui", "iwt_detail"):
                renpy.music.stop(channel=ch, fadeout=0.0)
        duo_score_sync(duo_event)
        # cue1125 is a single drip, 897 is a tap. Do not cut their tails.
        if not 1125 <= duo_event < 1135:
            duo_loop_sync("iwt_room", duo_room_at(duo_event),
                          0.36 if 164 <= duo_event < 224 else 0.72)
        if not 897 <= duo_event < 905:
            duo_loop_sync("duo_room_detail", duo_extra_at(duo_event), 0.55)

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
        renpy.music.stop(channel="duo_room_detail", fadeout=0.15)
        renpy.music.stop(channel="iwt_detail", fadeout=0.08)
        store.duo_scape = None
        store.duo_layer = None
        store.duo_tint = None
        # Don't cut the authored dinner bell or other one-shot bridge.
        renpy.music.stop(channel="iwt_room", fadeout=0.0)

    def duo_cue(event, files):
        if event == 1662:
            renpy.music.stop(channel="iwt_detail", fadeout=0.04)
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
                        if channel == "iwt_room" and duo_room_at(event) == p:
                            renpy.music.play(p, channel=channel, loop=True, fadein=0.22, fadeout=0.22, if_changed=True)
                        else:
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
        duo_score_stop()
        duo_audio_stop()
        try:
            if not duo_audio_quiet():
                renpy.movie_cutscene("duet/%d.webm" % ch)
        finally:
            renpy.music.stop(channel="movie",fadeout=0)
            duo_audio_stop()

screen duo_plate(reading_top=457, art_only=False, who=None):
    $ plate = iwt_duo_return_plate(duo_event, duo_visible_scape(duo_event, duo_scape))
    # Restore the room under the actors after the catch CG, including
    # on older saves whose cleared background is already None.
    if plate is None and 177 <= duo_event < 400:
        $ plate = "duet/reference/game/art/stage/bg_old_wing_archive_hall.png"
    $ shot_kind, shot_path = duo_shot(duo_event)
    if shot_kind in ("room", "cg", "prop"):
        $ plate = shot_path
    $ layer = shot_path if shot_kind == "actor" else (None if shot_kind in ("cg", "prop") else duo_layer)
    $ missing_plate = bool(plate and not renpy.loadable(plate))
    $ missing_layer = bool(layer and not renpy.loadable(layer))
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
    if layer and not missing_layer:
        $ foreground_height = 720 if art_only else max(240, reading_top - 64)
        if not art_only and (shot_kind == "actor" or layer.endswith(("/aurelia_attic.webp", "/aurelia_loose.webp", "/vera_short.webp"))):
            $ half_body = Transform(layer, crop=(0,0,1024,815))
            add Transform(half_body, xysize=(570,foreground_height), fit="contain", xalign=0.84, ypos=64)
        else:
            add Transform(layer,xysize=(570,foreground_height),fit="contain",xalign=0.84,ypos=(0 if art_only else 64))
    if shot_kind in (None, "room"):
        use iwt_duo_cast(reading_top, art_only, who)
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
    $ named_speaker = bool(who) and who not in ("系統", "旁白", "鏡頭")
    $ portrait = iwt_part1_portrait(who) if named_speaker and not terminal and not geometry and iwt_part1_view != "無旁白鏡頭" else None
    $ top, reading_size, reading_width, body_height, overflowing = iwt_part1_layout(what, big, bool(portrait))
    $ panel_height = 710 - top
    $ reading_left = 174 if portrait else 64
    # Keep the camera locked when a long line expands the dialogue box.
    use duo_plate(446, hide_panel, who)
    $ mode, strength = duo_stage_fx(duo_event, duo_visible_scape(duo_event, duo_scape))
    if mode != "off" and not duo_shot(duo_event)[0] and not hide_panel and not renpy.is_skipping():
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
            background Solid(iwt_dos_panel_colour())
            pos (32,top)
            xysize (1216,panel_height)
            padding (0,0)
            margin (0,0)
            fixed:
                add Solid(ink) id "duo_dos_frame" pos (0,0) xysize (1216,1)
                for x,y,w,h in ((0,panel_height-1,1216,1),(0,0,1,panel_height),(1215,0,1,panel_height)):
                    add Solid(ink) pos (x,y) xysize (w,h)
                add Solid(inner) id "duo_dos_inner_frame" pos (4,4) xysize (1208,1)
                for x,y,w,h in ((4,panel_height-5,1208,1),(4,4,1,panel_height-8),(1211,4,1,panel_height-8)):
                    add Solid(inner) pos (x,y) xysize (w,h)
                add Solid(inner) pos (16,644-top) xysize (1184,1)
                if named_speaker:
                    frame:
                        id "duo_dos_nameplate"
                        pos (34,10)
                        background Solid(ink if tinted else "#DBE2E6")
                        padding (10,1)
                        text who id "who" font lamp_font size 22 color "#000000" substitute False
                $ reverse_badge = duo_reverse_badge(duo_event)
                $ body_y = 46 if named_speaker or overflowing or reverse_badge else 22
                if reverse_badge:
                    add Transform(IwtPart1ReverseBadge(reverse_badge[0],reverse_badge[1]),xysize=(72,34),fit="contain") id "duo_reverse_badge" pos (475,8)
                if portrait:
                    add Solid("#76828A") pos (24,45) xysize (112,112)
                    add Transform(portrait,fit="contain",xysize=(110,110),matrixcolor=SaturationMatrix(0.0)) id "duo_dos_portrait" pos (25,46)
                text ">" id "duo_dos_prompt" pos (reading_left-29,body_y) font lamp_font size reading_size color (ink if tinted else "#ADB7BC")
                if overflowing and not hide_panel:
                    text "長文｜滾輪或 ↑ ↓ 捲動" xanchor 1.0 pos (1180,13) size 17 color "#C6CFD5"
                    $ scroll_id = "duo_text_scroll_%d_%d" % (duo_event, reading_size)
                    viewport:
                        id scroll_id
                        pos (reading_left,body_y)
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
                            line_spacing 3
                            slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                            language "unicode"
                            outlines []
                    vbar:
                        pos (1188,body_y)
                        xysize (12,body_height)
                        value YScrollValue(scroll_id)
                        top_bar Solid("#343A3E")
                        bottom_bar Solid("#343A3E")
                        thumb Solid("#C6CFD5")
                else:
                    text what:
                        id "what"
                        pos (reading_left,body_y)
                        font lamp_font
                        size reading_size
                        color line_ink
                        xmaximum reading_width
                        line_spacing 3
                        slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                        language "unicode"
                        outlines []
        if not hide_panel:
            use iwt_part1_stain_edges(top,panel_height,32,1216)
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
    window:
        id "window"
        background None
        at Transform(alpha=(1.0 if poem_text else 0.0))
        align (0.5,0.47)
        text what id "what" font lamp_font size (38 if persistent.iwt_part1_large else 30) color "#EDF1F3" xmaximum 850 text_align 0.5 slow_cps 0
    use iwt_part1_storage_keys
    key "game_menu" action ShowMenu("iwt_pause")
    key "K_TAB" action Skip()
    key "K_m" action Preference("all mute", "toggle")
    key "K_t" action ToggleScreenVariable("text_only")
    vbox:
        pos (1070,448)
        spacing 6
        textbutton "原文 / T" style "iwt_p1_tool" action ToggleScreenVariable("text_only")
        textbutton "回退" style "iwt_p1_tool" action Rollback()
        textbutton "已讀快轉" style "iwt_p1_tool" action Skip()
        textbutton "跳段" id "p1_skip" style "iwt_p1_tool" action Confirm("跳到下一個選項或互動？途中未讀的內容也會略過。", Function(iwt_part1_start_fast_skip))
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


# DUO30 blocking. This is a pure view over the current authored event.
# Never advance a cast cursor: loading, rollback, alternate branches and
# skipping therefore reconstruct the same shot without new save variables.
init python:
    # Inclusive intervals, bounded by cuts and entrances. Only return from
    # the specific insert listed here, not from unrelated replacement art.
    iwt_duo_cutbacks = (
        (569, 736, "capsule.webp", "reference/game/art/stage/bg_old_attic_night_lamp.png"),
        (825, 862, "vera.webp", "reference/game/art/backdrops/lecture.png"),
        (947, 956, "goose.webp", "images/library.webp"),
        (967, 986, "handler.png", "images/library.webp"),
        (1127, 1159, "w17_section.png", "images/attic.webp"),
        (1199, 1252, "lens.webp", "images/attic.webp"),
        (1374, 1421, "oil.webp", "reference/art/a11/game/art/backgrounds/bg_basement_zone_c_dim.png"),
        (1510, 1541, "pencil.webp", "reference/art/a11/game/art/backgrounds/bg_old_wing_corridor_dusk.png"),
        (2092, 2113, "cuff.webp", "reference/game/art/stage/bg_old_attic_night_lamp.png"),
        (2556, 2580, "letter.webp", "images/library.webp"),
        (3020, 3045, "tank.webp", "images/cottage.webp"),
        (3146, 3160, "letter.webp", "reference/game/art/stage/bg_old_attic_night_lamp.png"),
        (3317, 3328, "phone.webp", "images/optics.webp"),
    )

    def iwt_duo_return_plate(event, scape):
        if scape:
            for first, last, insert, room in iwt_duo_cutbacks:
                if first <= event <= last and scape.endswith("/" + insert):
                    path = "duet/" + room
                    if renpy.loadable(path):
                        return path
        return scape

    # Entry order is left to right. Omitted spans are deliberately empty:
    # e.g. anonymous speakers, room inserts, mirror, terminal, letters, CGs,
    # W-17, verses and the three endings. Existing duo_layer takes priority.
    iwt_duo_blocking = (
        (194, 219, "aurelia"),
        (409, 428, "aurelia"),
        (569, 731, "aurelia"),
        (740, 752, "aurelia"),
        (806, 819, "vera"),
        (825, 862, "vera"),
        (878, 882, "vera"),
        (917, 936, "laurent"),
        (947, 956, "laurent"),
        (967, 979, "laurent"),
        (993, 1013, "vera"),
        (1014, 1026, "vera mila"),
        (1027, 1040, "vera"),
        (1064, 1094, "aurelia"),
        (1127, 1155, "aurelia"),
        (1167, 1187, "aurelia"),
        (1199, 1249, "aurelia"),
        (1262, 1324, "vera"),
        (1338, 1352, "aurelia"),
        (1353, 1368, "aurelia gideon"),
        (1374, 1414, "aurelia gideon"),
        (1415, 1420, "aurelia"),
        (1453, 1494, "aurelia"),
        (1510, 1528, "vera mila aurelia"),
        (1529, 1536, "aurelia"),
        (1547, 1567, "vera"),
        (1595, 1627, "laurent"),
        (1631, 1638, "laurent"),
        (1640, 1647, "laurent"),
        (1709, 1726, "vera"),
        (1727, 1764, "vera gideon"),
        (1765, 1791, "vera"),
        (1810, 1811, "aurelia"),
        (1812, 1823, "mila aurelia"),
        (1830, 1831, "mila"),
        (1838, 1845, "aurelia"),
        (1868, 1908, "laurent"),
        (1911, 1928, "vera"),
        (1939, 1940, "vera"),
        (1943, 1953, "vera mila"),
        (1954, 1969, "mila"),
        (1977, 1985, "aurelia"),
        (2034, 2067, "aurelia"),
        (2092, 2113, "aurelia"),
        (2145, 2190, "vera"),
        (2278, 2316, "aurelia"),
        (2348, 2367, "gideon"),
        (2394, 2414, "gideon"),
        (2495, 2523, "aurelia"),
        (2542, 2550, "vera"),
        (2556, 2579, "vera"),
        (2583, 2585, "vera mila"),
        (2586, 2610, "mila"),
        (2612, 2619, "vera"),
        (2637, 2686, "laurent"),
        (2693, 2712, "laurent"),
        (2739, 2745, "vera"),
        (2751, 2783, "vera mila"),
        (2789, 2792, "vera"),
        (2814, 2846, "gideon"),
        (2872, 2892, "gideon"),
        (2986, 2995, "laurent"),
        (3020, 3043, "laurent"),
        (3062, 3075, "aurelia"),
        (3084, 3107, "aurelia"),
        (3125, 3143, "aurelia"),
        (3146, 3157, "aurelia"),
        (3231, 3240, "vera"),
        (3317, 3328, "aurelia"),
        (3345, 3401, "aurelia"),
        (3406, 3407, "aurelia"),
        (3409, 3429, "aurelia"),
        (3472, 3473, "mila"),
        (3486, 3495, "mila"),
        (3500, 3513, "gideon"),
    )

    def iwt_duo_pose(actor, event, tags):
        # No replacement heads on B03 costume art. Expressions only swap
        # registered A04 patches onto their own A03 parent.
        if actor == "vera" and event >= 1939:
            return "vera_short"
        if actor == "aurelia":
            if 409 <= event <= 428 or 740 <= event <= 752 or 2495 <= event <= 2523 or 3409 <= event <= 3429 and "B28" in tags:
                return "aurelia_loose"
            if 569 <= event <= 731 or 2034 <= event <= 2113 or 3345 <= event <= 3401:
                return "aurelia_attic"
            if 201 <= event <= 205 or 1146 <= event <= 1148 and "A5" in tags or 3151 <= event <= 3157:
                return "soft"
            if 1817 <= event <= 1818:
                return "pause"
            if 1819 <= event <= 1823 or 3318 <= event <= 3325:
                return "answer"
            if 1810 <= event <= 1816 or 1838 <= event <= 1845:
                return "write"
        elif actor == "vera":
            if 851 <= event <= 862 and "B3" in tags or 1510 <= event <= 1528:
                return "scarf"
            if 1278 <= event <= 1285 or 1559 <= event <= 1564:
                return "resolve"
            if 1788 <= event <= 1791:
                return "relief"
        elif actor == "mila":
            if 1510 <= event <= 1517:
                return "book"
            if 1518 <= event <= 1528 or 2596 <= event <= 2600 and "A19" in tags:
                return "edge"
            if 1812 <= event <= 1818 or 2586 <= event <= 2589 and "B7" in tags:
                return "courtesy"
        elif actor == "gideon":
            if 1353 <= event <= 1354:
                return "probe"
            if 1359 <= event <= 1368:
                return "alert"
            if 1380 <= event <= 1389 or 1406 <= event <= 1408 and "A6" in tags or 3508 <= event <= 3513 and "B22" in tags:
                return "grin"
        elif actor == "laurent":
            if event == 975:
                return "glance"
            if 976 <= event <= 977:
                return "close"
            if 1631 <= event <= 1647 or 1885 <= event <= 1893:
                return "memory"
        return "base"

    def iwt_duo_staging(event, tags, view, who, layer):
        if layer or view == "無旁白鏡頭" or who in ("系統", "？？？"):
            return ()
        names = next((actors for first, last, actors in iwt_duo_blocking if first <= event <= last), "")
        if not names:
            return ()
        actors = [a for a in names.split() if iwt_character_registry[a]["name"] not in view]
        if not actors:
            return ()
        positions = {1: (640,), 2: (364, 916), 3: (238, 640, 1042)}
        speaking = next((a for a in actors if iwt_character_registry[a]["name"] == who), None)
        result = []
        for actor, center in zip(actors, positions[len(actors)]):
            pose = iwt_duo_pose(actor, event, tags)
            if pose in ("vera_short", "aurelia_loose", "aurelia_attic"):
                body = "duet/images/" + pose + ".webp"
                if not renpy.loadable(body):
                    continue
            else:
                frame = iwt_character_resolve(actor, pose)
                if frame is None or iwt_character_frames(actor)[frame]["only_head"]:
                    continue
                body = duo_face(actor, event) if pose == "base" else None
                if body is None:
                    body = iwt_character_raw(actor, frame)
            result.append((body, center, speaking is not None and actor != speaking))
        return tuple(result)

screen iwt_duo_cast(reading_top, art_only, who=None):
    $ blocking = iwt_duo_staging(duo_event, duo_tags, iwt_part1_view, who, duo_layer)
    $ cast_height = 720 if art_only else max(120, reading_top - 64)
    $ cast_crop = 1536 if art_only else 815
    for body, cast_center, listening in blocking:
        $ cast_image = Transform(body, crop=(0, 0, 1024, cast_crop))
        $ cast_light = BrightnessMatrix(-0.10) * SaturationMatrix(0.85) if listening and not art_only else None
        add Transform(cast_image, zoom=float(cast_height)/cast_crop, matrixcolor=cast_light) xcenter cast_center ypos (0 if art_only else 64)
