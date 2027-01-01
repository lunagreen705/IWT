# First Part rehearsal: independent from prototype save/trace progression.
default iwt_part1_ambient = None
default iwt_part1_restore_pending = False
default persistent.iwt_part1_large = False
default iwt_duo_auto_chapter = 0
default iwt_duo_auto_choice = 0
init python:
    def iwt_part1_audio(kind, asset, fade):
        # Only approved catalog assets are looked up at runtime, not user paths.
        channel = {"ambient": "iwt_room", "sound": "sound"}[kind]
        path = iwt_media(asset) if asset else None
        if kind == "ambient":
            store.iwt_part1_ambient = asset if path else None
        if path and kind == "ambient":
            renpy.music.play(path, channel=channel, loop=True, fadein=fade, if_changed=True)
        elif path and not renpy.is_skipping() and not renpy.in_rollback():
            renpy.music.play(path, channel=channel, loop=False, fadein=fade)
        elif kind == "ambient":
            renpy.music.stop(channel=channel)
    
    def iwt_part1_audio_stop(kind, fade):
        if kind == "ambient":
            store.iwt_part1_ambient = None
        renpy.music.stop(channel={"ambient": "iwt_room", "sound": "sound"}[kind], fadeout=fade)

    def iwt_part1_resume_audio():
        # Start after the loaded say/choice interaction is restored. One-shot
        # sound effects are not played again on load.
        if iwt_mode == "part1" and iwt_part1_restore_pending:
            if store.iwt_part1_motion == "push":
                store.iwt_part1_motion = "pushed"
            store.iwt_part1_fx_settled = True
            store.iwt_part1_stage_fx_restored = True
            store.iwt_part1_restore_pending = False
            renpy.music.stop(channel="sound")
            renpy.music.stop(channel="iwt_detail")
            iwt_part1_audio("ambient", iwt_part1_ambient, 0.0)

    config.start_interact_callbacks.append(iwt_part1_resume_audio)

    def iwt_part1_stop_fast_skip():
        # Session-only previous preferences survive rollback/main-menu reset;
        # do not leave prototype or future reading in an unread-skip mode.
        previous = renpy.session.pop("iwt_part1_fast_skip_previous", None)
        if previous is not None:
            preferences.skip_unseen, preferences.skip_after_choices = previous
            config.skipping = None

    def iwt_part1_start_fast_skip():
        if iwt_mode != "part1" or main_menu:
            return
        if "iwt_part1_fast_skip_previous" in renpy.session:
            iwt_part1_stop_fast_skip()
            renpy.restart_interaction()
            return
        renpy.session["iwt_part1_fast_skip_previous"] = (preferences.skip_unseen, preferences.skip_after_choices)
        preferences.afm_enable = False
        # Ren'Py's native Skip action also checks seen-current for fast=True,
        # so enable unseen only for this explicit trip to the next choice.
        preferences.skip_unseen = True
        preferences.skip_after_choices = False
        action = Skip(fast=True, confirm=False)
        if action.get_sensitive():
            action()
        else:
            iwt_part1_stop_fast_skip()

    def iwt_part1_fast_skip_interact():
        if "iwt_part1_fast_skip_previous" in renpy.session and (main_menu or iwt_mode != "part1" or not renpy.is_skipping()):
            iwt_part1_stop_fast_skip()

    config.start_interact_callbacks.append(iwt_part1_fast_skip_interact)

    def iwt_part1_slot(kind, number=1):
        limits = {"manual": 60, "quick": 6, "chapter": 30, "choice": 22}
        if 1 <= number <= limits.get(kind, 0):
            suffix = "%s-%d" % (kind, number)
        else:
            raise ValueError("Invalid Part 1 file slot")
        # Raw native slot names keep prototype 1-N and quick-N/auto-N intact.
        return "iwt-part1-" + iwt_part1_save_revision + "-" + suffix

    def iwt_part1_compatible(info):
        return bool(info and info.get("iwt_part1_format") == 1
                    and info.get("iwt_part1_revision") == iwt_part1_save_revision)

    def iwt_part1_loadable(slot):
        return FileLoadable(slot, slot=True) and iwt_part1_compatible(FileJson(slot, slot=True))

    def iwt_part1_writeable(slot):
        # Never overwrite a different save identity, even if it is renamed to
        # resemble one of the current slots.
        info = FileJson(slot, slot=True)
        return (not info and not FileLoadable(slot, slot=True)) or iwt_part1_compatible(info)

    def iwt_duo_save_time(slot):
        return (FileJson(slot, slot=True) or {}).get("_ctime") or renpy.slot_mtime(slot) or 0

    def iwt_duo_latest(kind=None):
        # Only consider active DUO slots. Ignore renamed / invalid revisions.
        if kind == "quick":
            slots = [iwt_part1_slot("quick", n) for n in range(1, 7)]
        else:
            prefix = "iwt-part1-" + iwt_part1_save_revision + "-"
            slots = [s for s in renpy.list_slots() if s.startswith(prefix)
                     and s[len(prefix):].split("-", 1)[0] in ("manual", "quick", "chapter", "choice")]
        return next((s for s in sorted(slots, key=iwt_duo_save_time, reverse=True)
                     if iwt_part1_loadable(s)), None)

    def iwt_duo_quick_save():
        # Resolve only on key-down, not on every redraw or during prediction.
        if iwt_mode != "part1" or main_menu:
            return
        slots = [iwt_part1_slot("quick", n) for n in range(1, 7)]
        writable = [s for s in slots if iwt_part1_writeable(s)]
        if not writable:
            renpy.notify("快速槽無法寫入，原有存檔已保留。")
            return
        slot = min(writable, key=iwt_duo_save_time)
        renpy.run(FileSave(slot, slot=True, confirm=False, action=Notify("已快速存檔")))

    def iwt_duo_quick_load():
        slot = iwt_duo_latest("quick")
        if slot:
            renpy.run(FileLoad(slot, slot=True))
        else:
            renpy.notify("目前沒有可讀取的快速存檔。")

    def iwt_part1_quicksave_action():
        return Function(iwt_duo_quick_save)

    def iwt_part1_quickload_action():
        return Function(iwt_duo_quick_load)

    def iwt_duo_checkpoint(kind, number):
        # Keep automatic snapshots entirely outside the prototype auto-N queue.
        if main_menu or iwt_mode != "part1" or renpy.is_skipping() or renpy.in_rollback() or not config.save:
            return
        if kind == "chapter":
            if number != duo_ch or iwt_duo_auto_chapter == number:
                return
            store.iwt_duo_auto_chapter = number
        else:
            if number != len(duo_tags) + 1 or iwt_duo_auto_choice == number:
                return
            store.iwt_duo_auto_choice = number
        slot = iwt_part1_slot(kind, number)
        if not iwt_part1_writeable(slot):
            renpy.notify("自動存檔位置不相容，已保留原檔。")
            return
        try:
            renpy.take_screenshot()
            renpy.save(slot, extra_info=save_name)
        except Exception as exc:
            renpy.log("IWT | checkpoint | " + str(exc))
            renpy.notify("自動存檔失敗，請手動儲存。")

    def iwt_duo_choice_context():
        # Keep a nearby spoken line when the intervening beat is a pause.
        recent = _history_list[-6:]
        if not recent:
            return ""
        entry = next((row for row in reversed(recent) if row.who), recent[-1])
        line = renpy.filter_text_tags(entry.what, allow=[]).replace("\n", " ")
        label = ((entry.who + "　") if entry.who else "") + line
        return label if len(label) <= 46 else label[:45] + "…"

    def iwt_part1_place(stage, actor, position):
        return tuple((a, p) for a, p in stage if a != actor and p != position) + ((actor, position),)

    def iwt_part1_hide(stage, actor):
        return tuple((a, p) for a, p in stage if a != actor)

    def iwt_part1_portrait(who):
        # Existing engine-approved A04 portraits only. Never identify the unknown speaker.
        if who is None and iwt_part1_view.startswith("01"):
            who = "埃斯特"
        elif who is None and iwt_part1_reverse_ui_visible():
            who = iwt_part1_fx_actor_codes[iwt_part1_reverse_target][0]
        key = {"埃斯特": "nora", "維拉": "vera", "米拉": "mila",
               "洛朗": "laurent", "基甸": "gideon", "奧蕾莉亞": "aurelia"}.get(who)
        return iwt_media("a05_engine_a04_portraits_" + key + "_base") if key else None

# Readability policy for current CJK prose and future revised long paragraphs.
# Conservative full-width estimate: a longer paragraph scrolls instead of being
# clipped, even if the actual font could fit more characters on one line.
init python:
    def iwt_part1_layout(what, large=False, portrait=False):
        size, top = (31,458) if large else (26,494)
        width = 944 if portrait else 1036
        plain = renpy.filter_text_tags(str(what), allow=[])
        chars = max(1, width // size - 2)
        rows = sum(max(1,(len(row)+chars-1)//chars) for row in plain.split("\n"))
        # Expand by lines before resorting to scrolling. Leave room for faces.
        step = (size*3+1)//2 + 3
        top = max(340, min(top,580-rows*step))
        height = 580-top
        return top, size, width, height, rows*step > height

    def iwt_legacy_layout(what, large=False, portrait=False):
        size = 33 if large else 27
        top = 304 if large else 356
        width = 892 if portrait else 1036
        body_height = 560 - top
        capacity = max(1, width // size - 2)
        plain = renpy.filter_text_tags(str(what), allow=[])
        lines = sum(max(1, (len(row) + capacity - 1) // capacity) for row in plain.split("\n"))
        overflow = lines * (size + 8) > body_height
        return top, size, width, body_height, overflow

    def iwt_part1_speaker_code(who):
        return {"埃斯特": "01 / E.WEISS", "維拉": "02 / V.STEIN",
                "米拉": "03 / M.STEIN", "洛朗": "04 / T.LAURENT",
                "基甸": "05 / G.VOSS", "奧蕾莉亞": "06 / A.WEBER"}.get(who, "")

    def iwt_part1_visible_cast(scene, view, stage, known, special=None):
        # Reviewed scene contexts, not names mentioned in narration. CG and
        # black cues remain distinct; no daylight replacement for night attire.
        if not scene or scene == "black" or scene.startswith("cg_"):
            return ()
        scene_positions = {
            "bg_archive_classroom_morning": (("vera", "left"),),
            "bg_old_attic_dusk_sun": (("aurelia", "center"),),
            "bg_basement_zone_c_dim": (("aurelia", "left"), ("gideon", "center")),
            "bg_old_wing_corner_sunset": (("vera", "left"), ("mila", "center"), ("aurelia", "right")),
            "bg_dining_hall_evening": (("vera", "left"), ("mila", "right")),
            "bg_courtyard_greenhouse_afternoon": (("laurent", "center"),),
            "bg_optics_room_outside_morning": (("aurelia", "left"), ("mila", "right")),
        }
        eligible = scene_positions.get(scene, ())
        aliases = {"mira": "mila", "esther": "nora"}
        revealed = {aliases.get(actor, actor) for actor in known}
        pov = {"01": "nora", "02": "vera", "03": "mila", "04": "laurent",
               "05": "gideon", "06": "aurelia"}.get(view[:2])
        allowed = {actor for actor, _ in eligible} - {"nora", pov, special}
        allowed &= revealed
        result, used = [], set()
        # Authored positions take precedence. Keep named, directly present
        # actors through replies and narration, but never a new unnamed actor.
        for actor, position in stage:
            actor = aliases.get(actor, actor)
            if actor in allowed and position in ("left", "center", "right") and position not in used:
                result.append((actor, position))
                used.add(position)
        for actor, preferred in eligible:
            if actor not in allowed or any(a == actor for a, _ in result):
                continue
            free = next((p for p in (preferred, "center", "left", "right") if p not in used), None)
            if free:
                result.append((actor, free))
                used.add(free)
        return tuple(result)

    def iwt_part1_crop_height(reading_top):
        return max(248, min(350, reading_top - 101 + 54))

    def iwt_part1_half_body(actor, height):
        if actor == "nora" or not iwt_character_ready(actor, "base"):
            return None
        rect = iwt_character_crop(actor, "base", 2)
        if rect is None:
            return None
        x, y, w, h = rect
        tile = Transform(iwt_character_raw(actor, "base"), crop=rect)
        return Transform(tile, xysize=(int(round(w * height / float(h))), height))

style iwt_p1_tool is iwt_small:
    xysize (88, 42)
    background Solid("#020304")
    hover_background Solid("#DCE4E8")
    selected_background Solid("#A5B4BD")
style iwt_p1_tool_text is iwt_small_text:
    size 18
style iwt_p1_choice is button:
    xsize 1048
    yminimum 56
    padding (22, 6)
    background Solid("#080A0B")
    hover_background Solid("#DCE4E8")
    insensitive_background Solid("#020304")
style iwt_p1_choice_text is button_text:
    font lamp_font
    size 27
    color "#EDF1F3"
    hover_color "#040507"
    insensitive_color "#788188"
    xmaximum 996
    yalign 0.5
    line_spacing 5

screen iwt_part1_stage_layer(cast=(), reading_top=356, opening=False, art_only=False):
    add Solid("#000000")
    $ background = iwt_media(iwt_part1_bg) if iwt_part1_bg else None
    if background:
        add iwt_part1_background_display(background)
        add Solid("#11191c35")
        if iwt_part1_stage_fx_visible(reading_top, opening, art_only, background):
            $ fx_mode, fx_strength = iwt_part1_effective_stage_fx()
            if not (opening and fx_mode == "window_light"):
                $ fx_bottom = iwt_part1_stage_fx_bottom(reading_top, opening, art_only)
                add Transform(IwtPart1StageFx(fx_mode, fx_strength, fx_bottom, iwt_part1_stage_fx_phase(fx_mode), trace_targets=iwt_part1_trace_targets, target=iwt_part1_reverse_target, frame=iwt_part1_frame), alpha=iwt_part1_stage_fx_alpha(fx_mode, fx_strength)) id "p1_stage_fx" pos (0, 101)
    if not opening and not art_only and iwt_part1_anomaly_ui_visible():
        $ fx_mode, fx_strength = iwt_part1_effective_stage_fx()
        add Transform(IwtPart1StageFx(fx_mode,fx_strength,reading_top,iwt_part1_stage_fx_phase(fx_mode)), alpha=iwt_part1_stage_fx_alpha(fx_mode,fx_strength)) id "p1_anomaly_ui" pos (0,101)
    for actor, position in cast:
        $ half_body = iwt_part1_half_body(actor, iwt_part1_crop_height(reading_top))
        if half_body:
            add half_body id ("p1_stage_" + actor) xcenter ({"left": 320, "center": 640, "right": 960}[position]) ypos 101
    $ prop = iwt_media(iwt_part1_prop) if iwt_part1_prop else None
    if prop:
        add Transform(prop, xysize=(260, 215), fit="contain") xcenter 640 ypos 110
    if not opening:
        use iwt_part1_performance_layer

screen iwt_part1_header():
    # One line. Reserve independent columns even on long chapter titles.
    add Solid("#020304EE") pos (0,0) xysize (1280,54)
    add Solid("#758381") pos (72,53) xysize (1136,1)
    text iwt_part1_title pos (72,12) size 20 color "#D5DDE0" xmaximum 520
    $ place = duo_scene.split("｜")[-1]
    text (place[:16] + "…" if len(place)>17 else place) xcenter 760 ypos 14 size 17 color "#A9B2B9" substitute False
    text iwt_part1_view xanchor 1.0 pos (1208,14) size 17 color "#C6CFD5" xmaximum 277 substitute False

# Stains persist in this playthrough only. No actor colour, prototype
# collection or affection score changes. Fixed offsets stay clear of text.
screen iwt_part1_stain_edges(edge_top, edge_height):
    if iwt_part1_view.startswith("01"):
        for hue, left, depth, pigment in (("orange", 0, 0, "#B08060"), ("green", 0, edge_height-6, "#829682"), ("amber", 1108, edge_height-6, "#A88B4E"), ("red", 1108, 0, "#9D6059"), ("blue", 554, 0, "#65829B")):
            if hue in iwt_part1_stains:
                add Solid(pigment) id ("p1_stain_" + hue) pos (72+left, edge_top+depth) xysize (28, 6)
                add Solid(pigment) pos (78+left, edge_top+depth-2) xysize (12, 10)

transform iwt_part1_phantom_fade:
    alpha 0.78
    pause 0.30
    alpha 0.0

screen iwt_part1_say(who, what):
    default art_only = False
    $ opening = iwt_part1_opening_page > 0
    $ terminal = opening and iwt_part1_opening_page in (1, 8)
    $ can_hide = not opening or iwt_part1_opening_page >= 20
    $ portrait = iwt_part1_portrait(who) if not opening and not iwt_part1_sheet_pair() else None
    $ top, reading_size, reading_width, body_height, overflowing = iwt_legacy_layout(what, persistent.iwt_part1_large, bool(portrait))
    $ cast = iwt_part1_visible_cast(iwt_part1_scene_symbol, iwt_part1_view, iwt_part1_stage, iwt_part1_scene_speakers, iwt_part1_special_actor)
    use iwt_part1_stage_layer(() if opening else cast, top, opening=opening, art_only=art_only)
    if can_hide:
        key "hide_windows" action [Preference("auto-forward", "disable"), SetScreenVariable("art_only", not art_only)]
    else:
        key "hide_windows" action NullAction()
    if opening:
        # 0.10: full-screen, cold mono terminal. Only P1/P8 omit the
        # location/header/prompt. Existing approved stage art stays visible
        # beneath a dark layer and remains available in art-only mode.
        if terminal:
            add Solid("#000000")
        elif not art_only:
            add Solid("#000000AE")
            # The original clear-window light remains a neutral four-line
            # stage cue. Only this approved upper strip is above the dark
            # overlay; grain remains beneath it, and text starts below it.
            if iwt_part1_effective_stage_fx()[0] == "window_light" and iwt_part1_stage_fx_visible(top, opening=True, art_only=art_only):
                $ fx_mode, fx_strength = iwt_part1_effective_stage_fx()
                $ fx_bottom = iwt_part1_stage_fx_bottom(top, opening=True)
                add Transform(IwtPart1StageFx(fx_mode, fx_strength, fx_bottom, iwt_part1_stage_fx_phase(fx_mode)), alpha=iwt_p1_fx_alpha(fx_mode, fx_strength)) id "p1_stage_fx" pos (0, 101)
        $ geometry = iwt_part1_dos_geometry_enabled() and not art_only
        $ kind = iwt_part1_text_fx_kind if geometry else None
        $ left, text_top = ((84, 62) if terminal else (137, 274) if kind == "seek" else (132, 375) if kind == "rise" else (128, 207))
        $ open_size = 54 if kind == "rise" else 38 if persistent.iwt_part1_large else 32
        if not art_only and not terminal:
            text ("IWT    /    OPENING   01    " + iwt_part1_dos_location(iwt_part1_opening_page)) id "p1_dos_location" font lamp_font size 23 color "#A9B2B9" pos (84, 51)
            add Solid("#646E74") pos (84, 100) xysize (1112, 1)
            text ">" id "p1_dos_prompt" font lamp_font size 30 color "#ADB7BC" pos (82, text_top + (22 if geometry else 2))
        if kind == "rise":
            add DynamicDisplayable(iwt_part1_dos_geometry_frame, "rise") id "p1_fx_rise" pos (iwt_sheets["rise"][1], iwt_sheets["rise"][2])
        elif kind == "seek":
            add DynamicDisplayable(iwt_part1_dos_geometry_frame, "seek") id "p1_fx_seek" pos (iwt_sheets["seek"][1], iwt_sheets["seek"][2])
        window:
            id "window"
            at Transform(alpha=(0.0 if art_only else 1.0))
            pos (left, text_top)
            xysize (1040, 632 - text_top)
            background None
            padding (0, 0)
            margin (0, 0)
            text what:
                id "what"
                font lamp_font
                size open_size
                xmaximum 1030
                line_spacing (0 if geometry else 12)
                color iwt_part1_dos_line_color()
                slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                outlines []
                language "unicode"
    elif iwt_part1_view == "無旁白鏡頭":
        # Reader-only shot captions, no speaker, face, inner voice or POV.
        window:
            id "window"
            at Transform(alpha=(0.0 if art_only else 1.0))
            pos (72, 446)
            xysize (1136, 176)
            padding (30, 16)
            background Solid("#03070AC0")
            text what:
                id "what"
                font lamp_font
                size (30 if persistent.iwt_part1_large else 26)
                xmaximum 1076
                line_spacing 5
                color "#D9DFE4"
                slow_cps 0
    else:
        if not art_only:
            use iwt_part1_header
        $ border = {"amber": "#F1AC67", "violet": "#A175CF"}.get(iwt_part1_text_fx_kind, "#B5C1C8")
        $ inner = {"amber": "#976239", "violet": "#6B4E8D"}.get(iwt_part1_text_fx_kind, "#515B62")
        $ panel_height = 636 - top
        $ reading_left = 208 if portrait else 64
        window:
            id "window"
            at Transform(alpha=(0.0 if art_only else 1.0))
            background Solid("#020304")
            pos (72, top)
            xysize (1136, panel_height)
            padding (0, 0)
            fixed:
                # Straight double-line DOS frame. The one authored amber
                # beat affects only the current line (including punctuation).
                add Solid(border) id "p1_dos_text_frame" pos (0, 0) xysize (1136, 1)
                if iwt_part1_text_fx_kind == "amber":
                    add Solid(border) id "p1_dos_amber_border" pos (0, 0) xysize (1136, 2)
                elif iwt_part1_text_fx_kind == "violet":
                    add Solid(border) id "p1_dos_violet_border" pos (0, 0) xysize (1136, 2)
                for x,y,w,h in ((0,panel_height-1,1136,1),(0,0,1,panel_height),(1135,0,1,panel_height)):
                    add Solid(border) pos (x,y) xysize (w,h)
                for x,y,w,h in ((4,4,1128,1),(4,panel_height-5,1128,1),(4,4,1,panel_height-8),(1131,4,1,panel_height-8)):
                    add Solid(inner) pos (x,y) xysize (w,h)
                frame:
                    pos (34, 13)
                    background Solid("#DBE2E6")
                    padding (10, 2)
                    if who is not None:
                        text who id "who" font lamp_font size 24 color "#000000" substitute False
                    else:
                        text "旁白" font lamp_font size 24 color "#000000"
                $ reverse_visible = iwt_part1_reverse_ui_visible() and not art_only
                $ code_who = "埃斯特" if who is None and iwt_part1_view.startswith("01") else (iwt_part1_fx_actor_codes[iwt_part1_reverse_target][0] if who is None and reverse_visible else who)
                $ speaker_code = iwt_part1_speaker_code(code_who)
                if speaker_code:
                    text speaker_code pos (270, 16) font lamp_font size 18 color "#C6CFD5"
                if reverse_visible:
                    add Transform(IwtPart1ReverseBadge(iwt_part1_reverse_target,iwt_part1_frame),xysize=(72,34),fit="contain") id "p1_reverse_target_mark" pos (475,10)
                    text ("受影響 / " + iwt_part1_fx_actor_codes[iwt_part1_reverse_target][1]) id "p1_reverse_target_code" pos (560,16) font lamp_font size 17 color "#E6E4DB"
                if portrait:
                    add Solid("#76828A") pos (35, 72) xysize (143, 143)
                    add Transform(portrait, fit="contain", xysize=(139, 139), matrixcolor=SaturationMatrix(0.0)) id "p1_dos_portrait" pos (37, 74)
                text ">" id "p1_dos_prompt" pos (reading_left - (24 if portrait else 35), 59) font lamp_font size 25 color (border if iwt_part1_text_fx_kind in ("amber", "violet") else "#ADB7BC")
                if overflowing:
                    text "長文｜滾輪或 ↑ ↓ 捲動" xanchor 1.0 pos (1100, 17) size 17 color "#C6CFD5"
                    $ scroll_id = "p1_text_scroll_" + str(hash(str(what)))
                    viewport:
                        id scroll_id
                        pos (reading_left, 59)
                        xysize (reading_width, body_height)
                        mousewheel True
                        draggable True
                        arrowkeys True
                        text what:
                            id "what"
                            font lamp_font
                            size reading_size
                            color iwt_part1_dos_line_color()
                            xmaximum reading_width
                            line_spacing 5
                            slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
                    vbar:
                        pos (1100, 59)
                        xysize (8, body_height)
                        value YScrollValue(scroll_id)
                        top_bar Solid("#343A3E")
                        bottom_bar Solid("#343A3E")
                        thumb Solid("#C6CFD5")
                else:
                    text what:
                        id "what"
                        pos (reading_left, 59)
                        font lamp_font
                        size reading_size
                        color iwt_part1_dos_line_color()
                        xmaximum reading_width
                        line_spacing 5
                        slow_cps (0 if persistent.iwt_reduced else preferences.text_cps)
        if not art_only:
            use iwt_part1_stain_edges(top, panel_height)
    if art_only:
        key "K_m" action Preference("all mute", "toggle")
        key "dismiss" action SetScreenVariable("art_only", False)
        key "game_menu" action SetScreenVariable("art_only", False)
        textbutton "返回文字  /  H" id "p1_art_return" style "iwt_option" xsize 230 pos (977, 650) action SetScreenVariable("art_only", False)
    else:
        use iwt_part1_controls
        if can_hide:
            textbutton "隱藏文字  /  H" id "p1_art_only" style "iwt_small" xsize 188 pos (210, 649) action [Preference("auto-forward", "disable"), SetScreenVariable("art_only", True)]

screen iwt_part1_choices(items):
    modal True
    on "show" action Function(iwt_part1_stop_fast_skip, _update_screens=False)
    $ choice_top = 326 if len(items) == 3 else 392
    $ choice_context = iwt_duo_choice_context()
    if len(duo_tags) < 22 and iwt_duo_auto_choice != len(duo_tags) + 1:
        timer 0.05 action Function(iwt_duo_checkpoint, "choice", len(duo_tags) + 1, _update_screens=False)
    use duo_plate(choice_top)
    use iwt_part1_header
    # Choice plate always returns to cold mono; a preceding text VFX
    # cannot affect a branch's labels, borders or focus states.
    add Solid("#020304") pos (72, choice_top) xysize (1136, 626 - choice_top)
    $ choice_height = 626 - choice_top
    for x,y,w,h in ((0,0,1136,1),(0,choice_height-1,1136,1),(0,0,1,choice_height),(1135,0,1,choice_height)):
        add Solid("#B5C1C8") pos (72+x, choice_top+y) xysize (w,h)
    for x,y,w,h in ((4,4,1128,1),(4,choice_height-5,1128,1),(4,4,1,choice_height-8),(1131,4,1,choice_height-8)):
        add Solid("#515B62") pos (72+x, choice_top+y) xysize (w,h)
    text (choice_context or "請選擇回應") pos (104, choice_top + 12) size 21 color "#B9C6CE" substitute False xmaximum 1080
    for index, item in enumerate(items):
        key ("K_" + str(index + 1)) action item.action
    viewport:
        id "p1_choice_view"
        pos (100, choice_top + 48)
        xysize (1056, 600 - choice_top - 48)
        mousewheel True
        draggable True
        vbox:
            spacing 7
            for index, item in enumerate(items):
                textbutton (("%02d  /  " % (index + 1)) + item.caption):
                    id ("p1_choice_" + str(index))
                    action item.action
                    style "iwt_p1_choice"
                    text_size (31 if persistent.iwt_part1_large else 27)
    vbar:
        pos (1174, choice_top + 48)
        xysize (8, 600 - choice_top - 48)
        unscrollable "hide"
        value YScrollValue("p1_choice_view")
        top_bar Solid("#334441")
        bottom_bar Solid("#334441")
        thumb Solid("#c0cbc5")
    use iwt_part1_stain_edges(choice_top, choice_height)
    # An overlay only. No button, third action or input gate.
    if iwt_part1_title.startswith("第11章 ") and "blue" in iwt_part1_stains and not persistent.iwt_reduced and not renpy.is_skipping():
        text "{size=13}▶{/size} 如果這棟樓裡真的有不照菜單活著的人——" id "p1_phantom" at iwt_part1_phantom_fade pos (108, 601) size 19 font lamp_font color "#9EAFBC"
    use iwt_part1_controls(choosing=True)

screen iwt_part1_storage_keys():
    if iwt_mode == "part1":
        key "K_F5" action iwt_part1_quicksave_action()
        key "K_F9" action iwt_part1_quickload_action()

screen iwt_part1_controls(choosing=False, investigation=False):
    use iwt_part1_storage_keys
    key "K_m" action Preference("all mute", "toggle")
    key "K_l" action ShowMenu("history")
    if not choosing:
        key "K_a" action Preference("auto-forward", "toggle")
        key "K_TAB" action Skip()
        if 1 <= duo_ch <= 30 and iwt_duo_auto_chapter != duo_ch and not renpy.is_skipping():
            timer 0.10 action Function(iwt_duo_checkpoint, "chapter", duo_ch, _update_screens=False)
    else:
        key "K_TAB" action NullAction()
    key "game_menu" action ShowMenu("iwt_pause")
    if choosing:
        text ("F5 快存  /  F9 快讀" if investigation else "數字鍵選擇  /  方向鍵 + Enter") pos (72, 660) size 17 color "#A9B2B9"
    elif renpy.is_skipping():
        text "快轉中  /  點擊停止" pos (72, 660) size 17 color "#EDF1F3"
    elif preferences.afm_enable:
        text "自動閱讀  /  A 停止" pos (72, 660) size 17 color "#EDF1F3"
    else:
        text "點擊或空白鍵續讀" pos (72, 660) size 17 color "#A9B2B9"
    hbox:
        pos (1208, 650)
        xanchor 1.0
        spacing 5
        textbutton "回退" id "p1_rollback" style "iwt_p1_tool" action Rollback()
        textbutton "紀錄" id "p1_history" style "iwt_p1_tool" action ShowMenu("history")
        if not choosing:
            textbutton "自動" id "p1_auto" style "iwt_p1_tool" action Preference("auto-forward", "toggle")
            textbutton "已讀快轉" id "p1_read_skip" style "iwt_p1_tool" action Skip()
            textbutton "跳段" id "p1_skip" style "iwt_p1_tool" action Confirm("跳到下一個選項或互動？途中未讀的內容也會略過。", Function(iwt_part1_start_fast_skip))
        textbutton "大字" id "p1_size" style "iwt_p1_tool" action SetField(persistent, "iwt_part1_large", not persistent.iwt_part1_large) selected persistent.iwt_part1_large
        textbutton "存檔" id "p1_save" style "iwt_p1_tool" action ShowMenu("iwt_part1_save")
        textbutton "讀檔" id "p1_load" style "iwt_p1_tool" action ShowMenu("iwt_part1_load")
        textbutton "選單" id "p1_pause" style "iwt_p1_tool" action ShowMenu("iwt_pause")

screen iwt_part1_pause_contents():
    use iwt_panel("連讀暫停", "ISLANDS + RUINS  /  SYSTEM")
    text iwt_part1_title pos (86, 120) size 30
    text "從目前段落繼續。" pos (87, 165) style "iwt_note"
    vbox:
        pos (85, 215)
        spacing 10
        textbutton "繼續閱讀" style "iwt_option" action Return()
        textbutton "儲存進度" style "iwt_option" action ShowMenu("iwt_part1_save")
        textbutton "讀取進度" style "iwt_option" action ShowMenu("iwt_part1_load")
        textbutton "系統設定" style "iwt_option" action ShowMenu("preferences")
        textbutton "回主選單" style "iwt_option" action MainMenu(confirm=True, save=False)
        textbutton "離開遊戲" style "iwt_option" action Quit(confirm=True)
    vbox:
        pos (709, 215)
        spacing 10
        textbutton "閱讀紀錄" style "iwt_option" action ShowMenu("history")
        textbutton "快速存檔    /    F5" style "iwt_option" action iwt_part1_quicksave_action()
        textbutton "快速讀取    /    F9" style "iwt_option" action iwt_part1_quickload_action()
        textbutton "閱讀大字" id "p1_pause_size" style "iwt_option" action SetField(persistent, "iwt_part1_large", not persistent.iwt_part1_large) selected persistent.iwt_part1_large
        textbutton "操作說明" style "iwt_option" action ShowMenu("iwt_help")
    use iwt_part1_storage_keys
    use iwt_back

screen iwt_part1_save():
    tag menu
    use iwt_part1_file_contents(True)

screen iwt_part1_load():
    tag menu
    use iwt_part1_file_contents(False)

screen iwt_part1_file_contents(saving):
    use iwt_panel("連讀儲存進度" if saving else "連讀讀取進度", "ISLANDS + RUINS  /  " + ("SAVE" if saving else "LOAD"))
    default slot_kind = "manual"
    default slot_page = 0
    $ max_pages = {"manual": 10, "quick": 1, "chapter": 5, "choice": 4}[slot_kind]
    $ slot_limit = {"manual": 60, "quick": 6, "chapter": 30, "choice": 22}[slot_kind]
    if saving:
        text "手動儲存    /    選擇位置" pos (78, 104) size 22
    else:
        hbox:
            pos (78, 96)
            spacing 8
            for kind, caption in (("manual", "手動"), ("quick", "快速"), ("chapter", "章節自動"), ("choice", "選項自動")):
                textbutton caption id ("p1_tab_" + kind) style "iwt_small" selected (slot_kind == kind) action [SetLocalVariable("slot_kind", kind), SetLocalVariable("slot_page", 0)]
    $ quick = iwt_duo_latest("quick")
    if saving:
        textbutton "快速存檔" id "p1_quick_save" style "iwt_small" pos (1028, 96) action iwt_part1_quicksave_action()
    else:
        textbutton "快速讀取" id "p1_quick_load" style "iwt_small" pos (1028, 96) sensitive (quick is not None) action iwt_part1_quickload_action()
    grid 2 3:
        pos (78, 159)
        spacing 8
        for n in range(1 + slot_page * 6, 7 + slot_page * 6):
            if n > slot_limit:
                null width 554 height 136
            else:
                $ slot = iwt_part1_slot(slot_kind, n)
                $ info = FileJson(slot, slot=True)
                $ occupied = FileLoadable(slot, slot=True) or bool(info)
                $ compatible = iwt_part1_loadable(slot)
                $ task = FileSave(slot, slot=True, action=Notify("連讀已儲存至 %02d" % n)) if saving else FileLoad(slot, slot=True)
                fixed:
                    xysize (554, 136)
                    button:
                        id ("p1_slot_%d" % n)
                        action task
                        sensitive ((saving and iwt_mode == "part1" and not main_menu and iwt_part1_writeable(slot)) or (not saving and compatible))
                        padding (0, 0)
                        xysize (554, 136)
                        background Solid("#151b1f")
                        hover_background Solid("#324047")
                        insensitive_background Solid("#111619")
                        add Solid("#070a0c") pos (14, 14) xysize (192, 108)
                        if compatible:
                            add FileScreenshot(slot, slot=True) pos (14, 14) xysize (192, 108)
                        else:
                            text "—" color "#758186" pos (98, 50)
                        text ("%02d" % n) size 20 pos (227, 12) color "#bcc9cb"
                        text (FileSaveName(slot, empty="空白", slot=True) if compatible or not occupied else "版本不相容（保留原檔）") size 19 pos (227, 42) xmaximum 310 substitute False
                        text FileTime(slot, format="%Y-%m-%d %H:%M", slot=True) style "iwt_note" pos (227, 105)
    if max_pages > 1:
        hbox:
            pos (78, 587)
            spacing 8
            textbutton "‹" id "p1_prev" style "iwt_p1_tool" sensitive (slot_page > 0) action SetLocalVariable("slot_page", slot_page - 1)
            for page_index in range(max_pages):
                textbutton ("%02d" % (page_index + 1)) id ("p1_page_%d" % (page_index + 1)) style "iwt_p1_tool" selected (slot_page == page_index) action SetLocalVariable("slot_page", page_index)
            textbutton "›" id "p1_next" style "iwt_p1_tool" sensitive (slot_page + 1 < max_pages) action SetLocalVariable("slot_page", slot_page + 1)
    else:
        text "快速存檔保留最近六次紀錄。F9 讀取最新一份。" style "iwt_note" pos (78, 598)
    use iwt_back
